import logging
from typing import Optional, Dict, List, Any
from ..models import Personagem, Habilidade
from ..dados_racas import DADOS_RACAS
from ..dados_habilidades_classe import DADOS_HABILIDADES_CLASSE
from ..dados_habilidades import HABILIDADES_GERAIS
from ..dados_habilidades_raciais import DADOS_HABILIDADES_RACIAIS
from ..dados_poderes_tormenta import DADOS_PODERES_TORMENTA
from ..dados_pericias import DADOS_PERICIAS
from ..dados_magias import DADOS_MAGIAS

logger = logging.getLogger("RegrasT20")

def _sanitizar_escolhas_aplicadas(efeitos: Dict[str, Any], escolhas: Dict[str, Any]) -> Dict[str, Any]:
    """Remove gatilhos vazados de efeitos dentro de escolhas_aplicadas.

    Exemplo inválido:
      efeitos = {"pericia_escolha": 1}
      escolhas_aplicadas = {"pericia_escolha": 1}

    Exemplo válido:
      escolhas_aplicadas = {"pericia_escolha": "Diplomacia"}
    """
    limpas: Dict[str, Any] = {}
    for k, v in (escolhas or {}).items():
        # Remove valor idêntico ao gatilho do efeito.
        if k in efeitos and v == efeitos.get(k):
            continue

        # *_escolha só é escolha real se for string não vazia ou lista de strings não vazias.
        if k.endswith("_escolha"):
            if isinstance(v, str) and v.strip():
                limpas[k] = v
            elif isinstance(v, list):
                itens_validos = [x for x in v if isinstance(x, str) and x.strip()]
                if itens_validos:
                    limpas[k] = itens_validos
            continue

        # Preserva escolhas reais auxiliares: pericia_bonus_0, poder_ambicao_0 etc.
        if v is not None and v != "":
            limpas[k] = v

    return limpas


# Lista de IDs ou partes de nomes que identificam sub-habilidades do Duende/Sátiro
PALAVRAS_CHAVE_SUB_RACIAIS = [
    "Natureza", "Tamanho", "Afinidade", "Encantar", "Enfeitiçar",
    "Invisibilidade", "Língua", "Maldição", "Mais Lá", "Metamorfose",
    "Sonhos", "Velocidade", "Visão", "Voo", "Tabu", "Chifres", "Marrada"
]


def limpar_habilidades_fixas(ficha: Personagem) -> Dict[str, Dict]:
    """
    Remove habilidades derivadas para recalcular.
    Retorna um dicionário com as 'escolhas internas' preservadas.
    """
    habilidades_mantidas = []
    memoria_escolhas = {}

    # Classes atualmente ativas na ficha (incluindo classe base de variantes, ex.: Atleta -> Lutador)
    from ..dados_classes import DADOS_CLASSES
    from ..dados_variantes_herois import MAPA_VARIANTE_PARA_BASE
    classes_ativas = set()
    for c in (ficha.classes or []):
        cn = (c.nome or "").strip()
        if cn:
            classes_ativas.add(cn)
            if cn in MAPA_VARIANTE_PARA_BASE:
                classes_ativas.add(MAPA_VARIANTE_PARA_BASE[cn])

    # Índice reverso nome_poder -> conjunto de classes que o oferecem (para detectar poderes exclusivos)
    poderes_por_nome: Dict[str, set] = {}
    for _d_hc in DADOS_HABILIDADES_CLASSE.values():
        if isinstance(_d_hc, dict) and _d_hc.get("classe") and "Poder de" in (_d_hc.get("tipo") or ""):
            poderes_por_nome.setdefault(_d_hc["nome"], set()).add(_d_hc["classe"])

    for hab in ficha.habilidades:
        deletar = False

        # 1. Identifica se é sub-habilidade racial
        is_sub_racial = False
        if "_" in hab.nome or any(k in hab.nome for k in PALAVRAS_CHAVE_SUB_RACIAIS):
            for id_db, dados_db in DADOS_HABILIDADES_RACIAIS.items():
                if hab.nome == dados_db["nome"] or hab.nome == id_db:
                    is_sub_racial = True
                    break

        # 2. Critérios de Remoção
        if hab.tipo in ["Racial", "Classe", "Origem", "Raça", "Poder Racial", "Complicação", "Papel no Grupo", "Idade Variada"]:
            deletar = True
        elif is_sub_racial:
            deletar = True
        elif hab.fonte and ("Habilidade:" in hab.fonte or hab.fonte.startswith("Complicação:") or hab.fonte.startswith("Regra Opcional:")):
            deletar = True
        elif classes_ativas and not (hab.fonte or "").startswith(("Escolha:", "Origem")):
            # Poder exclusivo de uma classe que o personagem não possui mais
            tipo_hab = (hab.tipo or "").strip()
            if tipo_hab.startswith("Poder de "):
                classe_poder = tipo_hab[len("Poder de "):].strip()
                if classe_poder in DADOS_CLASSES and classe_poder not in classes_ativas:
                    deletar = True
            if (
                not deletar
                and hab.nome in poderes_por_nome
                and hab.nome != "Aumento de Atributo"
                and not (hab.efeitos or {}).get("concede_presenca_aristocratica")
            ):
                classes_do_poder = poderes_por_nome[hab.nome]
                if classes_do_poder and not (classes_do_poder & classes_ativas):
                    deletar = True

        if deletar:
            if hab.escolhas_aplicadas:
                memoria_escolhas[hab.nome] = hab.escolhas_aplicadas
                for k, v in DADOS_HABILIDADES_RACIAIS.items():
                    if v["nome"] == hab.nome:
                        memoria_escolhas[k] = hab.escolhas_aplicadas
        else:
            habilidades_mantidas.append(hab)

    ficha.habilidades = habilidades_mantidas
    ficha.proficiencias = []
    ficha.status.rd = []
    # Reset tambem das listas derivadas para evitar duplicacao em reprocessamentos
    ficha.status.imunidades = []
    ficha.status.sentidos = []

    return memoria_escolhas


def garantir_habilidades_iniciais(ficha: Personagem, memoria_global: Optional[Dict] = None):
    logger.info("--- [2] Garantindo Habilidades Iniciais ---")
    if memoria_global is None:
        memoria_global = {}

    nomes_existentes = {h.nome for h in ficha.habilidades}
    novas_habs = []

    # A. RACIAIS
    raca_nome = ficha.cabecalho.raca
    dados_raca = DADOS_RACAS.get(raca_nome)
    bloquear_origem = False

    if dados_raca and "habilidades" in dados_raca:
        lista_chaves_raciais = list(dados_raca["habilidades"])
        heranca_suraggel_ativa = None
        cfg_suraggel_norm = None
        if raca_nome in ("Suraggel (Aggelus)", "Suraggel (Sulfure)"):
            from ..dados_suraggel_variantes import (
                normalizar_suraggel_config,
                obter_heranca_suraggel_ativa,
            )
            cfg_suraggel_norm = normalizar_suraggel_config(getattr(ficha, "suraggel_config", None))
            heranca_suraggel_ativa = obter_heranca_suraggel_ativa(ficha)
            if heranca_suraggel_ativa:
                ficha.suraggel_config = cfg_suraggel_norm
                lista_chaves_raciais = [
                    heranca_suraggel_ativa["chave_hab"]
                    if k in ("Luz_Sagrada_Aggelus", "Sombras_Prof_Sulfure")
                    else k
                    for k in lista_chaves_raciais
                ]
        for chave_hab in lista_chaves_raciais:
            dados_hab = DADOS_HABILIDADES_RACIAIS.get(
                chave_hab) or HABILIDADES_GERAIS.get(chave_hab)
            if dados_hab:
                if dados_hab.get("efeitos", {}).get("sem_origem"):
                    bloquear_origem = True

                nome_real = dados_hab["nome"]
                if nome_real not in nomes_existentes:
                    # CORREÇÃO PYLANCE: Garante que é dict com "or {}"
                    escolhas_anteriores = memoria_global.get(
                        nome_real, memoria_global.get(chave_hab, {})) or {}

                    escolhas_finais = {
                        **dados_hab.get("efeitos", {}), **escolhas_anteriores}

                    # REGRA T20 (Versatil, p.19): no maximo 2 beneficios.
                    # Habilidades com 'pericia_ou_poder_escolha' permitem trocar
                    # 1 pericia por 1 poder geral. Quando o poder e escolhido,
                    # o slot de pericia flexivel (pericia_2) precisa ser descartado
                    # para nao somar 3 beneficios ao personagem.
                    if dados_hab.get("efeitos", {}).get("pericia_ou_poder_escolha"):
                        if escolhas_finais.get("poder_geral"):
                            escolhas_finais.pop("pericia_2", None)
                    # Resumo das escolhas aparece no card da habilidade
                    rotulos = {
                        "resistencia_rd_escolha": "Ascendência",
                        "imunidade_dano_escolha": "Espírito",
                        "pericia_escolha": "Perícia",
                        "pericia_bonus_0": "Bônus de perícia",
                        "memoria_postuma": "Memória",
                    }
                    partes = [f"{rot}: {escolhas_finais[k]}" for k, rot in rotulos.items()
                              if isinstance(escolhas_finais.get(k), str) and escolhas_finais[k]]
                    descricao_final = dados_hab.get("descricao", "")
                    if partes:
                        descricao_final += " ⭢ " + " • ".join(partes)

                    # Chave-espelho de EXIBIÇÃO: escolhas salvas na mesma chave
                    # do gatilho ficariam ocultas no chip do card (mecânica do
                    # card só mostra chaves que não existem em efeitos).
                    display_keys = {
                        "resistencia_rd_escolha": "ascendencia_elemental",
                        "imunidade_dano_escolha": "espirito_elemental",
                        "pericia_escolha": "pericia_treinada",
                    }
                    for src, dst in display_keys.items():
                        v = escolhas_finais.get(src)
                        if isinstance(v, str) and v:
                            escolhas_finais[dst] = v
                        else:
                            escolhas_finais.pop(dst, None)
                    efeitos_hab = dict(dados_hab.get("efeitos", {}))
                    if raca_nome == "Golem Desperto":
                        from ..dados_golem_desperto import (
                            CHASSIS_GOLEM_DESPERTO,
                            ELEMENTOS_GOLEM,
                            FONTES_ENERGIA_GOLEM,
                            TAMANHOS_GOLEM_DESPERTO,
                            normalizar_golem_config,
                        )
                        cfg_gd = normalizar_golem_config(ficha.golem_config)
                        ficha.golem_config = cfg_gd
                        ch_info = CHASSIS_GOLEM_DESPERTO[cfg_gd["chassi"]]
                        ft_info = FONTES_ENERGIA_GOLEM[cfg_gd["fonte_energia"]]
                        tm_info = TAMANHOS_GOLEM_DESPERTO[cfg_gd["tamanho"]]

                        if chave_hab == "Chassi_Golem_Desperto":
                            nome_real = f"Chassi: {ch_info['nome']}"
                            descricao_final = ch_info["descricao"]
                            efeitos_hab = {
                                "deslocamento": ch_info.get("deslocamento", 9),
                            }
                            if ch_info.get("imunidade_penalidade_mov"):
                                efeitos_hab["imunidade_penalidade_mov"] = list(ch_info["imunidade_penalidade_mov"])
                            if ch_info.get("defesa_bonus"):
                                efeitos_hab["defesa_bonus"] = int(ch_info["defesa_bonus"])
                            if ch_info.get("penalidade_armadura"):
                                efeitos_hab["penalidade_armadura"] = int(ch_info["penalidade_armadura"])
                            if ch_info.get("imunidades"):
                                efeitos_hab["imunidade"] = list(ch_info["imunidades"])
                            if ch_info.get("rd"):
                                rd_dict = {}
                                for item_rd in ch_info["rd"]:
                                    partes_rd = str(item_rd).rsplit(" ", 1)
                                    if len(partes_rd) == 2 and partes_rd[1].isdigit():
                                        rd_dict[partes_rd[0]] = int(partes_rd[1])
                                if rd_dict:
                                    efeitos_hab["resistencia_rd"] = rd_dict
                            if ch_info.get("pericias_escolha"):
                                marav_esc = (memoria_global.get("Maravilha Mecânica") or {}).get("maravilha_1")
                                if marav_esc:
                                    efeitos_hab["pericia_escolha"] = 1
                                    escolhas_finais.pop("pericia_2", None)
                                else:
                                    efeitos_hab["pericia_escolha"] = int(ch_info["pericias_escolha"])
                        elif chave_hab == "Fonte_Energia_Golem_Desperto":
                            nome_real = f"Fonte de Energia: {ft_info['nome']}"
                            descricao_final = ft_info["descricao"]
                            efeitos_hab = {}
                            if cfg_gd["fonte_energia"] == "elemental" and cfg_gd.get("elemento"):
                                elem_info = ELEMENTOS_GOLEM.get(cfg_gd["elemento"], ELEMENTOS_GOLEM["fogo"])
                                dano_elem = elem_info["dano"]
                                descricao_final = f"{ft_info['descricao']} ⭢ Espírito: {elem_info['nome']} ({dano_elem})"
                                efeitos_hab["imunidade"] = [f"Imune a {dano_elem}"]
                                escolhas_finais["elemento_escolha"] = dano_elem
                                escolhas_finais["espirito_elemental"] = f"{elem_info['nome']} ({dano_elem})"
                            elif cfg_gd["fonte_energia"] == "sagrada":
                                efeitos_hab["magia_adicional_escolha"] = {
                                    "circulo": 1,
                                    "tipo": "Divina",
                                    "atributo": "Sab",
                                }
                            elif cfg_gd["fonte_energia"] == "vapor":
                                efeitos_hab["imunidade"] = ["fogo"]
                        elif chave_hab == "Tamanho_Golem_Desperto":
                            nome_real = f"Tamanho: {tm_info['nome']}"
                            descricao_final = tm_info["descricao"]
                            efeitos_hab = {"tamanho": tm_info["tamanho_enum"]}
                            escolhas_finais["tamanho"] = tm_info["tamanho_enum"]

                    # Regra oficial Mashin (p. 159): 2 perícias OU 1 perícia + 1 Maravilha Mecânica
                    if chave_hab == "Chassi_Mashin":
                        marav_esc = (memoria_global.get("Maravilha Mecânica") or {}).get("maravilha_1")
                        if marav_esc:
                            efeitos_hab["pericia_escolha"] = 1
                            escolhas_finais.pop("pericia_2", None)

                    # Suraggel Variantes — 22 Heranças Planares (Deuses de Arton, pp. 36–37)
                    if heranca_suraggel_ativa and chave_hab == heranca_suraggel_ativa["chave_hab"]:
                        hid = heranca_suraggel_ativa["id"]
                        esc_sg = (cfg_suraggel_norm or {}).get("escolhas") or {}
                        if hid == "al_gazara" and esc_sg.get("atributo"):
                            _rot_attr = {
                                "forca": "Força", "destreza": "Destreza", "constituicao": "Constituição",
                                "inteligencia": "Inteligência", "sabedoria": "Sabedoria", "carisma": "Carisma",
                            }.get(esc_sg["atributo"], esc_sg["atributo"])
                            descricao_final += f" ⭢ +1 em {_rot_attr}"
                            escolhas_finais["atributo_sorteado"] = _rot_attr
                        elif hid in ("arboria", "chacina") and esc_sg.get("forma_selvagem"):
                            forma = esc_sg["forma_selvagem"]
                            efeitos_hab["forma_selvagem_heranca"] = forma
                            escolhas_finais["forma_selvagem"] = forma
                            descricao_final += f" ⭢ Forma: {forma}"
                            if any((h.nome or "") == "Forma Selvagem" for h in ficha.habilidades):
                                efeitos_hab["forma_selvagem_reducao_pm"] = 1
                                descricao_final += " (–1 PM por já possuir Forma Selvagem)"
                        elif hid == "deathok":
                            per_esc = list(esc_sg.get("pericias") or [])
                            if per_esc:
                                efeitos_hab["bonus_pericia"] = {p: 2 for p in per_esc}
                                escolhas_finais["pericias_deathok"] = per_esc
                                descricao_final += f" ⭢ +2 em: {', '.join(per_esc)}"
                        elif hid == "magika" and esc_sg.get("magia"):
                            mag = esc_sg["magia"]
                            attr_m = esc_sg.get("atributo_chave") or "Int"
                            efeitos_hab["magia_adicional"] = {"nome": mag, "atributo": attr_m}
                            efeitos_hab["reducao_custo_magia"] = {"nomes": [mag], "valor": 1}
                            escolhas_finais["magia_escolhida"] = mag
                            escolhas_finais["atributo_chave"] = attr_m
                            descricao_final += f" ⭢ Magia: {mag} ({attr_m.upper()})"
                        elif hid == "nivenciuen":
                            hab_elf = esc_sg.get("habilidade_elfica") or "Graça de Glórienn"
                            escolhas_finais["habilidade_elfica"] = hab_elf
                            if hab_elf == "Sangue Mágico":
                                descricao_final += " ⭢ Sangue Mágico (+1 PM/nível)"
                            else:
                                descricao_final += " ⭢ Graça de Glórienn (deslocamento 12m)"
                        elif hid in ("pelagia", "ramknal"):
                            per_esc = list(esc_sg.get("pericias") or [])
                            if per_esc:
                                escolhas_finais["pericias_escolhidas"] = per_esc
                                descricao_final += f" ⭢ Perícias: {', '.join(per_esc)}"
                        elif hid == "werra":
                            tipo_w = esc_sg.get("proficiencia_tipo") or "marciais"
                            if tipo_w == "exoticas":
                                armas_ex = list(esc_sg.get("armas_exoticas") or [])
                                if armas_ex:
                                    efeitos_hab["proficiencia_add"] = armas_ex
                                    escolhas_finais["armas_exoticas"] = armas_ex
                                    descricao_final += f" ⭢ Proficiência: {', '.join(armas_ex)}"
                            else:
                                efeitos_hab["proficiencia_marciais"] = True
                                escolhas_finais["proficiencia_escolhida"] = "Armas Marciais"
                                descricao_final += " ⭢ Proficiência: Armas Marciais"

                    novas_habs.append(Habilidade(
                        nome=nome_real,
                        tipo="Racial",
                        descricao=descricao_final,
                        fonte=raca_nome,
                        escolhas_aplicadas=_sanitizar_escolhas_aplicadas(efeitos_hab, escolhas_finais),
                        efeitos=efeitos_hab
                    ))
                    nomes_existentes.add(nome_real)

                    # Se Golem Desperto usa chassi Mashin, injeta também Maravilha Mecânica
                    if raca_nome == "Golem Desperto" and chave_hab == "Chassi_Golem_Desperto":
                        from ..dados_golem_desperto import normalizar_golem_config as _norm_gd_m
                        if _norm_gd_m(ficha.golem_config)["chassi"] == "mashin":
                            d_mm = DADOS_HABILIDADES_RACIAIS.get("Maravilha_Mecanica_Mashin")
                            if d_mm and d_mm["nome"] not in nomes_existentes:
                                esc_mm = memoria_global.get(d_mm["nome"], memoria_global.get("Maravilha_Mecanica_Mashin", {})) or {}
                                novas_habs.append(Habilidade(
                                    nome=d_mm["nome"],
                                    tipo="Racial",
                                    descricao=d_mm.get("descricao", ""),
                                    fonte=raca_nome,
                                    escolhas_aplicadas=dict(esc_mm),
                                    efeitos=dict(d_mm.get("efeitos", {})),
                                ))
                                nomes_existentes.add(d_mm["nome"])

    if bloquear_origem:
        if ficha.escolhas_origem:
            for escolha_antiga in ficha.escolhas_origem:
                if escolha_antiga in ficha.pericias:
                    ficha.pericias[escolha_antiga].treino = 0
        ficha.cabecalho.origem = ""
        ficha.escolhas_origem = []

    # B. CLASSE
    for classe in ficha.classes:
        for key_hab, dados_hab in DADOS_HABILIDADES_CLASSE.items():
            if dados_hab.get("classe") == classe.nome:
                nivel_req = dados_hab.get("nivel", 1)
                if nivel_req > 0 and nivel_req <= classe.nivel and "Poder de" not in dados_hab.get("tipo", ""):
                    nome_hab = dados_hab["nome"]
                    fonte_classe = f"{classe.nome} ({nivel_req})"
                    if nome_hab not in nomes_existentes:
                        esc_classe = dict(memoria_global.get(nome_hab) or {})
                        novas_habs.append(Habilidade(
                            nome=nome_hab, tipo="Classe", descricao=dados_hab.get("descricao", ""),
                            fonte=fonte_classe, escolhas_aplicadas=esc_classe,
                            efeitos=dict(dados_hab.get("efeitos", {}))
                        ))
                        nomes_existentes.add(nome_hab)
                    else:
                        existente = next(
                            (h for h in (*novas_habs, *ficha.habilidades) if h.nome == nome_hab),
                            None,
                        )
                        if existente and (existente.fonte or "") != fonte_classe:
                            efeitos_atual = dict(existente.efeitos or {})
                            efeitos_atual["_reaprendida"] = True
                            # Preserva bonus_pericia_se_duplicada caso só esteja na habilidade de classe
                            if "bonus_pericia_se_duplicada" in (dados_hab.get("efeitos") or {}):
                                efeitos_atual.setdefault(
                                    "bonus_pericia_se_duplicada",
                                    dict(dados_hab["efeitos"]["bonus_pericia_se_duplicada"]),
                                )
                            existente.efeitos = efeitos_atual
                            if fonte_classe not in (existente.fonte or ""):
                                existente.fonte = f"{existente.fonte} + {fonte_classe}" if existente.fonte else fonte_classe

    # C. ORIGEM (inclui poder_fixo de Amnésico e todas as Origens Regionais do Atlas de Arton)
    from ..dados_origens import DADOS_ORIGENS

    origem_nome = (ficha.cabecalho.origem or "").strip()
    dados_orig = DADOS_ORIGENS.get(origem_nome) or {}
    poder_fixo_origem = dados_orig.get("poder_fixo")

    # Remove poderes fixos de origens antigas caso o jogador tenha trocado de origem
    if ficha.habilidades:
        ficha.habilidades = [
            h for h in ficha.habilidades
            if not (
                (h.fonte or "").startswith("Origem: ")
                and (h.fonte or "") != f"Origem: {origem_nome}"
            )
        ]
        nomes_existentes = {h.nome for h in ficha.habilidades}

    if poder_fixo_origem and poder_fixo_origem not in nomes_existentes:
        dados_pf = next(
            (v for _, v in HABILIDADES_GERAIS.items() if v.get("nome") == poder_fixo_origem),
            None,
        )
        efeitos_pf = dict(dados_pf.get("efeitos", {})) if dados_pf else {}
        escolhas_pf = dict(efeitos_pf)
        if memoria_global and poder_fixo_origem in memoria_global:
            escolhas_pf.update(memoria_global[poder_fixo_origem])
        novas_habs.append(Habilidade(
            nome=poder_fixo_origem,
            tipo="Origem",
            descricao=dados_pf.get("descricao", "Benefício de Origem") if dados_pf else "Benefício único.",
            fonte=f"Origem: {origem_nome}",
            escolhas_aplicadas=escolhas_pf,
            efeitos=efeitos_pf,
        ))
        nomes_existentes.add(poder_fixo_origem)

    # Origens Regionais (Atlas/Heróis) concedem benefício único automático (qtd_escolhas = 0)
    if dados_orig.get("regional"):
        ficha.escolhas_origem = []

    if ficha.escolhas_origem:
        for escolha in ficha.escolhas_origem:
            if escolha in DADOS_PERICIAS or escolha.startswith("Ofício"):
                continue
            if escolha not in nomes_existentes:
                dados_poder = next(
                    (v for k, v in HABILIDADES_GERAIS.items() if v["nome"] == escolha), None)
                efeitos_origem = dict(dados_poder.get(
                    "efeitos", {})) if dados_poder else {}
                escolhas_salvas = dict(efeitos_origem)
                if memoria_global and escolha in memoria_global:
                    escolhas_salvas.update(memoria_global[escolha])
                novas_habs.append(Habilidade(
                    nome=escolha, tipo="Origem",
                    descricao=dados_poder.get(
                        "descricao", "Benefício de Origem") if dados_poder else "Benefício único.",
                    fonte=f"Origem: {origem_nome}",
                    escolhas_aplicadas=escolhas_salvas,
                    efeitos=efeitos_origem
                ))
                nomes_existentes.add(escolha)

    if novas_habs:
        ficha.habilidades.extend(novas_habs)


def _processar_escolhas_bestiario(ficha: Personagem) -> None:
    """Resolve escolhas interativas específicas do Bestiário de Arton (ex.: Bênçãos Vampíricas)."""
    if not ficha.habilidades:
        return
    nomes_existentes = {h.nome for h in ficha.habilidades}
    extras: list[Habilidade] = []

    for hab in list(ficha.habilidades):
        esc = hab.escolhas_aplicadas or {}
        if not esc:
            continue
        if hab.nome == "Bênçãos Vampíricas":
            escolhas_bencao = []
            for chave in ("bencao_vampirica", "bencao", "bencao_1", "bencoes", "habilidade_racial_escolha"):
                val = esc.get(chave)
                if isinstance(val, str) and val.strip():
                    escolhas_bencao.append(val.strip())
                elif isinstance(val, list):
                    for item in val:
                        if isinstance(item, str) and item.strip():
                            escolhas_bencao.append(item.strip())
            for item_b in escolhas_bencao:
                dados_b = DADOS_HABILIDADES_RACIAIS.get(item_b) or next(
                    (v for v in DADOS_HABILIDADES_RACIAIS.values() if v.get("nome") == item_b),
                    None,
                )
                if not dados_b:
                    continue
                nome_b = dados_b["nome"]
                if nome_b in nomes_existentes:
                    continue
                extras.append(Habilidade(
                    nome=nome_b,
                    tipo=dados_b.get("tipo", "Poder Geral (Raça)"),
                    descricao=dados_b.get("descricao", ""),
                    fonte=f"Escolha: {hab.nome}",
                    efeitos=dict(dados_b.get("efeitos") or {}),
                    escolhas_aplicadas={},
                ))
                nomes_existentes.add(nome_b)
        elif hab.nome == "Resquícios da Outra Vida":
            tam_alt = esc.get("tamanho_outra_raca") or esc.get("tamanho")
            if isinstance(tam_alt, str) and tam_alt.strip():
                ef = dict(hab.efeitos or {})
                ef["tamanho"] = tam_alt.strip()
                hab.efeitos = ef

    if extras:
        ficha.habilidades.extend(extras)


def sincronizar_poderes_habilidades(ficha: Personagem, memoria_global: Optional[Dict] = None):
    logger.info("--- [X] Sincronizando Sub-Poderes (Filhos) ---")
    if memoria_global is None:
        memoria_global = {}
    poderes_permitidos = {}

    # 1. Varre as habilidades PAI
    for hab in ficha.habilidades:
        escolhas = hab.escolhas_aplicadas or {}
        chaves_de_busca = ["poder_geral", "poder_tormenta",
                           "poder_escolha", "habilidade_racial_escolha"]

        for chave in chaves_de_busca:
            if chave in escolhas:
                val = escolhas[chave]
                if isinstance(val, list):
                    for v in val:
                        if isinstance(v, str) and v:
                            poderes_permitidos[v] = hab.nome
                elif isinstance(val, str) and val:
                    poderes_permitidos[val] = hab.nome

        mp_val = escolhas.get("memoria_postuma")
        if isinstance(mp_val, str) and mp_val:
            poderes_permitidos[mp_val] = hab.nome
        for chave, valor in escolhas.items():
            if (chave.startswith("poder_") or "_poder" in chave or "habilidade_" in chave) and chave not in chaves_de_busca:
                if isinstance(valor, str) and valor:
                    poderes_permitidos[valor] = hab.nome
                elif isinstance(valor, list):
                    for v in valor:
                        if isinstance(v, str) and v:
                            poderes_permitidos[v] = hab.nome

    # 2. Reconstrução
    nomes_atuais = {h.nome for h in ficha.habilidades}
    novos_poderes = []

    for id_escolha, nome_origem in poderes_permitidos.items():
        dados = None
        tipo_encontrado = "Poder Geral"

        # A. Prioridade Absoluta: Habilidades Raciais (Pelo ID)
        if id_escolha in DADOS_HABILIDADES_RACIAIS:
            dados = DADOS_HABILIDADES_RACIAIS[id_escolha]
            tipo_encontrado = "Racial"

        # B. Busca em Tormenta
        if not dados:
            for v in DADOS_PODERES_TORMENTA.values():
                if v["nome"] == id_escolha:
                    dados = v
                    tipo_encontrado = "Poder da Tormenta"
                    break

        # C. Busca em Gerais
        if not dados:
            for k, v in HABILIDADES_GERAIS.items():
                if v["nome"] == id_escolha:
                    dados = v
                    tipo_encontrado = v.get("tipo", "Poder Geral")
                    break

        # D. Fallback: Busca reversa por Nome
        if not dados:
            for k, v in DADOS_HABILIDADES_RACIAIS.items():
                if v["nome"] == id_escolha:
                    dados = v
                    tipo_encontrado = "Racial"
                    break

        # Criação da Habilidade
        if dados:
            nome_real = dados["nome"]
            if nome_real not in nomes_atuais:
                # CORREÇÃO PYLANCE: Garante dict com "or {}"
                escolhas_recuperadas = memoria_global.get(
                    nome_real, memoria_global.get(id_escolha, {})) or {}

                novos_poderes.append(Habilidade(
                    nome=nome_real,
                    tipo=tipo_encontrado,
                    descricao=dados.get("descricao", ""),
                    efeitos=dados.get("efeitos", {}),
                    fonte=f"Habilidade: {nome_origem}",
                    escolhas_aplicadas=escolhas_recuperadas
                ))
                nomes_atuais.add(nome_real)
        else:
            if id_escolha not in nomes_atuais and id_escolha not in DADOS_PERICIAS and not id_escolha.startswith("Ofício"):
                nome_formatado = id_escolha.replace(
                    "_", " ").title() if "_" in id_escolha else id_escolha
                novos_poderes.append(Habilidade(
                    nome=nome_formatado,
                    tipo="Poder Extra",
                    descricao="Habilidade selecionada.",
                    fonte=f"Habilidade: {nome_origem}"
                ))

    if novos_poderes:
        ficha.habilidades.extend(novos_poderes)

    from .escolhas_suplementos import processar_escolhas_suplementos
    processar_escolhas_suplementos(ficha)
    _processar_escolhas_bestiario(ficha)

    # Anota em qual nível cada habilidade/poder foi obtido (para exibição na ficha e no Roll20)
    import re as _re_nv
    nivel_max = max(
        int(getattr(ficha.cabecalho, "nivel_total", 1) or 1),
        sum(int(getattr(cl, "nivel", 0) or 0) for cl in (ficha.classes or [])) or 1,
    )
    prox_slot_nivel = 2
    for hab in ficha.habilidades:
        if getattr(hab, "nivel_obtido", None):
            continue
        tipo_h = (hab.tipo or "").strip()
        fonte_h = (hab.fonte or "").strip()
        m_nv = _re_nv.search(r"\((\d+)\)", fonte_h)
        if m_nv:
            hab.nivel_obtido = int(m_nv.group(1))
        elif (
            tipo_h in ("Racial", "Origem", "Poder de Origem", "Poder Concedido", "Complicação")
            or fonte_h.startswith(("Origem:", "Devoção:", "Habilidade:", "Raça:"))
        ):
            hab.nivel_obtido = 1
        elif "Poder de" in tipo_h or tipo_h in ("Poder Geral", "Poder da Tormenta"):
            hab.nivel_obtido = min(prox_slot_nivel, nivel_max)
            prox_slot_nivel += 1
        else:
            hab.nivel_obtido = 1


def processar_acumulo_habilidades(ficha: Personagem):
    contagem_nomes: Dict[str, int] = {}
    contagem_por_nome: Dict[str, int] = {}
    for hab in ficha.habilidades:
        nome_norm = (hab.nome or "").strip().lower()
        if nome_norm:
            contagem_por_nome[nome_norm] = contagem_por_nome.get(nome_norm, 0) + 1
        ativavel = (hab.efeitos or {}).get("habilidade_ativavel")
        if ativavel and "nome_acumulo" in ativavel:
            chave = ativavel["nome_acumulo"]
            contagem_nomes[chave] = contagem_nomes.get(chave, 0) + 1

    duplicadas_bonificadas = set()

    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        nome_norm = (hab.nome or "").strip().lower()
        reaprendida = bool(efeitos.get("_reaprendida"))

        # 1. Redução de custo PM em habilidade ativável acumulada (ex.: Kliren + Inventor)
        ativavel = efeitos.get("habilidade_ativavel")
        if ativavel and "nome_acumulo" in ativavel:
            chave = ativavel["nome_acumulo"]
            acumulou = reaprendida or contagem_nomes.get(chave, 0) >= 2 or contagem_por_nome.get(chave.lower(), 0) >= 2
            if acumulou:
                reducao = ativavel.get("reducao_se_acumular", 0)
                if reducao > 0 and "[Custo reduzido por duplicata:" not in (hab.descricao or ""):
                    efeitos_copia = dict(efeitos)
                    ativavel_copia = dict(ativavel)
                    custo_original = ativavel_copia["custo"]
                    novo_custo = max(0, custo_original - reducao)
                    ativavel_copia["custo"] = novo_custo
                    efeitos_copia["habilidade_ativavel"] = ativavel_copia
                    hab.efeitos = efeitos_copia
                    hab.descricao = (hab.descricao or "") + f" [Custo reduzido por duplicata: {novo_custo} PM]"

        # 2. Bônus de perícia por reaprendizado (ex.: Dahllan + Druida em Empatia Selvagem -> +2 Adestramento)
        efeitos = hab.efeitos or {}
        bonus_dup = efeitos.get("bonus_pericia_se_duplicada")
        if isinstance(bonus_dup, dict) and bonus_dup and nome_norm not in duplicadas_bonificadas:
            if reaprendida or contagem_por_nome.get(nome_norm, 0) >= 2:
                efeitos_copia = dict(efeitos)
                bonus_pericia = dict(efeitos_copia.get("bonus_pericia") or {})
                resumo_partes = []
                for pericia_nome, val in bonus_dup.items():
                    if isinstance(pericia_nome, str) and isinstance(val, (int, float)):
                        bonus_pericia[pericia_nome] = bonus_pericia.get(pericia_nome, 0) + int(val)
                        resumo_partes.append(f"+{int(val)} {pericia_nome}")
                efeitos_copia["bonus_pericia"] = bonus_pericia
                hab.efeitos = efeitos_copia
                duplicadas_bonificadas.add(nome_norm)
                if resumo_partes:
                    tag_reap = f" [Reaprendida: {', '.join(resumo_partes)}]"
                    if tag_reap not in (hab.descricao or ""):
                        hab.descricao = (hab.descricao or "") + tag_reap


def atualizar_efeitos_ativos(ficha: Personagem):
    lista_efeitos = []
    for hab in ficha.habilidades:
        efeitos = (hab.efeitos or {}).copy()
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        if "magias_duradouras" in efeitos:
            from ..dados_magias import DADOS_MAGIAS
            for nome_magia in efeitos["magias_duradouras"]:
                dados_magia = next(
                    (m for m in DADOS_MAGIAS.values() if m.get("nome") == nome_magia), None)
                if dados_magia:
                    desc = dados_magia.get("descricao", "").rstrip('.')
                    lista_efeitos.append(f"{nome_magia}: {desc}")
                else:
                    lista_efeitos.append(f"{nome_magia}")

        if "imunidade" in efeitos:
            for imune in efeitos["imunidade"]:
                lista_efeitos.append(f"Imune a {imune.capitalize()}")
        if "sentidos" in efeitos:
            for sentido in efeitos["sentidos"]:
                lista_efeitos.append(f"{sentido}")
        rd_esc = efeitos.get("resistencia_rd_escolha")
        if isinstance(rd_esc, str) and rd_esc:
            lista_efeitos.append(f"RD 10 a {rd_esc} (ascendência)")
        imn_esc = efeitos.get("imunidade_dano_escolha")
        if isinstance(imn_esc, str) and imn_esc:
            lista_efeitos.append(f"Imune a {imn_esc} (fonte elemental)")
        if efeitos.get("resistencia_tormenta"):
            lista_efeitos.append(f"+{efeitos['resistencia_tormenta']} em resistências vs Tormenta/lefeu")
        if efeitos.get("resistencia_veneno"):
            lista_efeitos.append(f"+{efeitos['resistencia_veneno']} em resistências contra veneno")
        if efeitos.get("deslocamento_escalada_igual"):
            lista_efeitos.append(f"Deslocamento de escalada: {ficha.status.deslocamento}m")
        if efeitos.get("deslocamento_escalada"):
            lista_efeitos.append(f"Deslocamento de escalada: {efeitos['deslocamento_escalada']}m")
        if efeitos.get("deslocamento_natacao_igual"):
            lista_efeitos.append(f"Deslocamento de natação: {ficha.status.deslocamento}m")
        if efeitos.get("deslocamento_natacao"):
            lista_efeitos.append(f"Deslocamento de natação: {efeitos['deslocamento_natacao']}m")
        if efeitos.get("imune_flanqueado"):
            lista_efeitos.append("Imune a ser flanqueado")
        if efeitos.get("tipo_criatura"):
            lista_efeitos.append(f"Tipo de criatura: {efeitos['tipo_criatura']}")
        ba = efeitos.get("bonus_ataque_arma") or {}
        for vv in sorted(set(ba.values())):
            armas = ", ".join(k for k, v in ba.items() if v == vv)
            lista_efeitos.append(f"+{vv} ataque com: {armas}")
        bd = efeitos.get("bonus_dano_arma") or {}
        for vv in sorted(set(bd.values())):
            armas = ", ".join(k for k, v in bd.items() if v == vv)
            lista_efeitos.append(f"+{vv} dano com: {armas}")
        if efeitos.get("dano_arma_base"):
            lista_efeitos.append("Dano de arremesso/funda aumentado em 1 passo")
        if efeitos.get("furia_arremesso"):
            lista_efeitos.append("Fúria aplica bônus em ataque e dano também a armas de arremesso")
        if efeitos.get("inspiracao_aplica_dano"):
            lista_efeitos.append("Inspiração aplica bônus também em rolagens de dano (Inspiração Marcial)")
        if efeitos.get("cd_bardo_inspiracao"):
            lista_efeitos.append(f"+{efeitos['cd_bardo_inspiracao']} na CD de habilidades de bardo sob Inspiração (Arte Mágica)")
        if efeitos.get("artista_completo"):
            lista_efeitos.append("Inspiração como ação livre; custo em PM pela metade sob Inspiração (Artista Completo)")
        if efeitos.get("estrelato_bonus_carisma"):
            lista_efeitos.append(f"+{efeitos['estrelato_bonus_carisma']} em perícias de Carisma ao impressionar plateia (Estrelato)")
        if efeitos.get("golpe_magico_pm_temp"):
            lista_efeitos.append(f"+{efeitos['golpe_magico_pm_temp']} PM temporários ao acertar corpo a corpo sob Inspiração (Golpe Mágico)")
        vps = efeitos.get("vantagem_pericia_situacional")
        if isinstance(vps, dict) and vps:
            pares = ", ".join(f"{k} ({v})" for k, v in vps.items())
            lista_efeitos.append(f"Rola 2 dados e usa o melhor em: {pares}")
        if efeitos.get("evasao_aprimorada"):
            lista_efeitos.append("Evasão Aprimorada: sem dano ao passar em Reflexos; metade ao falhar")
        elif efeitos.get("evasao"):
            lista_efeitos.append("Evasão: sem dano ao passar em Reflexos para metade")
        if efeitos.get("panache_recupera_pm"):
            lista_efeitos.append(f"Panache: recupera {efeitos['panache_recupera_pm']} PM em crítico ou ao reduzir inimigo a 0 PV")
        if efeitos.get("sorte_de_nimb"):
            lista_efeitos.append("Sorte de Nimb: 5 PM para rolar teste novamente (11+ vira 20 natural)")
        if efeitos.get("pernas_do_mar"):
            lista_efeitos.append("Pernas do Mar: não fica desprevenido nem reduz deslocamento equilibrando/escalando")
        if efeitos.get("presenca_paralisante"):
            lista_efeitos.append("Presença Paralisante: ação padrão extra na 1ª rodada se for o primeiro na iniciativa")
        if efeitos.get("grudar_o_cano"):
            lista_efeitos.append("Grudar o Cano: sem penalidade de -5 e +1 passo de dano com arma de fogo contra adjacente")
        if efeitos.get("abusar_dos_fracos_passo_dano"):
            lista_efeitos.append("Abusar dos Fracos: +1 passo de dano contra criatura sob condição de medo")
        if efeitos.get("foliao_bonus_carisma"):
            lista_efeitos.append(f"Folião: +{efeitos['foliao_bonus_carisma']} em perícias de Carisma e +1 atitude em festas/tavernas")
        if efeitos.get("rastreador_sem_penalidade"):
            lista_efeitos.append("Rastreador: deslocamento normal enquanto rastreia sem penalidade")
        if efeitos.get("caminho_do_explorador"):
            lista_efeitos.append("Caminho do Explorador: ignora terreno difícil e +10 CD para rastreá-lo no terreno escolhido")
        if efeitos.get("mestre_cacador"):
            lista_efeitos.append("Mestre Caçador: Marca da Presa ação livre; recupera 5 PM ao abater criatura marcada")
        if efeitos.get("armadilheiro_soma_sab"):
            lista_efeitos.append("Armadilheiro: soma Sabedoria no dano e na CD das armadilhas")
        if efeitos.get("espreitar_marca_presa"):
            lista_efeitos.append("Espreitar: +1 em perícias contra criatura marcada (+1 por PM extra; dobra com Inimigo)")
        if efeitos.get("ponto_fraco_margem"):
            lista_efeitos.append(f"Ponto Fraco: +{efeitos['ponto_fraco_margem']} margem de ameaça contra criatura marcada (dobra com Inimigo)")
        if efeitos.get("marca_presa_alcance") == "Longo":
            lista_efeitos.append("Olho do Falcão: usa Marca da Presa em alcance longo")
        if efeitos.get("codigo_de_honra"):
            lista_efeitos.append("Código de Honra: não pode flanquear nem atacar caído/desprevenido/incapaz")
        if efeitos.get("resoluto"):
            lista_efeitos.append("Resoluto: 1 PM para refazer resistência contra condição com +5")
        if efeitos.get("bravura_final"):
            lista_efeitos.append("Bravura Final: 3 PM (sustentada) para continuar de pé com 0 ou menos PV")
        if efeitos.get("rd_condicional_covardes"):
            lista_efeitos.append(f"Desprezar os Covardes: RD {efeitos['rd_condicional_covardes']} se caído, desprevenido ou flanqueado")
        if efeitos.get("montaria_corajosa_dano"):
            lista_efeitos.append(f"Montaria Corajosa: +{efeitos['montaria_corajosa_dano']} em dano corpo a corpo montado")
        if efeitos.get("armadura_honra_pv_temp"):
            lista_efeitos.append("Armadura da Honra: PV temporários (Nível + Car) no início de cada cena")
        if efeitos.get("estandarte_pm_temp"):
            lista_efeitos.append("Estandarte: você e aliados recebem PM temporários (Car, mín 1) no início da cena")
        if efeitos.get("mao_da_divindade"):
            lista_efeitos.append("Mão da Divindade: 15 PM para lançar 3 magias divinas quaisquer como ação livre (atordoado 1d4 rodadas)")
        if efeitos.get("autoridade_eclesiastica"):
            lista_efeitos.append("Autoridade Eclesiástica: +5 Diplomacia/Intimidação com devotos e metade do preço em templos da divindade")
        if efeitos.get("mestre_celebrante"):
            lista_efeitos.append("Mestre Celebrante: Missas afetam 10x mais pessoas e dobram seus benefícios")
        if efeitos.get("comunhao_vital"):
            lista_efeitos.append("Comunhão Vital: +2 PM em magia de cura para curar metade em outro alvo em alcance curto")
        if efeitos.get("prece_de_combate"):
            lista_efeitos.append("Prece de Combate: +2 PM para lançar magia divina (padrão) em si mesmo como ação de movimento")
        if efeitos.get("magia_sagrada_profana"):
            lista_efeitos.append("Magia Sagrada/Profana: +1 PM para mudar dano de magia divina para luz ou trevas")
        if efeitos.get("imunidade_terreno_dificil_natural"):
            lista_efeitos.append("Caminho dos Ermos: ignora terreno difícil e +10 CD para rastreá-lo em terrenos naturais")
        if efeitos.get("forca_da_natureza"):
            lista_efeitos.append("Força da Natureza: -2 PM e +2 CD em magias (-4 PM e +4 CD em terrenos naturais)")
        if efeitos.get("bonus_dano_dado_frio"):
            lista_efeitos.append(f"Aspecto do Inverno: +{efeitos['bonus_dano_dado_frio']} dano por dado em magias de frio")
        if efeitos.get("veneno_cd_bonus"):
            lista_efeitos.append(f"Coração da Selva: +{efeitos['veneno_cd_bonus']} CD e +{efeitos.get('veneno_dano_por_dado', 1)} perda de vida/dado em venenos")
        if efeitos.get("magia_em_forma_selvagem"):
            lista_efeitos.append("Magia Natural: lança magias e empunha catalisadores/esotéricos em forma selvagem")
        if efeitos.get("armas_naturais_margem_ameaca"):
            lista_efeitos.append(f"Presas Afiadas: +{efeitos['armas_naturais_margem_ameaca']} margem de ameaça em armas naturais")
        if efeitos.get("forma_primal"):
            lista_efeitos.append("Forma Primal: combina benefícios de dois tipos de animais na Forma Selvagem")
        if efeitos.get("durao"):
            lista_efeitos.append("Durão: 3 PM ao sofrer dano para reduzir à metade")
        if efeitos.get("ataque_extra"):
            lista_efeitos.append("Ataque Extra: 2 PM ao agredir para 1 ataque adicional (1x/rodada)")
        if efeitos.get("campeao"):
            lista_efeitos.append("Campeão: +1 passo de dano em todos os ataques; recupera metade dos PM em Ataque Especial/Golpe Pessoal")
        if efeitos.get("mestre_arma_passo_dano") or (hab.nome or "") == "Mestre em Arma":
            arma_ma = (hab.escolhas_aplicadas or {}).get("arma") or (hab.escolhas_aplicadas or {}).get("arma_escolhida")
            if arma_ma:
                lista_efeitos.append(f"Mestre em Arma ({arma_ma}): +1 passo de dano; 2 PM para rolar novamente teste de ataque")
            else:
                lista_efeitos.append("Mestre em Arma: escolha uma arma (+1 passo de dano; 2 PM para rolar novamente teste de ataque)")
        if efeitos.get("foco_pericia_escolha") or (hab.nome or "") == "Foco em Perícia":
            per_fp = (hab.escolhas_aplicadas or {}).get("pericia") or (hab.escolhas_aplicadas or {}).get("pericia_escolhida")
            if per_fp:
                lista_efeitos.append(f"Foco em Perícia ({per_fp}): 1 PM para rolar 2d20 e usar o melhor")
        if efeitos.get("foco_magia_reducao_pm") or (hab.nome or "") == "Foco em Magia":
            mag_fm = (hab.escolhas_aplicadas or {}).get("magia") or (hab.escolhas_aplicadas or {}).get("magia_escolhida")
            if mag_fm:
                lista_efeitos.append(f"Foco em Magia ({mag_fm}): −1 PM cumulativo ao lançar")
        if efeitos.get("explorador_terreno") or (hab.nome or "") == "Explorador":
            terr_exp = (hab.escolhas_aplicadas or {}).get("terreno")
            if terr_exp:
                lista_efeitos.append(f"Explorador ({terr_exp}): +SAB na Defesa e perícias no terreno predileto")
        if efeitos.get("inimigo_predileto_escolha") or (hab.nome or "") == "Inimigo de (Criatura)":
            cri_in = (hab.escolhas_aplicadas or {}).get("criatura")
            if cri_in:
                lista_efeitos.append(f"Inimigo de {cri_in}: dobra os dados de dano da Marca da Presa contra {cri_in}")
        if efeitos.get("destruidor_rerrolar_1_2"):
            lista_efeitos.append("Destruidor: rola novamente 1 ou 2 no dano com armas corpo a corpo de duas mãos")
        if efeitos.get("valentao_bonus"):
            lista_efeitos.append(f"Valentão: +{efeitos['valentao_bonus']} ataque e dano contra caídos, desprevenidos, flanqueados ou indefesos")
        if efeitos.get("romper_resistencias_rd"):
            lista_efeitos.append(f"Romper Resistências: +1 PM no Ataque Especial para ignorar {efeitos['romper_resistencias_rd']} de RD")
        if efeitos.get("golpe_de_raspao"):
            lista_efeitos.append("Golpe de Raspão: 2 PM ao errar ataque para causar metade do dano (1x/rodada)")
        if efeitos.get("comerciante_venda_pct"):
            lista_efeitos.append(f"Comerciante: vende itens {efeitos['comerciante_venda_pct']}% mais caro")
        if efeitos.get("olho_do_dragao"):
            lista_efeitos.append("Olho do Dragão: ação completa para identificar automaticamente item mágico")
        if efeitos.get("obra_prima"):
            lista_efeitos.append("Obra-Prima: item único (~5 melhorias e 4 encantos) sem custo")
        if efeitos.get("alquimista_batalha_soma_int"):
            lista_efeitos.append("Alquimista de Batalha: soma Inteligência no dano de alquímicos e poções")
        if efeitos.get("cano_raiado_margem"):
            lista_efeitos.append(f"Cano Raiado: +{efeitos['cano_raiado_margem']} margem de ameaça em arma de disparo fabricada por você")
        if efeitos.get("ferreiro_passo_dano"):
            lista_efeitos.append("Ferreiro: +1 passo de dano em arma corpo a corpo fabricada por você")
        if efeitos.get("granadeiro_alcance_medio"):
            lista_efeitos.append("Granadeiro: arremessa alquímicos/poções em alcance médio e usa Int na CD")
        if efeitos.get("mestre_cuca_bonus"):
            lista_efeitos.append(f"Mestre Cuca: +{efeitos['mestre_cuca_bonus']} no bônus numérico das comidas cozinhadas")
        if efeitos.get("sintese_rapida_dobro_doses"):
            lista_efeitos.append("Síntese Rápida: fabrica o dobro de doses de alquímico/poção no mesmo tempo")
        if efeitos.get("pessoa_certa_trabalho"):
            lista_efeitos.append("A Pessoa Certa para o Trabalho: 5 PM para +10 em ataque furtivo ou perícia de ladino")
        if efeitos.get("sombra_furtividade"):
            lista_efeitos.append("Sombra: sem penalidade de Furtividade ao mover normal; -10 para ações chamativas")
        if efeitos.get("gatuno_escalar"):
            lista_efeitos.append("Gatuno: não fica desprevenido e escala com deslocamento normal")
        if efeitos.get("escapista_bonus"):
            lista_efeitos.append(f"Escapista: +{efeitos['escapista_bonus']} em Acrobacia para escapar/passar e contra efeitos de movimento")
        if efeitos.get("saqueador_tumbas_bonus"):
            lista_efeitos.append(f"Saqueador de Tumbas: +{efeitos['saqueador_tumbas_bonus']} contra armadilhas; desabilita com ação padrão")
        if efeitos.get("veneno_duracao_ataques"):
            lista_efeitos.append(f"Veneno Persistente: veneno aplicado dura {efeitos['veneno_duracao_ataques']} ataques")
        if efeitos.get("mao_na_boca_agarrar"):
            lista_efeitos.append(f"Mão na Boca: +{efeitos['mao_na_boca_agarrar']} em agarrar; agarrar ação livre após ataque furtivo em desprevenido")
        if efeitos.get("dono_da_rua"):
            lista_efeitos.append("Dono da Rua: dano desarmado 2d10; ação agredir desarmada faz 2 ataques")
        if efeitos.get("resistencia_medo_mental"):
            lista_efeitos.append(f"Convencido: +{efeitos['resistencia_medo_mental']} em resistências contra medo e efeitos mentais")
        if efeitos.get("desarmado_ignora_rd"):
            lista_efeitos.append(f"Punhos de Adamante: ataques desarmados ignoram {efeitos['desarmado_ignora_rd']} de RD")
        if efeitos.get("lutador_chao_manobra"):
            lista_efeitos.append(f"Lutador de Chão: +{efeitos['lutador_chao_manobra']} para agarrar e derrubar; 1 PM derrubar livre")
        if efeitos.get("desarmado_soma_con_dano"):
            lista_efeitos.append("Trincado: soma Constituição nas rolagens de dano desarmado")
        if efeitos.get("ate_acertar_bonus"):
            lista_efeitos.append(f"Até Acertar: +{efeitos['ate_acertar_bonus']} cumulativo em ataque/dano desarmado ao errar")
        if efeitos.get("realeza"):
            lista_efeitos.append("Realeza: +5 CD Presença Aristocrática; inimigos reduzidos a 0 PV por Palavras Afiadas lutam ao seu lado")
        if efeitos.get("voz_poderosa_alcance"):
            lista_efeitos.append("Voz Poderosa: habilidades de nobre de alcance curto passam para alcance médio")
        if efeitos.get("presenca_majestosa"):
            lista_efeitos.append("Presença Majestosa: Presença Aristocrática afeta qualquer criatura com Int e mais de 1x/cena")
        if efeitos.get("lingua_rapida_penalidade"):
            lista_efeitos.append("Língua Rápida: mudar atitude como ação completa sofre -5 em vez de -10")
        if efeitos.get("general_pm_temp"):
            lista_efeitos.append(f"General: aliados direcionados por Estrategista recebem {efeitos['general_pm_temp']} PM temporários")
        if efeitos.get("invencao_potente_cd"):
            bonus_cd_inv = int(efeitos.get("invencao_potente_cd") or 2)
            lista_efeitos.append(f"Invenção Potente: +{bonus_cd_inv} na CD de itens e engenhocas")
        if efeitos.get("dano_extra_frio"):
            lista_efeitos.append(f"Herança Gélida: +{efeitos['dano_extra_frio']} pontos de dano de frio ao causar dano")
        if efeitos.get("ignora_terreno_dificil_natural"):
            lista_efeitos.append("Graça de Beluhga: deslocamento não é reduzido por terreno difícil natural")
        if efeitos.get("conta_como_medio_armas"):
            lista_efeitos.append("Corpo Felino: conta como Média para fins das armas que usa")
        if efeitos.get("concede_presenca_aristocratica"):
            lista_efeitos.append("Presença Majestosa: concede Presença Aristocrática (ou –1 PM e +2 na CD se já possuir)")
        if efeitos.get("ignora_penalidade_armadura_pericias"):
            lista_efeitos.append(
                f"Predador Sorrateiro: ignora penalidade de armadura em {', '.join(efeitos['ignora_penalidade_armadura_pericias'])}"
            )
        if hab.nome == "Controlar Licantropia":
            lista_efeitos.append(
                "Controlar Licantropia: rola 2 dados em Vontade para evitar transformação; 3 PM assume forma; efeitos de Forma Selvagem aplicam-se"
            )
        if hab.nome == "Dieta de Sangue":
            lista_efeitos.append(
                "Dieta de Sangue: efeitos variam conforme sangue ingerido (Humanoide, Espírito, Monstro ou Animal)"
            )
        if hab.nome == "Alma da Fornalha":
            lista_efeitos.append(
                "Alma da Fornalha: imune a fogo; +2 PM no Calor Natural eleva bônus para +2d6 de fogo"
            )
        if hab.nome == "Natureza Não Viva":
            lista_efeitos.append(
                "Natureza Não Viva: Morto-Vivo; dano de trevas recupera PV e cura de luz causa dano; não beneficia de alimentação"
            )

    conds_ef = {str(c).strip() for c in (getattr(ficha, "condicoes_ativas", None) or [])}
    if "licantropia_humana" in conds_ef:
        lista_efeitos.append("Licantropia (Forma Humanoide): Faro, Visão na Penumbra, +5 Adestramento c/ lobos, Aversão a Mitral")
    if "licantropia_hibrida" in conds_ef:
        lista_efeitos.append("Licantropia (Forma Híbrida): +2 Força, Mordida 1d6, Garras 1d6 x2; equipamentos vestidos mantêm efeitos")
    if "licantropia_lupina" in conds_ef:
        lista_efeitos.append("Licantropia (Forma de Lobo): Médio, 15m, +2 Força, Mordida 1d6 (derrubar 1 PM), +10 Enganação como animal; não fala/lança magias")
    if "vampiro_dieta_humanoide" in conds_ef:
        lista_efeitos.append("Dieta de Sangue (Humanoide): sem benefícios ou penalidades adicionais")
    if "vampiro_dieta_espirito" in conds_ef:
        lista_efeitos.append("Dieta de Sangue (Espírito): +2 PM por patamar e +2 na CD de habilidades mágicas")
    if "vampiro_dieta_monstro" in conds_ef:
        lista_efeitos.append("Dieta de Sangue (Monstro): +1 em Força e –2 em perícias baseadas em Carisma (exceto Intimidação)")
    if "vampiro_dieta_animal" in conds_ef:
        lista_efeitos.append("Dieta de Sangue (Animal): fica fraco até ingerir sangue de outro tipo de criatura")

    ficha.status.efeitos_ativos = sorted(list(set(lista_efeitos)))


def sincronizar_escolhas_de_caminho(ficha: Personagem) -> Personagem:
    """Grava a subclasse atual na habilidade de Caminho (ex.: Caminho do Arcanista),
    para o frontend exibir a escolha como chip (padrão 'Aumento de Atributo').
    Em multiclasse, busca a subclasse na classe dona da habilidade."""
    if not ficha.classes:
        return ficha
    for h in ficha.habilidades:
        efeitos = h.efeitos or {}
        if efeitos.get("escolha_subclasse"):
            fonte_h = (h.fonte or "").strip()
            nome_h = (h.nome or "").strip()
            classe_dona = next(
                (
                    c for c in ficha.classes
                    if (c.nome and (fonte_h.startswith(c.nome) or c.nome.lower() in nome_h.lower()))
                ),
                ficha.classes[0],
            )
            subclasse = classe_dona.subclasse or ""
            escolhas = dict(h.escolhas_aplicadas or {})
            escolhas.pop("escolha_subclasse", None)  # limpa poluição antiga
            escolhas["subclasse"] = subclasse
            h.escolhas_aplicadas = escolhas
    return ficha
