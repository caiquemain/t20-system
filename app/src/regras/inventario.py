"""Motor de inventário (T20 JdA, Capítulo 3): carga e ataques de equipamento."""
from typing import Dict, List, Optional

from ..models import Personagem, Ataque
from ..dados_equipamentos import DADOS_ARMAS, DADOS_ARMADURAS, DADOS_GERAIS


def catalogo_do_item(nome: str) -> Optional[Dict]:
    """Retorna os dados do catálogo (arma ou armadura/escudo) pelo nome."""
    if nome in DADOS_ARMAS:
        return {"_categoria": "Arma", **DADOS_ARMAS[nome]}
    if nome in DADOS_ARMADURAS:
        d = DADOS_ARMADURAS[nome]
        return {"_categoria": d.get("tipo_armadura", "Armadura"), **d}
    if nome in DADOS_GERAIS:
        return {"_categoria": "Geral", **DADOS_GERAIS[nome]}
    return None


# Abreviações T20 -> nomes de campo no modelo Personagem
_ALIASES = {
    "for": "forca", "des": "destreza", "con": "constituicao",
    "int": "inteligencia", "sab": "sabedoria", "car": "carisma",
}


def mod_atributo(ficha: Personagem, chave: str) -> int:
    """Lê o modificador de um atributo de forma defensiva (for/des/con...)."""
    attrs = getattr(ficha, "atributos", None)
    if attrs is None:
        return 0
    nomes = [chave, _ALIASES.get(chave, ""), chave + "_"]
    for nome in nomes:
        if not nome:
            continue
        obj = getattr(attrs, nome, None)
        if obj is None and isinstance(attrs, dict):
            obj = attrs.get(nome)
        if obj is None:
            continue
        if isinstance(obj, (int, float)):
            return int(obj)
        for campo in ("mod", "modificador", "total", "valor"):
            v = obj.get(campo) if isinstance(obj, dict) else getattr(obj, campo, None)
            if isinstance(v, (int, float)):
                return int(v)
    return 0


def espacos_item(item, inventario_organizado: bool = False) -> float:
    """Espaços de um item (catálogo sobrepõe item.espaco), vezes quantidade.
    T20 JdA p.141: Mochila e Traje de viajante não ocupam espaço; Discreto reduz 1 espaço (mín 1).
    Com Inventário Organizado (T20 p.130), itens de 0,5 espaço passam a ocupar 0,25."""
    nome_low = (item.nome or "").strip().lower()
    if nome_low in ("mochila", "traje de viajante"):
        return 0.0
    cat = catalogo_do_item(item.nome)
    esp = float(cat.get("espacos", item.espaco) if cat else item.espaco)
    mels = set(getattr(item, "melhorias", None) or [])
    if "Discreto" in mels and esp > 1:
        esp = max(1.0, esp - 1.0)
    if (getattr(item, "material_especial", None) or "").strip() == "Mitral" and esp > 1:
        esp = max(1.0, esp - 1.0)
    if inventario_organizado and esp == 0.5:
        esp = 0.25
    return esp * max(1, item.qtd)


def sincronizar_carga(ficha: Personagem) -> None:
    """Limite = 10 + 2 por FOR (ou -1 por FOR negativo) + bônus de habilidades/itens.
    Moedas: cada 1.000 moedas = 1 espaço (T20 JdA p.141). Sobrecarga > limite."""
    inv = ficha.inventario
    for_ = mod_atributo(ficha, "for")
    base_carga = max(0, 10 + 2 * for_) if for_ >= 0 else max(0, 10 + for_)
    bonus_carga = sum(
        int((h.efeitos or {}).get("carga_max_bonus", 0) or 0)
        for h in (ficha.habilidades or [])
    )
    tem_inv_org = any(
        (h.efeitos or {}).get("carga_soma_int")
        or (h.efeitos or {}).get("carga_soma_atributo") == "int"
        or (h.nome or "") == "Inventário Organizado"
        for h in (ficha.habilidades or [])
    )
    if tem_inv_org:
        bonus_carga += max(0, mod_atributo(ficha, "int"))
    # Mochila de aventureiro vestida/equipada: +2 espaços de carga (T20 p.156)
    # Mochila de carga equipada: +10 espaços de carga (T20 p.345)
    bonus_mochila = 0
    for it in (inv.equipamentos or []):
        if not it.equipado:
            continue
        nome_low = (it.nome or "").strip().lower()
        if nome_low == "mochila de carga":
            bonus_mochila = max(bonus_mochila, 10)
        elif nome_low == "mochila de aventureiro":
            bonus_mochila = max(bonus_mochila, 2)
    bonus_carga += bonus_mochila

    inv.carga_maxima = base_carga + bonus_carga
    espacos_itens = sum(
        0
        if (i.nome or "").strip().lower() == "mochila de carga"
        or "Compacto" in (getattr(i, "encantos", None) or [])
        else espacos_item(i, inventario_organizado=tem_inv_org)
        for i in inv.equipamentos
    )
    total_moedas = max(0, int(inv.dinheiro.tl or 0)) + max(0, int(inv.dinheiro.tp or 0)) + max(0, int(inv.dinheiro.to or 0))
    espacos_moedas = total_moedas // 1000
    inv.carga_total = int(espacos_itens + espacos_moedas)
    inv.sobrecargado = (espacos_itens + espacos_moedas) > inv.carga_maxima


def _proficiente_categoria(categoria: str, profs: str) -> bool:
    """Checa proficiência por categoria tolerando o plural do livro.

    T20 JdA p.142: Todos os personagens sabem usar armas simples.
    'Armas Marciais' NÃO contém a substring 'marcial' (marcial -> marciais),
    então testamos singular, plural -s (exótica -> exóticas) e plural
    -ais (marcial -> marciais).
    """
    c = categoria.lower()
    if c == "simples":
        return True
    return (
        c in profs
        or c + "s" in profs
        or (c[:-1] + "is" in profs if c.endswith("al") else False)  # marcial -> marciais
    )


def efeitos_de_armas_especificas(ficha: Personagem) -> dict:
    """Efeitos de habilidades que modificam armas específicas por nome.

    Consome (efeitos + escolhas_aplicadas, padrão do projeto):
    - bonus_dano_arma: {arma: +X} -> dano da arma empunhada
      (Mestre do Tridente: +2 com azagaia, lança e tridente)
    - proficiencia_simples: [arma] -> arma conta como Simples p/ proficiência
      ("para você, o tridente é uma arma simples")
    Retorna {arma_lower: {bonus_dano, fonte_dano, simples, fonte_simples}}.
    """
    out: dict = {}
    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        for arma, val in (efeitos.get("bonus_dano_arma") or {}).items():
            e = out.setdefault(str(arma).lower(), {})
            if int(val) > e.get("bonus_dano", 0):
                e["bonus_dano"] = int(val)
                e["fonte_dano"] = hab.nome
        for arma in (efeitos.get("proficiencia_simples") or []):
            e = out.setdefault(str(arma).lower(), {})
            e["simples"] = True
            e["fonte_simples"] = hab.nome
    return out


def ataques_de_equipamento(ficha: Personagem) -> List[Ataque]:
    """Armas empunhadas viram ataques (fonte=Equipamento)."""
    ataques: List[Ataque] = []
    profs = " ".join(
        list(getattr(ficha, "proficiencias", None) or []) +
        list(getattr(ficha.status, "proficiencias", None) or [])
    ).lower()
    mods_arma = efeitos_de_armas_especificas(ficha)

    # Hobgoblin (Arte da Guerra): se receber proficiência em armas marciais novamente, +2 dano com armas marciais
    tem_arte_guerra = any(
        (h.nome or "") == "Arte da Guerra" or (h.efeitos or {}).get("proficiencia_marciais") is True
        for h in ficha.habilidades
    )
    marcial_outra_fonte = False
    if tem_arte_guerra:
        from ..dados_classes import DADOS_CLASSES as _DC_INV
        if ficha.classes:
            cl_p = next((c for c in ficha.classes if getattr(c, "primaria", False)), ficha.classes[0])
            profs_cl = [str(x).lower() for x in (_DC_INV.get(cl_p.nome or "", {}).get("proficiencias") or [])]
            if any("marcia" in x for x in profs_cl):
                marcial_outra_fonte = True
        if not marcial_outra_fonte:
            for h in ficha.habilidades:
                if (h.nome or "") == "Arte da Guerra":
                    continue
                ef_h = dict(h.efeitos or {})
                if h.escolhas_aplicadas:
                    ef_h.update(h.escolhas_aplicadas)
                vals_h = " ".join(
                    str(ef_h.get(k, "")) for k in ("proficiencia_add", "proficiencia_adicional", "proficiencia", "proficiencia_escolha")
                ).lower()
                if ef_h.get("proficiencia_marcial") is True or "marcia" in vals_h:
                    marcial_outra_fonte = True
                    break

    for item in ficha.inventario.equipamentos:
        cat = catalogo_do_item(item.nome)
        if not cat or cat.get("_categoria") != "Arma" or not item.equipado:
            continue
        if cat.get("municao"):
            continue
        categoria_arma = cat.get("categoria", "Simples")
        mod_arma = mods_arma.get(item.nome.lower(), {})
        proficiente = (
            _proficiente_categoria(categoria_arma, profs)
            or (_proficiente_categoria("Marcial", profs) and cat.get("marcial_duas_maos"))
            or item.nome.lower() in profs  # proficiência concedida por nome (efeitos, ex.: tridente)
        )
        # Ex.: Mestre do Tridente / Tradição de Heredrimm: "para você, a arma é simples".
        # Só MELHORA: guerreiro proficiente em marciais continua proficiente sem nota extra;
        # a racial socorre quem só tem armas simples (todos os personagens).
        simples_pela_habilidade = False
        if mod_arma.get("simples") and not proficiente:
            simples_pela_habilidade = True
            proficiente = True
        teste = "Luta" if cat.get("proposito") == "Corpo a Corpo" else "Pontaria"
        especial = []

        # Esgrima Mágica (Bardo, T20 p.43): sob Inspiração, substitui Luta por Atuação
        # em armas corpo a corpo leves ou de uma mão (usa Atuação se for melhor).
        if (
            teste == "Luta"
            and cat.get("empunhadura") in ("Leve", "Uma Mão")
            and "inspiracao" in (getattr(ficha, "condicoes_ativas", None) or [])
            and any((h.nome or "") == "Esgrima Mágica" for h in ficha.habilidades)
        ):
            p_luta = (ficha.pericias or {}).get("Luta")
            p_atuacao = (ficha.pericias or {}).get("Atuação")
            total_luta = p_luta.total if p_luta else 0
            total_atuacao = p_atuacao.total if p_atuacao else 0
            if total_atuacao >= total_luta:
                teste = "Atuação"
                especial.append("Esgrima Mágica (Atuação)")

        if cat.get("habilidades"):
            outras = [h for h in cat["habilidades"] if not (h == "versátil" and cat.get("versatil"))]
            if outras:
                especial.append(", ".join(outras))
        if cat.get("versatil"):
            especial.append(f"Versátil: {cat['versatil']} (manobra, não soma no dano)")
        if "desbalanceada" in cat.get("habilidades", []):
            especial.append("-2 ataque (desbalanceada)")
        if simples_pela_habilidade:
            especial.append(f"{mod_arma.get('fonte_simples', 'Habilidade')}: conta como arma simples")
        bonus_dano_arma = mod_arma.get("bonus_dano", 0)
        if bonus_dano_arma:
            especial.append(f"{mod_arma.get('fonte_dano', 'Habilidade')} (+{bonus_dano_arma} dano)")
        if tem_arte_guerra and marcial_outra_fonte and categoria_arma == "Marcial":
            bonus_dano_arma += 2
            especial.append("Arte da Guerra (+2 dano)")

        # Esgrimista (Bucaneiro, T20 p.48): soma Inteligência no dano com armas corpo a corpo
        # leves ou ágeis (limitado pelo nível).
        from .regras_opcionais_herois import arma_e_agil_com_regra_opcional, regra_opcional_ativa
        agil_regra = (
            cat.get("proposito") == "Corpo a Corpo"
            and arma_e_agil_com_regra_opcional(ficha, item.nome)
        )
        if agil_regra:
            especial.append("Ágil (Mais Armas Ágeis)")
        eh_arremesso = (
            cat.get("mecanica") == "Arremesso"
            or "arremesso" in [str(h).lower() for h in (cat.get("habilidades") or [])]
        )
        eh_leve_ou_agil = (
            cat.get("proposito") == "Corpo a Corpo"
            and (
                cat.get("empunhadura") == "Leve"
                or "ágil" in (cat.get("habilidades") or [])
                or agil_regra
            )
        )
        usa_armas_leves_ageis = regra_opcional_ativa(ficha, "armas_leves_e_ageis")
        if eh_leve_ou_agil:
            for hab in ficha.habilidades:
                d_extra = (hab.efeitos or {}).get("dano_soma_atributo_extra")
                if isinstance(d_extra, dict) and d_extra.get("atributo"):
                    attr_cod = str(d_extra["atributo"]).lower()[:3]
                    val_attr = mod_atributo(ficha, attr_cod)
                    if d_extra.get("limite_por_nivel", True):
                        val_attr = min(val_attr, int(ficha.cabecalho.nivel_total or 1))
                    if val_attr > 0:
                        bonus_dano_arma += val_attr
                        especial.append(f"{hab.nome} (+{val_attr} dano)")

        # Feroz (Orc +2) / Sangue Orc (Meio-Orc +1): bônus de dano em armas corpo a corpo e de arremesso
        eh_cac_ou_arr = (
            cat.get("proposito") == "Corpo a Corpo"
            or cat.get("mecanica") == "Arremesso"
            or "arremesso" in [str(h).lower() for h in (cat.get("habilidades") or [])]
        )
        if eh_cac_ou_arr:
            for hab in ficha.habilidades:
                v_cac = (hab.efeitos or {}).get("bonus_dano_corpo_a_corpo")
                if v_cac:
                    bonus_dano_arma += int(v_cac)
                    especial.append(f"{hab.nome} (+{int(v_cac)} dano)")

        # Ferreiro Militar (+2 dano martelos/marretas) e Padeiro (+1 dano armas de impacto)
        nome_low_eq = item.nome.strip().lower()
        tipo_dano_eq = str(cat.get("tipo") or "").strip().lower()
        for hab in ficha.habilidades:
            ef_eq = hab.efeitos or {}
            if ef_eq.get("dano_martelos_marretas") and ("martelo" in nome_low_eq or "marreta" in nome_low_eq):
                v_mm = int(ef_eq["dano_martelos_marretas"])
                bonus_dano_arma += v_mm
                especial.append(f"{hab.nome} (+{v_mm} dano)")
            if ef_eq.get("dano_armas_impacto") and "impacto" in tipo_dano_eq:
                v_imp = int(ef_eq["dano_armas_impacto"])
                bonus_dano_arma += v_imp
                especial.append(f"{hab.nome} (+{v_imp} dano)")

        # Pistoleiro (Bucaneiro, T20 p.48): +2 nas rolagens de dano com armas de fogo
        if categoria_arma == "Fogo":
            for hab in ficha.habilidades:
                dbc = (hab.efeitos or {}).get("dano_bonus_condicional")
                if isinstance(dbc, dict) and dbc.get("tipo") == "arma_fogo" and dbc.get("valor"):
                    v_fogo = int(dbc["valor"])
                    bonus_dano_arma += v_fogo
                    especial.append(f"{hab.nome} (+{v_fogo} dano)")

        # En Garde (Bucaneiro, T20 p.48): +2 margem de ameaça com armas leves/ágeis sob postura
        conds = getattr(ficha, "condicoes_ativas", None) or []
        margem_poderes: List[tuple] = []
        mult_poderes: List[tuple] = []
        atq_poderes: List[tuple] = []
        dado_escaramuca: Optional[tuple] = None
        if eh_leve_ou_agil and "en_garde" in conds and any((h.nome or "") == "En Garde" for h in ficha.habilidades):
            especial.append("En Garde (+2 margem de ameaça)")
            margem_poderes.append(("En Garde", 2))

        # Bravata Imprudente (Bucaneiro, T20 p.48): +2 ataque e margem de ameaça quando cumprida
        if "bravata_imprudente" in conds and any((h.nome or "") == "Bravata Imprudente" for h in ficha.habilidades):
            especial.append("Bravata Imprudente (+2 ataque e margem de ameaça)")
            atq_poderes.append(("Bravata Imprudente", 2))
            margem_poderes.append(("Bravata Imprudente", 2))

        # Arqueiro (Caçador/Guerreiro, T20 p.50): soma Sabedoria no dano com armas à distância (limitado pelo nível)
        if cat.get("proposito") == "À Distância":
            for hab in ficha.habilidades:
                ddsa = (hab.efeitos or {}).get("dano_distancia_soma_atributo")
                if ddsa:
                    if isinstance(ddsa, dict):
                        attr_cod = str(ddsa.get("atributo", "")).lower()[:3]
                        limite_nv = bool(ddsa.get("limite_por_nivel", True))
                    else:
                        attr_cod = str(ddsa).lower()[:3]
                        limite_nv = True
                    val_attr = mod_atributo(ficha, attr_cod)
                    if limite_nv:
                        val_attr = min(val_attr, int(ficha.cabecalho.nivel_total or 1))
                    if val_attr > 0:
                        bonus_dano_arma += val_attr
                        especial.append(f"{hab.nome} (+{val_attr} dano)")

        # Escaramuça / Escaramuça Superior (Caçador, T20 p.50): +1d8 / +1d12 dano quando ativa (sem armadura pesada)
        if "escaramuca" in conds:
            usa_pesada_inv = any(
                it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") == "Pesada"
                for it in ficha.inventario.equipamentos
            )
            if not usa_pesada_inv:
                if any((h.efeitos or {}).get("escaramuca_superior") or (h.nome or "") == "Escaramuça Superior" for h in ficha.habilidades):
                    especial.append("Escaramuça Superior (+1d12 dano)")
                    dado_escaramuca = ("Escaramuça Superior", "+1d12")
                elif any((h.efeitos or {}).get("escaramuca") or (h.nome or "") == "Escaramuça" for h in ficha.habilidades):
                    especial.append("Escaramuça (+1d8 dano)")
                    dado_escaramuca = ("Escaramuça", "+1d8")

        # Especialização em Arma / Mestre em Arma / Campeão (Guerreiro, T20 p.65-66)
        # + Concedidos passivos por arma: Armas da Ambição, Arsenal das Profundezas, Tradição de Lin-Wu
        nome_arma_low = item.nome.strip().lower()
        passos_poderes: List[tuple] = []
        campeao_aplicado = False
        armas_ambicao_aplicado = False
        tradicao_linwu_aplicado = False
        arsenal_prof_aplicado = False
        prof_marcial_inv = _proficiente_categoria("Marcial", profs)
        for hab in ficha.habilidades:
            ef_h = hab.efeitos or {}
            esc_h = hab.escolhas_aplicadas or {}
            arma_esc = str(esc_h.get("arma") or esc_h.get("arma_escolhida") or "").strip().lower()
            if ef_h.get("especializacao_arma_dano") and arma_esc == nome_arma_low:
                v_esp = int(ef_h["especializacao_arma_dano"])
                bonus_dano_arma += v_esp
                especial.append(f"Especialização em Arma (+{v_esp} dano)")
            if (ef_h.get("mestre_arma_passo_dano") or (hab.nome or "") == "Mestre em Arma") and arma_esc == nome_arma_low:
                p_ma = int(ef_h.get("mestre_arma_passo_dano") or 1)
                passos_poderes.append(("Mestre em Arma", p_ma))
                especial.append(f"Mestre em Arma (+{p_ma} passo de dano; 2 PM: rerrolar ataque)")
            if (ef_h.get("passo_dano_global") or (hab.nome or "") == "Campeão") and not campeao_aplicado:
                p_camp = int(ef_h.get("passo_dano_global") or 1)
                passos_poderes.append(("Campeão", p_camp))
                especial.append(f"Campeão (+{p_camp} passo de dano)")
                campeao_aplicado = True
            # Armas da Ambição (Valkaria, T20 JdA): +1 ataque e +1 margem de ameaça com armas proficientes
            if (
                proficiente
                and not armas_ambicao_aplicado
                and (
                    ef_h.get("ataque_proficiente_bonus")
                    or ef_h.get("margem_ameaca_proficiente_bonus")
                    or (hab.nome or "") == "Armas da Ambição"
                )
            ):
                v_atq_amb = int(ef_h.get("ataque_proficiente_bonus") or 1)
                v_mrg_amb = int(ef_h.get("margem_ameaca_proficiente_bonus") or 1)
                if v_atq_amb:
                    atq_poderes.append(("Armas da Ambição", v_atq_amb))
                if v_mrg_amb:
                    margem_poderes.append(("Armas da Ambição", v_mrg_amb))
                armas_ambicao_aplicado = True
            # Arsenal das Profundezas (Oceano, T20 JdA): +1 multiplicador de crítico em azagaia, lança e tridente
            mca = ef_h.get("multiplicador_critico_armas")
            if not arsenal_prof_aplicado and (
                isinstance(mca, dict) or (hab.nome or "") == "Arsenal das Profundezas"
            ):
                mapa_mca = (
                    {str(k).strip().lower(): int(v) for k, v in mca.items()}
                    if isinstance(mca, dict)
                    else {"azagaia": 1, "lança": 1, "tridente": 1}
                )
                v_mult_ap = mapa_mca.get(nome_arma_low, 0)
                if v_mult_ap:
                    mult_poderes.append(("Arsenal das Profundezas", v_mult_ap))
                    arsenal_prof_aplicado = True
            # Tradição de Lin-Wu (T20 JdA): +1 margem de ameaça com katana se proficiente em armas marciais
            if (
                nome_arma_low == "katana"
                and prof_marcial_inv
                and not tradicao_linwu_aplicado
                and (ef_h.get("margem_ameaca_katana_marcial") or (hab.nome or "") == "Tradição de Lin-Wu")
            ):
                v_lw = int(ef_h.get("margem_ameaca_katana_marcial") or 1)
                margem_poderes.append(("Tradição de Lin-Wu", v_lw))
                tradicao_linwu_aplicado = True

        # Armeiro / Balística (Inventor, T20 p.68-69): usa Int no lugar de For/Des
        mod_int = mod_atributo(ficha, "int")
        if cat.get("proposito") == "Corpo a Corpo" and any(
            (h.efeitos or {}).get("armeiro_int_corpo_a_corpo") for h in ficha.habilidades
        ):
            if mod_int > mod_atributo(ficha, "for"):
                especial.append(f"Armeiro (Int +{mod_int} ataque/dano)")
        elif cat.get("proposito") == "À Distância" and any(
            (h.efeitos or {}).get("balistica_int_distancia") for h in ficha.habilidades
        ):
            if mod_int > mod_atributo(ficha, "des"):
                especial.append(f"Balística (Int +{mod_int} ataque)")

        cond_item = (getattr(item, "condicao", None) or "").strip()
        if cond_item == "Destruído":
            continue

        pericia_obj = (ficha.pericias or {}).get(teste)
        bonus_pericia_atq = int(pericia_obj.total) if pericia_obj else 0

        # Atributo alternativo por arma (mantém Luta/Pontaria, troca só o atributo dessa arma):
        # - Adaga (T20 JdA p.146): pode usar DES em vez de FOR nos testes de ataque
        # - Acuidade com Arma (p.124): armas corpo a corpo leves ou ágeis podem usar DES
        # - Armeiro / Balística (Inventor p.68-69): pode usar INT
        # - Tradição de Ayrelynn (Heróis): armas de fogo podem usar SAB
        # - Arma Mágica (T20 JdA p.176): pode usar atributo-chave de magias nos testes de ataque
        attr_base_teste = "for" if teste == "Luta" else ("car" if teste == "Atuação" else "des")
        opcoes_attr: List[str] = [attr_base_teste]
        tem_acuidade = any((h.nome or "") == "Acuidade com Arma" for h in ficha.habilidades)
        tem_armeiro = any((h.efeitos or {}).get("armeiro_int_corpo_a_corpo") for h in ficha.habilidades)
        tem_balistica = any((h.efeitos or {}).get("balistica_int_distancia") for h in ficha.habilidades)
        tem_ayrelynn = any((h.nome or "") == "Tradição de Ayrelynn" for h in ficha.habilidades)
        tem_arremesso_potente = any((h.nome or "") == "Arremesso Potente" for h in ficha.habilidades)
        abencoar_arma_ativo = (
            "sit:abencoar_arma:ativo" in conds
            and any((h.nome or "") == "Abençoar Arma" for h in ficha.habilidades)
        )

        magia_arma_magica = next(
            (m for m in (getattr(ficha.combate, "magias", None) or []) if (getattr(m, "nome", "") or "").strip().lower() == "arma mágica"),
            None,
        )
        buff_arma_magica = any(
            "arma mágica" in (getattr(b, "origem", "") or getattr(b, "nome", "") or "").strip().lower()
            for b in (getattr(ficha.status, "buffs", None) or [])
        )
        attr_arma_magica: Optional[str] = None
        if magia_arma_magica or buff_arma_magica:
            raw_am = (getattr(magia_arma_magica, "atributo_chave", None) or "").strip().lower()
            if not raw_am:
                from .custo_magia import obter_atributo_chave_magia
                raw_am = (obter_atributo_chave_magia(ficha) or "").strip().lower()
            if raw_am:
                attr_arma_magica = raw_am[:3]

        if teste == "Luta":
            if (
                cat.get("destreza_no_ataque")
                or (tem_acuidade and eh_leve_ou_agil)
                or (usa_armas_leves_ageis and (eh_leve_ou_agil or eh_arremesso))
            ):
                if "des" not in opcoes_attr:
                    opcoes_attr.append("des")
            if tem_armeiro and "int" not in opcoes_attr:
                opcoes_attr.append("int")
        elif teste == "Pontaria":
            if usa_armas_leves_ageis and eh_arremesso:
                especial.append("Armas Leves e Ágeis (DES no dano)")
            if tem_arremesso_potente and eh_arremesso and "for" not in opcoes_attr:
                opcoes_attr.append("for")
            if tem_balistica and "int" not in opcoes_attr:
                opcoes_attr.append("int")
            if tem_ayrelynn and categoria_arma == "Fogo" and "sab" not in opcoes_attr:
                opcoes_attr.append("sab")

        if abencoar_arma_ativo and "sab" not in opcoes_attr:
            opcoes_attr.append("sab")

        if attr_arma_magica and attr_arma_magica in ("int", "sab", "car") and attr_arma_magica not in opcoes_attr:
            opcoes_attr.append(attr_arma_magica)

        attr_esc_item = (getattr(item, "atributo_ataque", None) or "").strip().lower()[:3]
        attr_usado = attr_esc_item if attr_esc_item in opcoes_attr else attr_base_teste
        delta_attr_arma = 0
        if attr_usado != attr_base_teste:
            attr_pericia_atual = (
                (getattr(pericia_obj, "atributo_selecionado", None) or attr_base_teste).strip().lower()[:3]
                if pericia_obj else attr_base_teste
            )
            delta_attr_arma = mod_atributo(ficha, attr_usado) - mod_atributo(ficha, attr_pericia_atual)

        bonus_atq_item = bonus_pericia_atq + delta_attr_arma
        origem_troca_attr = ""
        if attr_usado != attr_base_teste:
            if teste == "Luta" and attr_usado == "des":
                if usa_armas_leves_ageis and (eh_leve_ou_agil or eh_arremesso) and not (tem_acuidade and eh_leve_ou_agil):
                    origem_troca_attr = "Armas Leves e Ágeis"
                    especial.append("Armas Leves e Ágeis (DES ataque/dano)")
                elif tem_acuidade and eh_leve_ou_agil:
                    origem_troca_attr = "Acuidade com Arma"
                    especial.append("Acuidade com Arma (DES ataque/dano)")
                else:
                    origem_troca_attr = item.nome
                    especial.append(f"{item.nome} (DES no ataque)")
            elif teste == "Pontaria" and attr_usado == "for" and tem_arremesso_potente and eh_arremesso:
                origem_troca_attr = "Arremesso Potente"
                especial.append("Arremesso Potente (FOR no ataque)")
            elif attr_usado == "sab" and abencoar_arma_ativo and not (
                teste == "Pontaria" and tem_ayrelynn and categoria_arma == "Fogo"
            ):
                origem_troca_attr = "Abençoar Arma"
                especial.append("Abençoar Arma (SAB ataque/dano)")
            elif attr_arma_magica and attr_usado == attr_arma_magica and not (
                (attr_usado == "int" and ((teste == "Luta" and tem_armeiro) or (teste == "Pontaria" and tem_balistica)))
                or (attr_usado == "sab" and (abencoar_arma_ativo or (teste == "Pontaria" and tem_ayrelynn and categoria_arma == "Fogo")))
            ):
                origem_troca_attr = "Arma Mágica"
                especial.append(f"Arma Mágica ({attr_usado.upper()} no ataque)")
            elif attr_usado == "int":
                origem_troca_attr = "Armeiro" if teste == "Luta" else "Balística"
                especial.append("Armeiro (INT no ataque)" if teste == "Luta" else "Balística (INT no ataque)")
            elif attr_usado == "sab":
                origem_troca_attr = "Tradição de Ayrelynn"
                especial.append("Tradição de Ayrelynn (SAB no ataque)")

        # Detalhamento completo no tooltip de ataque (mesma transparência das perícias)
        atq_fontes: List[str] = []
        calc_pericia = getattr(pericia_obj, "calculo", None) if pericia_obj else None
        fontes_pericia = getattr(calc_pericia, "fontes", None) or []
        if fontes_pericia:
            atq_fontes.append(f"Perícia {teste}: {bonus_atq_item:+d}")
            substituiu_attr = False
            for fp in fontes_pericia:
                cat_fp = (getattr(fp, "categoria", "") or "").strip().lower()
                nome_fp = getattr(fp, "fonte", "") or ""
                val_fp = int(getattr(fp, "valor", 0) or 0)
                if attr_usado != attr_base_teste and not substituiu_attr and (
                    cat_fp == "atributo" or nome_fp.lower().startswith("atributo:")
                ):
                    mod_u = mod_atributo(ficha, attr_usado)
                    rotulo_attr = f"  ↳ Atributo: {attr_usado.upper()} ({origem_troca_attr})" if origem_troca_attr else f"  ↳ Atributo: {attr_usado.upper()}"
                    atq_fontes.append(f"{rotulo_attr}: {mod_u:+d}")
                    substituiu_attr = True
                elif val_fp != 0 or cat_fp == "atributo":
                    atq_fontes.append(f"  ↳ {nome_fp}: {val_fp:+d}")
            if attr_usado != attr_base_teste and not substituiu_attr:
                mod_u = mod_atributo(ficha, attr_usado)
                rotulo_attr = f"  ↳ Atributo: {attr_usado.upper()} ({origem_troca_attr})" if origem_troca_attr else f"  ↳ Atributo: {attr_usado.upper()}"
                atq_fontes.insert(1, f"{rotulo_attr}: {mod_u:+d}")
        else:
            if attr_usado != attr_base_teste:
                atq_fontes = [f"{teste} ({attr_usado.upper()}): {bonus_atq_item:+d}"]
            else:
                atq_fontes = [f"{teste}: {bonus_pericia_atq:+d}"]

        # Bônus específico da arma (ex.: Tradição de Heredrimm, Foco em Arma)
        ba_mapa = getattr(ficha.combate, "bonus_ataque_arma", None) or {}
        ba_arma = int(ba_mapa.get(nome_arma_low) or ba_mapa.get(item.nome) or 0)
        if ba_arma:
            bonus_atq_item += ba_arma
            atq_fontes.append(f"Bônus na arma: {ba_arma:+d}")

        # Bônus geral em ataques com armas (ex.: Herança de Werra +1)
        for _h_ba in (ficha.habilidades or []):
            _v_ba = int((_h_ba.efeitos or {}).get("bonus_ataque_armas") or 0)
            if _v_ba:
                bonus_atq_item += _v_ba
                atq_fontes.append(f"{_h_ba.nome}: {_v_ba:+d}")

        # Poderes condicionais/passivos de ataque na arma (Bravata Imprudente, Armas da Ambição)
        for nome_ap, val_ap in atq_poderes:
            bonus_atq_item += val_ap
            atq_fontes.append(f"Poder ({nome_ap}): {val_ap:+d}")

        mels_item = list(getattr(item, "melhorias", None) or [])
        mels_set = set(mels_item)
        mat_item = (getattr(item, "material_especial", None) or "").strip()
        encs_item = list(getattr(item, "encantos", None) or [])
        encs_set = set(encs_item)

        # Melhorias de ataque (T20 JdA p.164-165): Certeira (+1) / Pungente (+2 total, substitui Certeira)
        if "Pungente" in mels_set:
            bonus_atq_item += 2
            atq_fontes.append("Melhoria (Pungente): +2")
            especial.append("Pungente (+2 ataque)")
        elif "Certeira" in mels_set:
            bonus_atq_item += 1
            atq_fontes.append("Melhoria (Certeira): +1")
            especial.append("Certeira (+1 ataque)")

        # Encantos de ataque (T20 JdA p.335-336): Magnífica (+4), Energética (+4), Formidável (+2), Esmagador (+2 escudo)
        if "Magnífica" in encs_set:
            bonus_atq_item += 4
            atq_fontes.append("Encanto (Magnífica): +4")
            especial.append("Magnífica (+4 ataque/dano)")
        elif "Energética" in encs_set:
            bonus_atq_item += 4
            atq_fontes.append("Encanto (Energética): +4")
            especial.append("Energética (+4 ataque, ignora 20 RD, dano de essência)")
        elif "Formidável" in encs_set:
            bonus_atq_item += 2
            atq_fontes.append("Encanto (Formidável): +2")
            especial.append("Formidável (+2 ataque/dano)")
        if "Esmagador" in encs_set:
            bonus_atq_item += 2
            atq_fontes.append("Encanto (Esmagador): +2")
            especial.append("Esmagador (+2 ataque/dano, +1 passo)")

        if "desbalanceada" in cat.get("habilidades", []):
            bonus_atq_item -= 2
            atq_fontes.append("Desbalanceada: -2")
        if not proficiente:
            especial.append("-5 ataque (não proficiente)")
            bonus_atq_item -= 5
            atq_fontes.append("Não proficiente: -5")
        if cond_item == "Avariado":
            bonus_atq_item -= 5
            especial.append("Avariado (-5 ataque)")
            atq_fontes.append("Avariado: -5")

        bonus_atq_str = f"+{bonus_atq_item}" if bonus_atq_item >= 0 else str(bonus_atq_item)
        atq_fontes.append(f"Total: {bonus_atq_str}")

        # Melhorias de dano: Cruel (+1) / Atroz (+2 total, substitui Cruel) + Materiais Especiais + Encantos
        dano_orig_arma = cat.get("dano") or "-"
        tem_dano_base = dano_orig_arma not in ("-", "—", "")
        dano_base_arma = dano_orig_arma
        dano_fontes_arma = [f"Dado base ({item.nome}): {dano_orig_arma}"]
        tamanho_char = (getattr(ficha.descricao, "tamanho", None) or "Médio").strip()
        delta_tam = {"Minúsculo": -1, "Pequeno": 0, "Médio": 0, "Grande": 1, "Enorme": 2, "Colossal": 3}.get(tamanho_char, 0)
        passo_poderes_total = sum(p for _, p in passos_poderes)
        passo_extra_arma = (
            delta_tam
            + (1 if mat_item == "Adamante" else 0)
            + (1 if "Esmagador" in encs_set else 0)
            + passo_poderes_total
        )
        if passo_extra_arma != 0 and tem_dano_base:
            import re as _re_tam
            from .situacionais import _subir_passo_dano
            m_dupla_tam = _re_tam.match(r"^(\d+d\d+)/(\d+d\d+)(.*)$", dano_base_arma.strip())
            m_tam = _re_tam.match(r"^(\d+d\d+)(.*)$", dano_base_arma.strip()) if not m_dupla_tam else None
            mudou_passo = False
            if m_dupla_tam:
                n1 = _subir_passo_dano(m_dupla_tam.group(1), passo_extra_arma)
                n2 = _subir_passo_dano(m_dupla_tam.group(2), passo_extra_arma)
                if n1 != m_dupla_tam.group(1) or n2 != m_dupla_tam.group(2):
                    dano_base_arma = f"{n1}/{n2}{m_dupla_tam.group(3)}"
                    mudou_passo = True
            elif m_tam:
                novo_d = _subir_passo_dano(m_tam.group(1), passo_extra_arma)
                if novo_d != m_tam.group(1):
                    dano_base_arma = f"{novo_d}{m_tam.group(2)}"
                    mudou_passo = True
            if mudou_passo:
                if delta_tam != 0:
                    dano_fontes_arma.append(f"Tamanho ({tamanho_char}, {delta_tam:+d} passo)")
                if mat_item == "Adamante":
                    dano_fontes_arma.append("Material (Adamante): +1 passo")
                    especial.append("Adamante (+1 passo de dano)")
                if "Esmagador" in encs_set:
                    dano_fontes_arma.append("Encanto (Esmagador): +1 passo")
                for nome_pp, val_pp in passos_poderes:
                    dano_fontes_arma.append(f"Poder ({nome_pp}): {val_pp:+d} passo")

        # Atributo na rolagem de dano (T20 JdA p.142, 148, 224 + Heróis de Arton):
        # - Corpo a corpo e Arremesso aplicam FOR (inclusive negativa);
        # - Armas de disparo só aplicam FOR quando têm `for_no_dano` (Arco longo, Funda, Arco de guerra, Balestra);
        # - Substituições: Acuidade com Arma / Armas Leves e Ágeis (DES), Armeiro (INT), Abençoar Arma (SAB);
        # - Adaga (sem Acuidade/regra opcional) e Arma Mágica trocam apenas o ataque, não o dano;
        # - Estilo de Disparo soma DES (ou INT c/ Balística, SAB c/ Tradição de Ayrelynn) em armas de disparo;
        # - Clava-grão (Heróis de Arton): soma SAB no dano (+2 se já aplica SAB por outra habilidade).
        if tem_dano_base:
            eh_cac = cat.get("proposito") == "Corpo a Corpo"
            eh_disparo = cat.get("proposito") == "À Distância" and not eh_arremesso
            tem_estilo_disparo = any(
                (h.nome or "") == "Estilo de Disparo" or (h.efeitos or {}).get("dano_atributo_extra") == "des"
                for h in ficha.habilidades
            )

            attr_dano: Optional[str] = None
            rotulo_attr_dano = ""
            usa_sab_abencoar = (
                attr_usado == "sab"
                and abencoar_arma_ativo
                and not (teste == "Pontaria" and tem_ayrelynn and categoria_arma == "Fogo")
            )
            if usa_sab_abencoar and (eh_cac or eh_arremesso or cat.get("for_no_dano")):
                attr_dano = "sab"
                rotulo_attr_dano = "Atributo (SAB — Abençoar Arma)"
            elif eh_cac:
                if attr_usado == "des" and usa_armas_leves_ageis and (eh_leve_ou_agil or eh_arremesso) and not (tem_acuidade and eh_leve_ou_agil):
                    attr_dano = "des"
                    rotulo_attr_dano = "Atributo (DES — Armas Leves e Ágeis)"
                elif attr_usado == "des" and tem_acuidade and eh_leve_ou_agil:
                    attr_dano = "des"
                    rotulo_attr_dano = "Atributo (DES — Acuidade com Arma)"
                elif attr_usado == "int" and tem_armeiro:
                    attr_dano = "int"
                    rotulo_attr_dano = "Atributo (INT — Armeiro)"
                else:
                    attr_dano = "for"
                    rotulo_attr_dano = "Atributo (FOR)"
            elif eh_arremesso:
                if (tem_acuidade or usa_armas_leves_ageis) and mod_atributo(ficha, "des") > mod_atributo(ficha, "for"):
                    attr_dano = "des"
                    rotulo_attr_dano = (
                        "Atributo (DES — Acuidade com Arma)"
                        if tem_acuidade
                        else "Atributo (DES — Armas Leves e Ágeis)"
                    )
                else:
                    attr_dano = "for"
                    rotulo_attr_dano = "Atributo (FOR)"
            elif eh_disparo and cat.get("for_no_dano"):
                attr_dano = "for"
                rotulo_attr_dano = "Atributo (FOR)"

            if attr_dano is not None:
                val_attr_dano = mod_atributo(ficha, attr_dano)
                if val_attr_dano != 0:
                    bonus_dano_arma += val_attr_dano
                    dano_fontes_arma.append(f"{rotulo_attr_dano}: {val_attr_dano:+d}")

            if eh_disparo and tem_estilo_disparo:
                if usa_sab_abencoar:
                    attr_disp = "sab"
                    rotulo_disp = "Estilo de Disparo (SAB — Abençoar Arma)"
                elif attr_usado == "int" and tem_balistica:
                    attr_disp = "int"
                    rotulo_disp = "Estilo de Disparo (INT — Balística)"
                elif attr_usado == "sab" and tem_ayrelynn and categoria_arma == "Fogo":
                    attr_disp = "sab"
                    rotulo_disp = "Estilo de Disparo (SAB — Tradição de Ayrelynn)"
                else:
                    attr_disp = "des"
                    rotulo_disp = "Estilo de Disparo (DES)"
                val_disp = mod_atributo(ficha, attr_disp)
                if val_disp > 0:
                    bonus_dano_arma += val_disp
                    dano_fontes_arma.append(f"{rotulo_disp}: +{val_disp}")

            # Clava-grão (Heróis de Arton p.214): aplica Sabedoria às rolagens de dano (+2 se já aplica SAB por outra habilidade)
            if nome_arma_low == "clava-grão":
                if attr_dano == "sab":
                    bonus_dano_arma += 2
                    dano_fontes_arma.append("Clava-grão (já usa SAB): +2")
                else:
                    mod_sab_cg = mod_atributo(ficha, "sab")
                    if mod_sab_cg > 0:
                        bonus_dano_arma += mod_sab_cg
                        dano_fontes_arma.append(f"Clava-grão (SAB): +{mod_sab_cg}")

        if "Atroz" in mels_set:
            bonus_dano_arma += 2
            dano_fontes_arma.append("Melhoria (Atroz): +2")
            especial.append("Atroz (+2 dano)")
        elif "Cruel" in mels_set:
            bonus_dano_arma += 1
            dano_fontes_arma.append("Melhoria (Cruel): +1")
            especial.append("Cruel (+1 dano)")

        if "Magnífica" in encs_set:
            bonus_dano_arma += 4
            dano_fontes_arma.append("Encanto (Magnífica): +4")
        elif "Formidável" in encs_set:
            bonus_dano_arma += 2
            dano_fontes_arma.append("Encanto (Formidável): +2")
        if "Esmagador" in encs_set:
            bonus_dano_arma += 2
            dano_fontes_arma.append("Encanto (Esmagador): +2")

        if mat_item == "Gelo Eterno":
            bonus_dano_arma += 2
            dano_fontes_arma.append("Material (Gelo Eterno): +2 frio")
            especial.append("Gelo Eterno (+2 dano de frio)")
        if mat_item == "Aço-Rubi":
            especial.append("Aço-Rubi (ignora 10 RD e imunidade a crítico de lefeu)")

        dados_extras_lista: List[str] = []
        if mat_item == "Matéria Vermelha":
            dados_extras_lista.append("+1d6")
            dano_fontes_arma.append("Material (Matéria Vermelha): +1d6")
            especial.append("Matéria Vermelha (+1d6 dano)")

        _ENCANTOS_DADO_EXTRA = [
            ("Flamejante", "+1d6", "fogo"),
            ("Congelante", "+1d6", "frio"),
            ("Elétrica", "+1d6", "eletricidade"),
            ("Corrosiva", "+1d6", "ácido"),
            ("Cristalina", "+1d6", "luz"),
            ("Tumular", "+1d8", "trevas"),
            ("Piedosa", "+1d8", "não letal"),
        ]
        for enc_nome, enc_dado, enc_tipo in _ENCANTOS_DADO_EXTRA:
            if enc_nome in encs_set:
                dados_extras_lista.append(enc_dado)
                dano_fontes_arma.append(f"Encanto ({enc_nome}): {enc_dado} {enc_tipo}")
                especial.append(f"{enc_nome} ({enc_dado} {enc_tipo})")

        if dado_escaramuca is not None:
            nome_esc, die_esc = dado_escaramuca
            dados_extras_lista.append(die_esc)
            dano_fontes_arma.append(f"Poder ({nome_esc}): {die_esc}")

        dano_final_arma = dano_base_arma
        if tem_dano_base:
            for d_ext in dados_extras_lista:
                dano_final_arma = f"{dano_final_arma}{d_ext}"
            if bonus_dano_arma:
                dano_final_arma = f"{dano_final_arma}{bonus_dano_arma:+d}"
        _chaves_ja_listadas = (
            "Atroz", "Cruel", "Adamante", "Gelo Eterno", "Matéria Vermelha",
            "Magnífica", "Formidável", "Energética", "Esmagador",
            "Flamejante", "Congelante", "Elétrica", "Corrosiva", "Cristalina", "Tumular", "Piedosa",
            "Acuidade com Arma", "Armas Leves e Ágeis", "Armeiro (", "Abençoar Arma (",
            "Mestre em Arma (", "Campeão (", "Escaramuça", "não soma no dano",
        )
        for esp_item in especial:
            if "dano" in esp_item.lower() and not any(k in esp_item for k in _chaves_ja_listadas):
                dano_fontes_arma.append(esp_item)
        dano_fontes_arma.append(f"Total: {dano_final_arma}")

        # Crítico: Ameaçadora (duplica margem ANTES de aumentos), Precisa (+1 margem), Maciça (+1 mult), Mitral (+1 margem)
        # + poderes de margem/multiplicador (En Garde, Bravata Imprudente, Armas da Ambição, Arsenal das Profundezas, Tradição de Lin-Wu)
        critico_base = cat.get("critico") or "-"
        critico_final = critico_base
        critico_fontes_arma = [f"Base ({item.nome}): {critico_base}"] if critico_base != "-" else []
        margem_ameacadora = 0
        if "Ameaçadora" in encs_set and critico_base != "-":
            import re as _re_crit
            m_cb = _re_crit.match(r"^(\d+)(?:-20)?(?:/x(\d+))?$|^x(\d+)$", critico_base.strip())
            if m_cb:
                margem_orig = int(m_cb.group(1)) if m_cb.group(1) else 20
                faixa_orig = max(1, 21 - margem_orig)  # ex.: 20->1, 19-20->2, 18-20->3
                margem_ameacadora = faixa_orig  # duplicar faixa adiciona faixa_orig à margem
        margem_mel = (
            margem_ameacadora
            + (1 if "Precisa" in mels_set else 0)
            + (1 if mat_item == "Mitral" else 0)
            + sum(v for _, v in margem_poderes)
        )
        mult_mel = (1 if "Maciça" in mels_set else 0) + sum(v for _, v in mult_poderes)
        if (margem_mel or mult_mel) and critico_base != "-":
            from .situacionais import _ajustar_critico
            critico_final = _ajustar_critico(critico_base, margem_mel, mult_mel)
            if "Ameaçadora" in encs_set:
                critico_fontes_arma.append(f"Encanto (Ameaçadora): dobra margem (+{margem_ameacadora})")
                especial.append("Ameaçadora (dobra margem de ameaça)")
            if "Precisa" in mels_set:
                critico_fontes_arma.append("Melhoria (Precisa): +1 margem")
                especial.append("Precisa (+1 margem)")
            if mat_item == "Mitral":
                critico_fontes_arma.append("Material (Mitral): +1 margem")
                especial.append("Mitral (+1 margem)")
            if "Maciça" in mels_set:
                critico_fontes_arma.append("Melhoria (Maciça): +1 multiplicador")
                especial.append("Maciça (+1 multiplicador)")
            for nome_mp, val_mp in margem_poderes:
                critico_fontes_arma.append(f"Poder ({nome_mp}): +{val_mp} margem")
            for nome_mlp, val_mlp in mult_poderes:
                critico_fontes_arma.append(f"Poder ({nome_mlp}): +{val_mlp} multiplicador")
            critico_fontes_arma.append(f"Total: {critico_final}")

        if "Lancinante" in encs_set:
            if regra_opcional_ativa(ficha, "lancinante_revisado"):
                import re as _re_lanc
                m_mult = _re_lanc.search(r"x(\d+)", str(critico_final))
                mult_crit = int(m_mult.group(1)) if m_mult else 2
                bonus_lanc = 10 * mult_crit
                critico_fontes_arma.append(
                    f"Encanto (Lancinante Revisado): +{bonus_lanc} dano em críticos (Dilacerante x{mult_crit})"
                )
                especial.append(f"Lancinante Revisado (+{bonus_lanc} dano em críticos)")
            else:
                critico_fontes_arma.append("Encanto (Lancinante): crítico multiplica bônus numéricos")
                especial.append("Lancinante (crítico multiplica bônus numéricos)")
        elif "Dilacerante" in encs_set:
            critico_fontes_arma.append("Encanto (Dilacerante): +10 dano em críticos")
            especial.append("Dilacerante (+10 dano em críticos)")

        # Encantos especiais/condicionais restantes registrados em `especial`
        opcs_item = dict(getattr(item, "opcoes_melhorias", None) or {})
        _ENCANTOS_JA_TRATADOS = {
            "Magnífica", "Formidável", "Energética", "Esmagador",
            "Flamejante", "Congelante", "Elétrica", "Corrosiva", "Cristalina", "Tumular", "Piedosa",
            "Ameaçadora", "Lancinante", "Dilacerante",
        }
        for enc_extra in encs_item:
            if enc_extra not in _ENCANTOS_JA_TRATADOS:
                opc_val = (opcs_item.get(enc_extra) or "").strip()
                if opc_val:
                    especial.append(f"Encanto: {enc_extra} ({opc_val})")
                else:
                    especial.append(f"Encanto: {enc_extra}")

        # Melhorias especiais/com escolha registradas em `especial`
        for mel_esp, sufixo_padrao in (
            ("Injeção alquímica", "2 doses"),
            ("Harmonizada", "−1 PM"),
            ("Penetrante", "ignora 5 RD"),
            ("Farpada", "crítico causa sangramento"),
            ("Guarda", "+1 Defesa"),
            ("Pressurizada", "+2 atq/dano ao acionar"),
            ("Conduíte", "Abençoar Arma −1 PM"),
        ):
            if mel_esp in mels_set:
                opc_val = (opcs_item.get(mel_esp) or "").strip()
                if opc_val:
                    especial.append(f"{mel_esp} ({opc_val})")
                else:
                    especial.append(f"{mel_esp} ({sufixo_padrao})")

        tipo_dano_final = "Essência" if "Energética" in encs_set else (cat.get("tipo") or "-")

        ataques.append(Ataque(
            nome=item.nome,
            bonus_ataque=bonus_atq_str,
            dano=dano_final_arma,
            critico=critico_final,
            tipo=tipo_dano_final,
            alcance=cat.get("alcance") or "Curto",
            teste=teste,
            especial="; ".join(especial),
            fonte="Equipamento",
            cd_fontes=atq_fontes,
            dano_fontes=dano_fontes_arma,
            critico_fontes=critico_fontes_arma,
            atributos_ataque_opcoes=opcoes_attr if len(opcoes_attr) > 1 else [],
            atributo_ataque_usado=attr_usado if len(opcoes_attr) > 1 else None,
        ))
    return ataques


def sincronizar_ataques_equipamento(ficha: Personagem) -> None:
    """Remove ataques de equipamento antigos e re-injeta os atuais."""
    ficha.combate.ataques = [
        a for a in ficha.combate.ataques if a.fonte != "Equipamento"
    ] + ataques_de_equipamento(ficha)


def calcular_penalidade_armadura(ficha: Personagem) -> int:
    """Penalidade acumulada de armadura vestida + escudo empunhado + sobrecarga."""
    pen = 0
    for item in ficha.inventario.equipamentos:
        if not item.equipado:
            continue
        if (getattr(item, "condicao", None) or "").strip() == "Destruído":
            continue
        cat = catalogo_do_item(item.nome)
        if not cat:
            continue
        # Armadura vestida (tipo_armadura: Leve/Pesada/Escudo)
        tipo_arm = cat.get("tipo_armadura")
        if tipo_arm in ["Leve", "Pesada", "Escudo"]:
            pen_item = abs(cat.get("penalidade_armadura", 0))
            mels = set(getattr(item, "melhorias", None) or [])
            mat = (getattr(item, "material_especial", None) or "").strip()
            if "Reforçada" in mels:
                pen_item += 1
            if "Sob medida" in mels:
                pen_item -= 2
            elif "Ajustada" in mels:
                pen_item -= 1
            if mat == "Mitral":
                pen_item -= 2
            pen += max(0, pen_item)
        elif (item.nome or "").strip().lower() == "casaco longo":
            pen += 2
    # Penalidade de armadura intrínseca de habilidades (ex.: Chassi do Golem, Peças Metálicas do Yidishan)
    for hab in (ficha.habilidades or []):
        pen_hab = (hab.efeitos or {}).get("penalidade_armadura", 0)
        if pen_hab:
            pen += abs(int(pen_hab))
    # Sobrecarga: -5 (regra p.141: "penalidade de armadura -5")
    if ficha.inventario.sobrecargado:
        pen += 5
    return pen
