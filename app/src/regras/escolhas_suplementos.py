# -*- coding: utf-8 -*-
"""Processamento mecânico das escolhas interativas de suplementos (Ameaças + Atlas).

Executa dentro de `garantir_habilidades_iniciais` (antes de atributos, status,
perícias, combate e magias) para que toda escolha salva em `escolhas_aplicadas`
aplique efeitos reais no motor e limpe escolhas antigas ao ser alterada.
"""
from __future__ import annotations

from ..dados_habilidades import HABILIDADES_GERAIS
from ..dados_habilidades_classe import DADOS_HABILIDADES_CLASSE
from ..dados_poderes_tormenta import DADOS_PODERES_TORMENTA
from ..models import Habilidade, Personagem

_ATTR_FULL_TO_SHORT = {
    "forca": "For",
    "destreza": "Des",
    "constituicao": "Con",
    "inteligencia": "Int",
    "sabedoria": "Sab",
    "carisma": "Car",
}


def _buscar_poder_catalogo(nome: str) -> dict | None:
    if not nome:
        return None
    for dic in (DADOS_HABILIDADES_CLASSE, HABILIDADES_GERAIS, DADOS_PODERES_TORMENTA):
        if nome in dic and isinstance(dic[nome], dict):
            return dic[nome]
        for v in dic.values():
            if isinstance(v, dict) and v.get("nome") == nome:
                return v
    return None


def processar_escolhas_suplementos(ficha: Personagem) -> None:
    """Resolve escolhas interativas de raças/origens de suplementos em efeitos reais."""
    if not ficha.habilidades:
        return

    # Remove sub-habilidades derivadas de escolhas anteriores para recalcular do zero
    ficha.habilidades = [
        h for h in ficha.habilidades
        if not (h.fonte or "").startswith("Escolha: ")
    ]
    nomes_existentes = {h.nome for h in ficha.habilidades}
    extras: list[Habilidade] = []

    def _injetar(nome: str, tipo: str, descricao: str, origem_hab: str, efeitos: dict, nivel: int | None = None):
        if not nome or nome in nomes_existentes:
            return
        h = Habilidade(
            nome=nome,
            tipo=tipo,
            descricao=descricao,
            fonte=f"Escolha: {origem_hab}",
            efeitos=dict(efeitos),
            escolhas_aplicadas={},
        )
        if nivel is not None and hasattr(h, "nivel"):
            h.nivel = nivel
        extras.append(h)
        nomes_existentes.add(nome)

    # Detecta se Kallyanach escolheu Escamas Elementais (aumenta RD da Herança Dracônica para 10)
    tem_escamas_elementais = False
    for hab in ficha.habilidades:
        if hab.nome == "Bênção de Kallyadranoch":
            esc = hab.escolhas_aplicadas or {}
            if "Escamas Elementais" in (esc.get("bencao_1"), esc.get("bencao_2")):
                tem_escamas_elementais = True

    for hab in list(ficha.habilidades):
        esc = hab.escolhas_aplicadas or {}
        if not esc:
            continue
        ef = dict(hab.efeitos or {})

        # ── ATLAS: DUPLO FEÉRICO ──
        if hab.nome == "Origem Regional: Duplo Feérico":
            hab_val = str(esc.get("habilidade_nv1") or "").strip()
            if hab_val:
                if "::" in hab_val:
                    classe_orig, nome_hab = hab_val.split("::", 1)
                else:
                    classe_orig, nome_hab = "", hab_val

                if nome_hab.lower() == "magias":
                    ef_mag: dict = {"pm_max_ini": 1}
                    magia_1 = str(esc.get("magia_1") or "").strip()
                    if magia_1:
                        ef_mag["magia_adicional"] = {"nome": magia_1, "atributo": "Car"}
                    _injetar(
                        nome=f"Magias ({classe_orig or 'Duplo Feérico'})",
                        tipo="Origem",
                        descricao="Duplo Feérico: aprende 1 magia de 1º círculo e recebe +1 PM (sem somar atributo-chave nos PM).",
                        origem_hab=hab.nome,
                        efeitos=ef_mag,
                        nivel=1,
                    )
                else:
                    dados_h = None
                    for d in DADOS_HABILIDADES_CLASSE.values():
                        if isinstance(d, dict) and d.get("nome") == nome_hab and (not classe_orig or d.get("classe") == classe_orig):
                            dados_h = d
                            break
                    _injetar(
                        nome=nome_hab,
                        tipo="Origem",
                        descricao=(dados_h or {}).get("descricao", f"Habilidade de 1º nível copiada via Duplo Feérico ({classe_orig})."),
                        origem_hab=hab.nome,
                        efeitos=dict((dados_h or {}).get("efeitos") or {}),
                        nivel=1,
                    )

        # ── ATLAS: ASPIRANTE A HERÓI (+1 em 1 atributo — já processado por atributos.py via atributo_bonus_escolha) ──
        elif hab.nome == "Origem Regional: Aspirante a Herói":
            continue

        # ── ATLAS: FUTURA LENDA / COSMOPOLITA / ESTANDARTE VIVO ──
        elif hab.nome in (
            "Origem Regional: Futura Lenda",
            "Origem Regional: Cosmopolita",
            "Origem Regional: Estandarte Vivo",
        ):
            chave = (
                "poder_classe" if "Futura Lenda" in hab.nome
                else "poder_geral" if "Cosmopolita" in hab.nome
                else "poder_combate_tormenta"
            )
            nome_p = str(esc.get(chave) or "").strip()
            if nome_p:
                d_p = _buscar_poder_catalogo(nome_p)
                _injetar(
                    nome=(d_p or {}).get("nome", nome_p),
                    tipo=(d_p or {}).get("tipo", "Origem"),
                    descricao=(d_p or {}).get("descricao", f"Poder concedido por {hab.nome}."),
                    origem_hab=hab.nome,
                    efeitos=dict((d_p or {}).get("efeitos") or {}),
                )

        # ── ATLAS: ESTUDANTE DA ACADEMIA ──
        elif hab.nome == "Origem Regional: Estudante da Academia":
            magia_1 = str(esc.get("magia_1") or "").strip()
            if magia_1:
                ef["magia_adicional"] = {"nome": magia_1, "atributo": "Int"}
                hab.efeitos = ef

        # ── ATLAS: DE OUTRO MUNDO ──
        elif hab.nome == "Origem Regional: De Outro Mundo":
            magia_1 = str(esc.get("magia_1") or "").strip()
            attr_full = str(esc.get("atributo") or "inteligencia").strip().lower()
            attr_short = _ATTR_FULL_TO_SHORT.get(attr_full, "Int")
            if magia_1:
                ef["magia_adicional"] = {"nome": magia_1, "atributo": attr_short}
                if esc.get("formato") == "tecnologia":
                    ef["limite_pm_magia_extra"] = 2
                hab.efeitos = ef

        # ── ATLAS: TAMALU ──
        elif hab.nome == "Origem Regional: Tamalu":
            tat = str(esc.get("tatuagem") or "").strip()
            ef.pop("defesa_bonus", None)
            ef.pop("resistencia_magia_bonus", None)
            ef.pop("magia_adicional", None)
            if tat == "defesa":
                ef["defesa_bonus"] = 1
            elif tat == "resistencia_magia":
                ef["resistencia_magia_bonus"] = 2
            elif tat == "magia_1":
                magia_1 = str(esc.get("magia_1") or "").strip()
                if magia_1:
                    ef["magia_adicional"] = {"nome": magia_1, "atributo": "Sab"}
            hab.efeitos = ef

        # ── AMEAÇAS: HERANÇA DRACÔNICA (KALLYANACH) ──
        elif hab.nome == "Herança Dracônica":
            elem = str(esc.get("elemento") or "").strip().lower()
            if elem:
                ef["rd_tipo"] = {elem: 10 if tem_escamas_elementais else 5}
                hab.efeitos = ef

        # ── AMEAÇAS: BÊNÇÃO DE KALLYADRANOCH (KALLYANACH) ──
        elif hab.nome == "Bênção de Kallyadranoch":
            mapa_bencaos = {
                "Armamento Kallyanach": {
                    "descricao": "Arma natural 1d6, crítico x2 (cauda, chifres ou mordida); 1 PM ataque extra.",
                    "efeitos": {"arma_natural": {"nome": "Armamento Kallyanach", "dano": "1d6", "critico": "x2", "tipo": "Perfuração"}, "ataque_extra_pm": 1},
                },
                "Asas Dracônicas": {
                    "descricao": "Pode gastar 1 PM/rodada para voar 9m (fica vulnerável enquanto voa).",
                    "efeitos": {"deslocamento_voo": 9},
                },
                "Escamas Elementais": {
                    "descricao": "+2 na Defesa e aumenta a RD da Herança Dracônica para 10.",
                    "efeitos": {"defesa_bonus": 2},
                },
                "Prática Arcana": {
                    "descricao": "Pode lançar uma magia arcana de 1º círculo do elemento da Herança Dracônica (Int; -1 PM se aprender de novo).",
                    "efeitos": {},
                },
                "Sentidos Dracônicos": {
                    "descricao": "Você recebe faro e visão no escuro.",
                    "efeitos": {"faro": True, "visao_escuro": True},
                },
                "Sopro de Dragão": {
                    "descricao": "Ação padrão, 1 PM: cone 6m causando 1d12 do elemento da Herança Dracônica (Ref CD Con metade).",
                    "efeitos": {},
                },
            }
            for k in ("bencao_1", "bencao_2"):
                b = str(esc.get(k) or "").strip()
                if b in mapa_bencaos:
                    _injetar(b, "Racial", mapa_bencaos[b]["descricao"], hab.nome, mapa_bencaos[b]["efeitos"])

        # ── AMEAÇAS: TALENTOS DO BANDO (KOBOLDS) ──
        elif hab.nome == "Talentos do Bando":
            mapa_talentos = {
                "Ex-Familiar": {"descricao": "+2 PM e benefícios de um familiar arcano básico.", "efeitos": {"pm_max_ini": 2}},
                "Organizadinhos": {"descricao": "Usa Destreza para limite de carga e +1 item vestido adicional.", "efeitos": {"carga_atributo": "des"}},
            }
            for k in ("talento_1", "talento_2"):
                t = str(esc.get(k) or "").strip()
                if t:
                    meta = mapa_talentos.get(t, {"descricao": f"Talento do Bando: {t}.", "efeitos": {}})
                    _injetar(t, "Racial", meta["descricao"], hab.nome, meta["efeitos"])

        # ── AMEAÇAS: MARAVILHA MECÂNICA (MASHIN) ──
        elif hab.nome == "Maravilha Mecânica":
            from ..dados_golem_desperto import MARAVILHAS_MECANICAS_DADOS
            m = str(esc.get("maravilha_1") or "").strip()
            if m:
                info_m = MARAVILHAS_MECANICAS_DADOS.get(m)
                desc_m = info_m["descricao"] if info_m else f"Maravilha Mecânica do Mashin: {m}."
                ef_m = dict(info_m.get("efeitos") or {}) if info_m else {}
                custo_m = int(info_m.get("custo_pm") or 0) if info_m else 0
                _injetar(m, "Racial", desc_m, hab.nome, ef_m)
                if custo_m > 0 and extras and extras[-1].nome == m:
                    extras[-1].custo_pm = custo_m

        # ── AMEAÇAS: TERROR VIVO (KAIJIN) ──
        elif hab.nome == "Terror Vivo":
            pt = str(esc.get("poder_tormenta") or "").strip()
            if pt:
                d_pt = _buscar_poder_catalogo(pt)
                ef_pt = dict((d_pt or {}).get("efeitos") or {})
                ef_pt["conta_poder_tormenta_sem_perda_car"] = True
                _injetar(
                    nome=(d_pt or {}).get("nome", pt),
                    tipo="Poder da Tormenta",
                    descricao=(d_pt or {}).get("descricao", "Poder da Tormenta concedido por Terror Vivo (sem perda de Carisma)."),
                    origem_hab=hab.nome,
                    efeitos=ef_pt,
                )

        # ── AMEAÇAS: SAPIÊNCIA (MOREAU CORUJA) ──
        elif hab.nome == "Sapiência":
            magia_1 = str(esc.get("magia_1") or "").strip()
            if magia_1:
                ef["magia_adicional"] = {"nome": magia_1, "atributo": "Sab"}
                ef["reducao_custo_magia"] = {"nomes": [magia_1], "valor": 1}
                hab.efeitos = ef

        # ── AMEAÇAS: ESPERTEZA VULPINA (MOREAU RAPOSA) ──
        elif hab.nome == "Esperteza Vulpina":
            bp = {}
            for k in ("pericia_bonus_1", "pericia_bonus_2"):
                p = str(esc.get(k) or "").strip()
                if p:
                    bp[p] = 2
            if bp:
                ef["bonus_pericia"] = bp
                hab.efeitos = ef

        # ── AMEAÇAS: PAPEL TRIBAL (CERATOPS) ──
        elif hab.nome == "Papel Tribal":
            p1 = str(esc.get("pericia_1") or "").strip()
            if p1:
                ef["pericia_treino"] = [p1]
                hab.efeitos = ef

        # ── HERÓIS: DUENDE — SONHOS MALUCOS (+2 PM) ──
        elif hab.nome == "Limitações de Duende":
            sm = esc.get("sonhos_malucos")
            if sm is True or str(sm or "").strip().lower() in ("sim", "true", "1"):
                _injetar(
                    nome="Sonhos Malucos",
                    tipo="Racial",
                    descricao="Duende criado de forma aleatória (1d3, 1d4, 2d6, 3d12): recebe +2 PM de Nimb.",
                    origem_hab=hab.nome,
                    efeitos={"pm_max_ini": 2},
                )

        # ── HERÓIS: TREINADOR — MASCOTE ──
        elif hab.nome == "Mascote":
            m_nome = str(esc.get("mascote") or "").strip()
            if m_nome:
                from ..dados_treinador_herois import DADOS_MASCOTES_TREINADOR
                dados_m = DADOS_MASCOTES_TREINADOR.get(m_nome)
                if dados_m:
                    _injetar(
                        nome=f"Mascote: {dados_m['nome']}",
                        tipo="Poder de Treinador",
                        descricao=dados_m.get("descricao", ""),
                        origem_hab=hab.nome,
                        efeitos=dict(dados_m.get("efeitos") or {}),
                    )

        # ── HERÓIS: ERMITÃO — SÍTIO SAGRADO + TEMPERADO PELO CLIMA (nv 11) ──
        elif hab.nome == "Sítio Sagrado":
            terreno = str(esc.get("terreno") or "").strip()
            nv_erm = sum(int(c.nivel or 0) for c in (ficha.classes or []) if (c.nome or "") == "Ermitão")
            if terreno and nv_erm >= 11:
                from ..dados_variantes_herois import TERRENOS_SITIO_SAGRADO_RD
                tipo_dano_rd = TERRENOS_SITIO_SAGRADO_RD.get(terreno)
                if tipo_dano_rd:
                    _injetar(
                        nome=f"Temperado pelo Clima ({terreno})",
                        tipo="Classe",
                        descricao=f"RD 5 contra {tipo_dano_rd} pelo terreno associado ({terreno}).",
                        origem_hab=hab.nome,
                        efeitos={"resistencia_rd": {tipo_dano_rd: 5}},
                    )

        # ── HERÓIS: VASSALO — LORDE (CAMINHO DO SOLDADO / GOVERNANTE) ──
        elif hab.nome == "Lorde":
            caminho = str(esc.get("caminho_lorde") or "").strip()
            nv_vas = sum(int(c.nivel or 0) for c in (ficha.classes or []) if (c.nome or "") == "Vassalo")
            if caminho == "Caminho do Soldado":
                if nv_vas >= 11:
                    _injetar(
                        nome="Visconde (Caminho do Soldado)",
                        tipo="Classe",
                        descricao="+1 PV por nível de vassalo.",
                        origem_hab=hab.nome,
                        efeitos={"pv_max_ini": nv_vas},
                    )
                if nv_vas >= 13:
                    _injetar(
                        nome="Marquês (Caminho do Soldado)",
                        tipo="Classe",
                        descricao="RD 5 e +2 na Defesa.",
                        origem_hab=hab.nome,
                        efeitos={"resistencia_rd": {"geral": 5}, "defesa_bonus": 2},
                    )
            elif caminho == "Caminho do Governante":
                if nv_vas >= 11:
                    _injetar(
                        nome="Visconde (Caminho do Governante)",
                        tipo="Classe",
                        descricao="+1 em Inteligência.",
                        origem_hab=hab.nome,
                        efeitos={"atributo_bonus": {"int": 1}},
                    )

        # ── HERÓIS: ORIGEM ESPECIAL — MENESTREL (Música de Bardo) ──
        elif hab.nome == "Origem Especial: Menestrel":
            mus = str(esc.get("musica_bardo") or "").strip()
            if mus in ("Balada Fascinante", "Canção Assustadora", "Melodia Curativa"):
                d_mus = _buscar_poder_catalogo(f"Música: {mus}") or _buscar_poder_catalogo(mus)
                _injetar(
                    nome=(d_mus or {}).get("nome", f"Música: {mus}"),
                    tipo="Origem",
                    descricao=(d_mus or {}).get("descricao", f"Poder de Música concedido por Menestrel: {mus}."),
                    origem_hab=hab.nome,
                    efeitos=dict((d_mus or {}).get("efeitos") or {}),
                )

        # ── HERÓIS: ORIGEM ESPECIAL — ESPIÃO (1 perícia com Carisma) ──
        elif hab.nome == "Origem Especial: Espião":
            p_car = str(esc.get("pericia_carisma") or "").strip()
            if p_car and p_car not in ("Luta", "Pontaria"):
                pao = dict(ef.get("pericia_atributo_opcao") or {})
                pao[p_car] = "car"
                ef["pericia_atributo_opcao"] = pao
                hab.efeitos = ef

        # ── HERÓIS: FALATÓRIO CRIATIVO (Goblin: 1 perícia de Carisma -> Inteligência) ──
        elif hab.nome == "Falatório Criativo":
            from ..dados_escolhas import PERICIAS_CARISMA
            p_int = str(esc.get("pericia_int") or "").strip()
            if p_int in PERICIAS_CARISMA:
                pao = dict(ef.get("pericia_atributo_opcao") or {})
                pao[p_int] = "int"
                ef["pericia_atributo_opcao"] = pao
                hab.efeitos = ef

        # ── HERÓIS: GÊNIO INOVADOR (Inventor nv 17: até 2 perícias -> Inteligência) ──
        elif hab.nome == "Gênio Inovador":
            from ..dados_escolhas import PERICIAS_TODAS
            escolhidas = []
            for k_p in ("pericia_1", "pericia_2"):
                p_val = str(esc.get(k_p) or "").strip()
                if p_val in PERICIAS_TODAS and p_val not in escolhidas:
                    escolhidas.append(p_val)
            if escolhidas:
                pao = dict(ef.get("pericia_atributo_opcao") or {})
                for p_val in escolhidas:
                    pao[p_val] = "int"
                ef["pericia_atributo_opcao"] = pao
                hab.efeitos = ef

    # Escriba concede Lendas e Histórias automaticamente (sem precisar de escolha)
    for hab in list(ficha.habilidades):
        if hab.nome == "Origem Especial: Escriba":
            d_lh = _buscar_poder_catalogo("Lendas e Histórias")
            _injetar(
                nome="Lendas e Histórias",
                tipo="Origem",
                descricao=(d_lh or {}).get("descricao", "Concedido pela origem Escriba."),
                origem_hab=hab.nome,
                efeitos=dict((d_lh or {}).get("efeitos") or {}),
            )

    if extras:
        ficha.habilidades.extend(extras)
