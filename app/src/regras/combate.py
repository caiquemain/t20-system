import logging
from typing import Dict
from ..models import Personagem, Ataque
from ..dados_classes import DADOS_CLASSES

logger = logging.getLogger("RegrasT20")


_CANON_PROF: Dict[str, str] = {
    "armas simples": "Armas Simples",
    "armas marciais": "Armas Marciais",
    "armas exóticas": "Armas Exóticas",
    "armas exoticas": "Armas Exóticas",
    "armas de fogo": "Armas de Fogo",
    "armaduras leves": "Armaduras Leves",
    "armaduras pesadas": "Armaduras Pesadas",
    "escudos": "Escudos",
}


def normalizar_proficiencia(nome: str) -> str:
    txt = str(nome or "").strip()
    if not txt:
        return ""
    return _CANON_PROF.get(txt.lower(), txt)


def calcular_proficiencias_e_sentidos(ficha: Personagem):
    logger.info("--- [5.1] Proficiências ---")
    mapa: Dict[str, str] = {}

    def _add(val: str):
        norm = normalizar_proficiencia(val)
        if norm:
            mapa.setdefault(norm.lower(), norm)

    # T20 JdA p.32: apenas a classe primária (1º nível) concede proficiências; multiclasse NÃO concede.
    if ficha.classes:
        classe_primaria = next((c for c in ficha.classes if getattr(c, "primaria", False)), ficha.classes[0])
        for p in DADOS_CLASSES.get(classe_primaria.nome or "", {}).get("proficiencias", []):
            _add(p)

    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        if efeitos.get("visao_escuro"):
            _add("Visão no Escuro")
        if efeitos.get("visao_penumbra"):
            _add("Visão na Penumbra")
        if efeitos.get("sentido") == "Faro":
            _add("Faro")
        for k in ("proficiencia_armas", "proficiencia_simples", "proficiencia_adicional", "proficiencia_add"):
            val = efeitos.get(k)
            if isinstance(val, list):
                for p in val:
                    _add(str(p).capitalize() if k in ("proficiencia_armas", "proficiencia_simples") else str(p))
            elif isinstance(val, str):
                _add(val)
        if efeitos.get("proficiencia_marciais") is True or efeitos.get("proficiencia_marcial") is True:
            _add("Armas Marciais")
        if efeitos.get("proficiencia_escudos") is True or efeitos.get("proficiencia_escudo") is True:
            _add("Escudos")
        if efeitos.get("proficiencia_fogo") is True:
            _add("Armas de Fogo")
        prof_esc = efeitos.get("proficiencia_escolha") or efeitos.get("proficiencia")
        if isinstance(prof_esc, str) and prof_esc.strip():
            _add(prof_esc)
        if "imunidade_penalidade_mov" in efeitos:
            if "armadura" in efeitos["imunidade_penalidade_mov"]:
                _add("Movimento s/ Pen. Armadura")

    ficha.proficiencias = sorted(mapa.values())


def _casa_arma_escolha(nome_ataque: str, alvo_esc: str) -> bool:
    """Verifica se uma escolha de arma (Foco/Especialização/Mestre em Arma) casa com um ataque natural/desarmado."""
    na = (nome_ataque or "").strip().lower()
    al = (alvo_esc or "").strip().lower()
    if not na or not al:
        return False
    if na == al:
        return True
    base = na.split("(", 1)[0].strip()
    if base == al:
        return True
    # Singular/plural para Garra / Garras
    if al in ("garra", "garras") and base in ("garra", "garras"):
        return True
    return False


def sincronizar_ataques(ficha: Personagem):
    logger.info("--- [5.3] Ataques Naturais e Desarmado ---")
    ficha.combate.multiplicador_critico_bonus = 0  # reset idempotente

    # 🧹 Remove ataques derivados ANTES de recriar (evita órfãos em troca de raça/forma/poder)
    if ficha.combate and ficha.combate.ataques:
        ficha.combate.ataques = [
            a for a in ficha.combate.ataques
            if a.fonte not in ("Racial", "Licantropia", "Poder")
        ]

    _sincronizar_bonus_armas(ficha)

    p_luta = (ficha.pericias or {}).get("Luta")
    luta_val = int(p_luta.total) if p_luta else 0
    luta_str = f"+{luta_val}" if luta_val >= 0 else str(luta_val)
    luta_fontes = [f"Luta: {luta_str}", f"Total: {luta_str}"]

    from .inventario import mod_atributo
    from .situacionais import _subir_passo_dano, _ajustar_critico
    from ..dados_equipamentos import ajustar_passo_dano

    for_mod_nat = mod_atributo(ficha, "for")
    des_mod_nat = mod_atributo(ficha, "des")
    con_mod_nat = mod_atributo(ficha, "con")
    tamanho_char = (getattr(ficha.descricao, "tamanho", None) or "Médio").strip()
    delta_tam = {"Minúsculo": -1, "Pequeno": 0, "Médio": 0, "Grande": 1, "Enorme": 2, "Colossal": 3}.get(tamanho_char, 0)

    conds_comb = {str(c).strip() for c in (getattr(ficha, "condicoes_ativas", None) or [])}

    novos = []
    tem_dentes_afiados = False
    tem_membros_extras = False
    tem_presas_primordiais = False
    margem_presas_afiadas = 0
    tem_armas_ambicao = False
    v_atq_amb = 0
    v_mrg_amb = 0
    passo_global_nat = 0
    bonus_nat_dano = 0
    bonus_cac_geral = 0

    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        nome_h = (hab.nome or "").strip()

        mult_bonus = efeitos.get("multiplicador_critico_bonus", 0)
        if mult_bonus:
            ficha.combate.multiplicador_critico_bonus += int(mult_bonus)

        if efeitos.get("dano_armas_naturais_bonus"):
            bonus_nat_dano += int(efeitos["dano_armas_naturais_bonus"])
        if efeitos.get("bonus_dano_corpo_a_corpo"):
            bonus_cac_geral += int(efeitos["bonus_dano_corpo_a_corpo"])
        if efeitos.get("passo_dano_global") or nome_h == "Campeão":
            passo_global_nat = max(passo_global_nat, int(efeitos.get("passo_dano_global") or 1))
        if efeitos.get("armas_naturais_margem_ameaca") or nome_h == "Presas Afiadas":
            margem_presas_afiadas += int(efeitos.get("armas_naturais_margem_ameaca") or 2)
        if (
            not tem_armas_ambicao
            and (
                efeitos.get("ataque_proficiente_bonus")
                or efeitos.get("margem_ameaca_proficiente_bonus")
                or nome_h == "Armas da Ambição"
            )
        ):
            tem_armas_ambicao = True
            v_atq_amb = int(efeitos.get("ataque_proficiente_bonus") or 1)
            v_mrg_amb = int(efeitos.get("margem_ameaca_proficiente_bonus") or 1)

        if nome_h == "Dentes Afiados" or (
            efeitos.get("arma_natural_mordida") and nome_h != "Presas Primordiais"
        ):
            tem_dentes_afiados = True
        if nome_h == "Membros Extras" or efeitos.get("membros_extras"):
            tem_membros_extras = True
        if nome_h == "Presas Primordiais":
            tem_presas_primordiais = True

        raw = efeitos.get("arma_natural")
        if raw:
            if isinstance(raw, dict):
                nome_nat = raw.get("nome", "Arma")
                crit_nat = raw.get("critico", "x2")
                novos.append(Ataque(
                    nome=nome_nat, bonus_ataque=luta_str, teste="Luta",
                    dano=raw.get("dano", "1d4"), critico=crit_nat,
                    tipo=raw.get("tipo", "Impacto"), alcance=raw.get("alcance", "Curto"),
                    fonte="Racial", cd_fontes=list(luta_fontes),
                    critico_fontes=[f"Base ({nome_nat}): {crit_nat}"],
                ))
            elif isinstance(raw, str):
                partes = raw.split(" ", 1)
                novos.append(Ataque(
                    nome=partes[0], bonus_ataque=luta_str, teste="Luta",
                    dano=partes[1] if len(partes) > 1 else "1d4",
                    critico="x2", tipo="Impacto", alcance="Curto",
                    fonte="Racial", cd_fontes=list(luta_fontes),
                    critico_fontes=[f"Base ({partes[0]}): x2"],
                ))

    # Armas naturais concedidas por poderes da Tormenta (passivas)
    if tem_dentes_afiados:
        novos.append(Ataque(
            nome="Mordida (Dentes Afiados)", bonus_ataque=luta_str, teste="Luta",
            dano="1d4", critico="x2", tipo="Corte", alcance="Curto",
            fonte="Poder", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Mordida): x2"],
            especial="1 PM: ataque extra ao agredir com outra arma (1x/rodada)",
        ))
    if tem_membros_extras:
        novos.append(Ataque(
            nome="Patas Insetoides (Membros Extras)", bonus_ataque=luta_str, teste="Luta",
            dano="1d4", critico="x2", tipo="Corte", alcance="Curto",
            fonte="Poder", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Patas Insetoides): x2"],
            especial="Duas patas; 2 PM ao agredir: ataque extra com cada (ou armas leves com Ambidestria/Estilo de Duas Armas)",
        ))

    # Licantropia (Bestiário de Arton, p. 111) & Forma de Lobo (Vampiro, p. 161)
    if "licantropia_hibrida" in conds_comb:
        novos.append(Ataque(
            nome="Mordida (Licantropo)", bonus_ataque=luta_str, teste="Luta",
            dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
            fonte="Licantropia", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Mordida): x2"],
            especial="1 PM: ataque extra ao agredir com outra arma; transmite licantropia (Fort CD Con)",
        ))
        novos.append(Ataque(
            nome="Garra (Licantropo)", bonus_ataque=luta_str, teste="Luta",
            dano="1d6", critico="x2", tipo="Corte", alcance="Curto",
            fonte="Licantropia", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Garra): x2"],
            especial="Duas garras; 1 PM: ataque extra com garra livre; compatível com Estilo de Duas Armas",
        ))
    elif "licantropia_lupina" in conds_comb:
        novos.append(Ataque(
            nome="Mordida (Licantropo)", bonus_ataque=luta_str, teste="Luta",
            dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
            fonte="Licantropia", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Mordida): x2"],
            especial="1 PM: ataque extra ao agredir; 1 PM: manobra derrubar ao acertar; transmite licantropia",
        ))

    if "sit:forma_de_lobo:forma_lobo" in conds_comb and "sit:forma_de_morcego:forma_morcego" not in conds_comb:
        mordida_existente = next(
            (a for a in novos if "mordida" in (a.nome or "").lower()),
            None,
        )
        if mordida_existente and mordida_existente.dano:
            dano_ant = mordida_existente.dano
            dano_up = ajustar_passo_dano(dano_ant, 1)
            if dano_up != dano_ant:
                mordida_existente.dano = dano_up
                mordida_existente.dano_fontes = list(mordida_existente.dano_fontes or []) + [
                    f"Forma de Lobo: +1 passo ({dano_ant} → {dano_up})"
                ]
        else:
            novos.append(Ataque(
                nome="Mordida (Forma de Lobo)", bonus_ataque=luta_str, teste="Luta",
                dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
                fonte="Licantropia", cd_fontes=list(luta_fontes),
                critico_fontes=["Base (Mordida Forma de Lobo): x2"],
            ))

    # Presas Primordiais (Megalokk, T20 JdA): ativo via toggle situacional -> 1d6 perfuração ou +2 passos na mordida existente
    if tem_presas_primordiais and "sit:presas_primordiais:mordida" in conds_comb:
        mordida_exist_pp = next(
            (a for a in novos if "mordida" in (a.nome or "").lower()),
            None,
        )
        if mordida_exist_pp and mordida_exist_pp.dano:
            dano_ant_pp = mordida_exist_pp.dano
            dano_up_pp = _subir_passo_dano(dano_ant_pp, 2)
            if dano_up_pp != dano_ant_pp:
                mordida_exist_pp.dano = dano_up_pp
                mordida_exist_pp.dano_fontes = list(mordida_exist_pp.dano_fontes or []) + [
                    f"Presas Primordiais: +2 passos ({dano_ant_pp} → {dano_up_pp})"
                ]
        else:
            novos.append(Ataque(
                nome="Mordida (Presas Primordiais)", bonus_ataque=luta_str, teste="Luta",
                dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
                fonte="Poder", cd_fontes=list(luta_fontes),
                critico_fontes=["Base (Mordida Primordial): x2"],
                especial="1 PM: ataque extra com a mordida (cena)",
            ))

    # Mapas de bônus por escolha de arma (Foco em Arma, Especialização em Arma, Mestre em Arma)
    ba_mapa = getattr(ficha.combate, "bonus_ataque_arma", None) or {}
    bd_mapa = getattr(ficha.combate, "bonus_dano_arma", None) or {}
    mestres_armas: list[tuple[str, int]] = []
    esp_armas: list[tuple[str, int]] = []
    for h in ficha.habilidades:
        ef_h = h.efeitos or {}
        esc_h = h.escolhas_aplicadas or {}
        arma_esc = str(esc_h.get("arma") or esc_h.get("arma_escolhida") or "").strip().lower()
        if not arma_esc:
            continue
        if ef_h.get("mestre_arma_passo_dano") or (h.nome or "") == "Mestre em Arma":
            mestres_armas.append((arma_esc, int(ef_h.get("mestre_arma_passo_dano") or 1)))
        if ef_h.get("especializacao_arma_dano"):
            esp_armas.append((arma_esc, int(ef_h["especializacao_arma_dano"])))

    # Aplica bônus completos em todas as armas naturais
    for n in novos:
        # Ataque: Luta + Foco em Arma + Armas da Ambição
        atq_val = luta_val
        atq_fontes = [x for x in (n.cd_fontes or [f"Luta: {luta_str}"]) if not x.startswith("Total:")]
        ba_nat = sum(int(v) for k, v in ba_mapa.items() if _casa_arma_escolha(n.nome, k))
        if ba_nat:
            atq_val += ba_nat
            atq_fontes.append(f"Bônus na arma: {ba_nat:+d}")
        if tem_armas_ambicao and v_atq_amb:
            atq_val += v_atq_amb
            atq_fontes.append(f"Poder (Armas da Ambição): {v_atq_amb:+d}")
        n.bonus_ataque = f"+{atq_val}" if atq_val >= 0 else str(atq_val)
        atq_fontes.append(f"Total: {n.bonus_ataque}")
        n.cd_fontes = atq_fontes

        # Crítico: Presas Afiadas (+2 margem) + Armas da Ambição (+1 margem)
        margem_nat = margem_presas_afiadas + (v_mrg_amb if tem_armas_ambicao else 0)
        if margem_nat and n.critico and n.critico != "-":
            n.critico = _ajustar_critico(n.critico, margem_nat, 0)
            fontes_c = [x for x in (n.critico_fontes or [f"Base ({n.nome}): x2"]) if not x.startswith("Total:")]
            if margem_presas_afiadas:
                fontes_c.append(f"Poder (Presas Afiadas): +{margem_presas_afiadas} margem")
            if tem_armas_ambicao and v_mrg_amb:
                fontes_c.append(f"Poder (Armas da Ambição): +{v_mrg_amb} margem")
            fontes_c.append(f"Total: {n.critico}")
            n.critico_fontes = fontes_c

        # Dano: passos (Campeão + Mestre em Arma) + FOR + bônus armas naturais + Especialização em Arma
        if n.dano and n.dano not in ("-", "—"):
            dado_base_nat = n.dano
            fontes_prev = [x for x in (n.dano_fontes or []) if not x.startswith("Total:")]
            fontes_nat = [f"Base ({n.nome}): {dado_base_nat}"] + fontes_prev
            passo_ma_nat = sum(p for a_esc, p in mestres_armas if _casa_arma_escolha(n.nome, a_esc))
            if passo_global_nat:
                dado_up = _subir_passo_dano(dado_base_nat, passo_global_nat)
                if dado_up != dado_base_nat:
                    dado_base_nat = dado_up
                    n.dano = dado_base_nat
                    fontes_nat.append(f"Poder (Campeão): +{passo_global_nat} passo")
            if passo_ma_nat:
                dado_up = _subir_passo_dano(dado_base_nat, passo_ma_nat)
                if dado_up != dado_base_nat:
                    dado_base_nat = dado_up
                    n.dano = dado_base_nat
                    fontes_nat.append(f"Poder (Mestre em Arma): +{passo_ma_nat} passo")
                esp_partes = [s for s in (n.especial or "").split("; ") if s]
                esp_partes.append(f"Mestre em Arma (+{passo_ma_nat} passo de dano; 2 PM: rerrolar ataque)")
                n.especial = "; ".join(esp_partes)
            bd_nat = sum(int(v) for k, v in bd_mapa.items() if _casa_arma_escolha(n.nome, k))
            bd_esp_nat = sum(v for a_esc, v in esp_armas if _casa_arma_escolha(n.nome, a_esc))
            total_bonus_nat = for_mod_nat + bonus_nat_dano + bd_nat + bd_esp_nat
            if for_mod_nat != 0:
                fontes_nat.append(f"Atributo (FOR): {for_mod_nat:+d}")
            if bonus_nat_dano > 0:
                fontes_nat.append(f"Bônus armas naturais: +{bonus_nat_dano}")
            if bd_nat > 0:
                fontes_nat.append(f"Bônus na arma: +{bd_nat}")
            if bd_esp_nat > 0:
                fontes_nat.append(f"Especialização em Arma: +{bd_esp_nat}")
            if total_bonus_nat != 0:
                n.dano = f"{dado_base_nat}{total_bonus_nat:+d}"
            if passo_global_nat or passo_ma_nat or for_mod_nat != 0 or bonus_nat_dano > 0 or bd_nat > 0 or bd_esp_nat > 0 or fontes_prev:
                fontes_nat.append(f"Total: {n.dano}")
                n.dano_fontes = fontes_nat
        ficha.combate.ataques.append(n)

    # Ataque Desarmado sob demanda (quando o personagem possui poder/habilidade desarmada)
    _NOMES_DESARMADO = {
        "Briga", "Estilo Desarmado", "Dono da Rua", "Trincado",
        "Corpo Aberrante", "Punhos de Adamante",
    }
    _CHAVES_DESARMADO = (
        "dano_desarmado", "dano_desarmado_base", "dano_desarmado_override",
        "corpo_aberrante_passos", "desarmado_soma_con_dano", "desarmado_ignora_rd",
        "desarmado_margem_ameaca", "desarmado_multiplicador_critico",
    )
    tem_poder_desarmado = any(
        (h.nome or "") in _NOMES_DESARMADO
        or any((h.efeitos or {}).get(ck) for ck in _CHAVES_DESARMADO)
        for h in ficha.habilidades
    )
    if tem_poder_desarmado:
        tem_briga = any((h.nome or "") == "Briga" or (h.efeitos or {}).get("dano_desarmado_base") for h in ficha.habilidades)
        tem_dono_rua = any((h.nome or "") == "Dono da Rua" or (h.efeitos or {}).get("dono_da_rua") for h in ficha.habilidades)
        tem_estilo_des = any((h.nome or "") == "Estilo Desarmado" or (h.efeitos or {}).get("dano_desarmado") for h in ficha.habilidades)
        tem_corpo_aber = any((h.nome or "") == "Corpo Aberrante" or (h.efeitos or {}).get("corpo_aberrante_passos") for h in ficha.habilidades)
        tem_trincado = any((h.nome or "") == "Trincado" or (h.efeitos or {}).get("desarmado_soma_con_dano") for h in ficha.habilidades)
        tem_acuidade = any((h.nome or "") == "Acuidade com Arma" for h in ficha.habilidades)
        ignora_rd_des = max(
            [int((h.efeitos or {}).get("desarmado_ignora_rd") or 0) for h in ficha.habilidades] or [0]
        )
        margem_des_pod = sum(int((h.efeitos or {}).get("desarmado_margem_ameaca") or 0) for h in ficha.habilidades)
        mult_des_pod = sum(int((h.efeitos or {}).get("desarmado_multiplicador_critico") or 0) for h in ficha.habilidades)

        if tem_dono_rua:
            dado_des_orig = "2d10"
            origem_dado_des = "Dono da Rua"
        elif tem_briga:
            nivel_lut = next((int(c.nivel or 1) for c in (ficha.classes or []) if (c.nome or "") == "Lutador"), 1)
            prog_briga = ["1d6", "1d8", "1d10", "2d6", "2d8"]
            dado_des_orig = prog_briga[min(len(prog_briga) - 1, max(0, (nivel_lut - 1) // 4))]
            origem_dado_des = f"Briga (Lutador nv.{nivel_lut})"
        elif tem_estilo_des:
            dado_des_orig = "1d6"
            origem_dado_des = "Estilo Desarmado"
        else:
            dado_des_orig = "1d3"
            origem_dado_des = "Base desarmado"

        dado_des_atual = dado_des_orig
        fontes_dano_des = [f"Dado base ({origem_dado_des}): {dado_des_orig}"]
        esp_des: list[str] = []

        if delta_tam != 0:
            novo_d = _subir_passo_dano(dado_des_atual, delta_tam)
            if novo_d != dado_des_atual:
                dado_des_atual = novo_d
                fontes_dano_des.append(f"Tamanho ({tamanho_char}, {delta_tam:+d} passo)")

        if tem_corpo_aber:
            qtd_torm = sum(1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)
            passos_ca = 1 + max(0, qtd_torm - 1) // 4
            novo_d = _subir_passo_dano(dado_des_atual, passos_ca)
            if novo_d != dado_des_atual:
                dado_des_atual = novo_d
                fontes_dano_des.append(f"Poder (Corpo Aberrante): +{passos_ca} passo")

        if passo_global_nat:
            novo_d = _subir_passo_dano(dado_des_atual, passo_global_nat)
            if novo_d != dado_des_atual:
                dado_des_atual = novo_d
                fontes_dano_des.append(f"Poder (Campeão): +{passo_global_nat} passo")

        passo_ma_des = sum(p for a_esc, p in mestres_armas if _casa_arma_escolha("Ataque Desarmado", a_esc))
        if passo_ma_des:
            novo_d = _subir_passo_dano(dado_des_atual, passo_ma_des)
            if novo_d != dado_des_atual:
                dado_des_atual = novo_d
                fontes_dano_des.append(f"Poder (Mestre em Arma): +{passo_ma_des} passo")
            esp_des.append(f"Mestre em Arma (+{passo_ma_des} passo de dano; 2 PM: rerrolar ataque)")

        usa_des_acuidade = tem_acuidade and des_mod_nat > for_mod_nat
        atq_des = luta_val + ((des_mod_nat - for_mod_nat) if usa_des_acuidade else 0)
        atq_des_fontes = [f"Luta{' (DES — Acuidade)' if usa_des_acuidade else ''}: {atq_des:+d}"]
        ba_des = sum(int(v) for k, v in ba_mapa.items() if _casa_arma_escolha("Ataque Desarmado", k))
        if ba_des:
            atq_des += ba_des
            atq_des_fontes.append(f"Bônus na arma: {ba_des:+d}")
        if tem_armas_ambicao and v_atq_amb:
            atq_des += v_atq_amb
            atq_des_fontes.append(f"Poder (Armas da Ambição): {v_atq_amb:+d}")
        atq_des_str = f"+{atq_des}" if atq_des >= 0 else str(atq_des)
        atq_des_fontes.append(f"Total: {atq_des_str}")

        attr_dano_des = des_mod_nat if usa_des_acuidade else for_mod_nat
        rotulo_attr_des = "Atributo (DES — Acuidade com Arma)" if usa_des_acuidade else "Atributo (FOR)"
        bd_des_fixo = attr_dano_des
        if attr_dano_des != 0:
            fontes_dano_des.append(f"{rotulo_attr_des}: {attr_dano_des:+d}")
        if tem_trincado and con_mod_nat > 0:
            bd_des_fixo += con_mod_nat
            fontes_dano_des.append(f"Poder (Trincado — CON): +{con_mod_nat}")
        if bonus_cac_geral:
            bd_des_fixo += bonus_cac_geral
            fontes_dano_des.append(f"Bônus corpo a corpo: {bonus_cac_geral:+d}")
        bd_des_arma = sum(int(v) for k, v in bd_mapa.items() if _casa_arma_escolha("Ataque Desarmado", k))
        bd_des_esp = sum(v for a_esc, v in esp_armas if _casa_arma_escolha("Ataque Desarmado", a_esc))
        if bd_des_arma:
            bd_des_fixo += bd_des_arma
            fontes_dano_des.append(f"Bônus na arma: {bd_des_arma:+d}")
        if bd_des_esp:
            bd_des_fixo += bd_des_esp
            fontes_dano_des.append(f"Especialização em Arma: +{bd_des_esp}")

        dano_des_final = f"{dado_des_atual}{bd_des_fixo:+d}" if bd_des_fixo != 0 else dado_des_atual
        fontes_dano_des.append(f"Total: {dano_des_final}")

        margem_des_total = margem_des_pod + (v_mrg_amb if tem_armas_ambicao else 0)
        crit_des = _ajustar_critico("x2", margem_des_total, mult_des_pod) if (margem_des_total or mult_des_pod) else "x2"
        crit_des_fontes = ["Base (Ataque Desarmado): x2"]
        if margem_des_pod:
            crit_des_fontes.append(f"Poderes de Lutador: +{margem_des_pod} margem")
        if mult_des_pod:
            crit_des_fontes.append(f"Poderes de Lutador: +{mult_des_pod} multiplicador")
        if tem_armas_ambicao and v_mrg_amb:
            crit_des_fontes.append(f"Poder (Armas da Ambição): +{v_mrg_amb} margem")
        if margem_des_total or mult_des_pod:
            crit_des_fontes.append(f"Total: {crit_des}")

        if tem_briga or tem_estilo_des:
            esp_des.append("Letal ou não letal sem penalidade")
        else:
            esp_des.append("Dano não letal (–5 ataque para letal)")
        if ignora_rd_des > 0:
            esp_des.append(f"Ignora {ignora_rd_des} de RD (Punhos de Adamante)")
        if tem_dono_rua:
            esp_des.append("2 ataques na ação agredir (Dono da Rua)")

        ficha.combate.ataques.append(Ataque(
            nome="Ataque Desarmado",
            bonus_ataque=atq_des_str,
            teste="Luta",
            dano=dano_des_final,
            critico=crit_des,
            tipo="Impacto",
            alcance="Curto",
            fonte="Poder",
            especial="; ".join(esp_des),
            cd_fontes=atq_des_fontes,
            dano_fontes=fontes_dano_des,
            critico_fontes=crit_des_fontes,
        ))


def _sincronizar_bonus_armas(ficha: Personagem):
    """Lote R3: agrega bônus raciais e de poderes de arma específicos (Anão, Sereia, Hynne, Foco em Arma)."""
    ba: Dict[str, int] = {}
    bd: Dict[str, int] = {}
    passo = 0
    for hab in ficha.habilidades:
        efeitos = {**(hab.efeitos or {}), **(hab.escolhas_aplicadas or {})}
        for k, v in (efeitos.get("bonus_ataque_arma") or {}).items():
            kl = str(k).strip().lower()
            ba[kl] = ba.get(kl, 0) + int(v)
        for k, v in (efeitos.get("bonus_dano_arma") or {}).items():
            kl = str(k).strip().lower()
            bd[kl] = bd.get(kl, 0) + int(v)
        arma_esc = efeitos.get("arma") or efeitos.get("arma_escolhida") or efeitos.get("arma_foco")
        if arma_esc:
            kl = str(arma_esc).strip().lower()
            if efeitos.get("arma_escolha_bonus_ataque"):
                ba[kl] = ba.get(kl, 0) + int(efeitos["arma_escolha_bonus_ataque"])
            if efeitos.get("arma_escolha_bonus_dano"):
                bd[kl] = bd.get(kl, 0) + int(efeitos["arma_escolha_bonus_dano"])
        if efeitos.get("dano_arma_base"):
            passo += int((efeitos.get("dano_arma_base") or {}).get("passos", 1))
    ficha.combate.bonus_ataque_arma = ba
    ficha.combate.bonus_dano_arma = bd
    ficha.combate.passo_dano_arremesso = passo
