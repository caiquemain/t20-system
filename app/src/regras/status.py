from .inventario import catalogo_do_item, calcular_penalidade_armadura
import math
import logging
from typing import Optional, Dict, Any, List
from ..models import Personagem, StatCalculado, FonteBonus
from ..dados_classes import DADOS_CLASSES
from .utils import calcular_modificador
from ..dados_progressao_magias import MAPA_SUBCLASSE_PARA_CLASSE

logger = logging.getLogger("RegrasT20")


def calcular_pv_pm(ficha: Personagem):
    logger.info("--- [4] Calculando PV e PM ---")
    if not ficha.classes:
        return

    c_prim = next((c for c in ficha.classes if getattr(c, "primaria", False)), ficha.classes[0])
    dc = DADOS_CLASSES.get(c_prim.nome or "", {})
    if not dc:
        base = MAPA_SUBCLASSE_PARA_CLASSE.get(c_prim.nome or "")
        if base:
            dc = DADOS_CLASSES.get(base, {})

    mod_con = calcular_modificador(ficha.atributos.constituicao)
    usa_sab_pv = any(
        (h.efeitos or {}).get("pv_usa_sab_em_vez_con") or (h.nome or "") == "Dom da Esperança"
        for h in ficha.habilidades
    )
    mod_pv = calcular_modificador(ficha.atributos.sabedoria) if usa_sab_pv else mod_con
    label_attr_pv = "Sabedoria (Dom da Esperança)" if usa_sab_pv else "Constituição"
    mapa_attr = {
        'for': 'forca', 'des': 'destreza', 'con': 'constituicao',
        'int': 'inteligencia', 'sab': 'sabedoria', 'car': 'carisma'
    }

    # Bônus de habilidades (coletados com rastreio de fonte)
    b_pv_ini = 0
    fontes_pv_ini = []
    fontes_pv_nivel = []
    fontes_pm_nivel = []
    fontes_pm_impar = []
    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        nome = hab.nome or "Habilidade"
        v = efeitos.get("pv_max_ini", 0)
        if v:
            b_pv_ini += v
            fontes_pv_ini.append((nome, v))
        v = efeitos.get("pv_max_nivel", 0)
        if v:
            fontes_pv_nivel.append((nome, v))
        v = efeitos.get("pm_max_nivel", 0)
        if v:
            fontes_pm_nivel.append((nome, v))
        v = efeitos.get("pm_por_nivel_impar", 0)
        if v:
            fontes_pm_impar.append((nome, v))

    # ═══════════════════════════════════════════
    # 🛡️ PV - PILHA DE MODIFICADORES
    # ═══════════════════════════════════════════
    pv_calc = StatCalculado()
    pv_calc.adicionar_bonus(
        fonte=f"Classe: {c_prim.nome} (Inicial)",
        categoria="Classe",
        valor=dc.get("pv_inicial", 20)
    )
    if mod_pv != 0:
        pv_calc.adicionar_bonus(fonte=label_attr_pv, categoria="Atributo", valor=mod_pv)
    for nome, v in fontes_pv_ini:
        pv_calc.adicionar_bonus(fonte=f"{nome} (PV inicial)", categoria="Poder", valor=v)

    for c in ficha.classes:
        n = c.nivel - 1 if c == c_prim else c.nivel
        if n > 0:
            d = DADOS_CLASSES.get(c.nome or "", {})
            pv_calc.adicionar_bonus(
                fonte=f"Classe: {c.nome} ({n} {'níveis' if n > 1 else 'nível'})",
                categoria="Classe",
                valor=n * (d.get("pv_nivel", 5) + mod_pv)
            )

    # ═══════════════════════════════════════════
    # ✨ PM - PILHA DE MODIFICADORES
    # ═══════════════════════════════════════════
    pm_calc = StatCalculado()
    pm_calc.adicionar_bonus(
        fonte=f"Classe: {c_prim.nome} (Inicial)",
        categoria="Classe",
        valor=dc.get("pm_inicial", 5)
    )

    # T20 JdA p. 33 & 226: soma o atributo-chave de cada classe conjuradora,
    # mas o MESMO atributo não é somado duas vezes (ex.: Feiticeiro + Paladino = CAR 1x).
    conds_pm = getattr(ficha, "condicoes_ativas", None) or []
    usa_magia_instintiva = (
        "magia_instintiva_sab" in conds_pm
        and any((h.efeitos or {}).get("atributo_magia_arcana_opcao") == "sab" for h in ficha.habilidades)
    )
    usa_cancao_divina = (
        "cancao_divina_sab" in conds_pm
        and any((h.efeitos or {}).get("atributo_magia_bardo_opcao") == "sab" for h in ficha.habilidades)
    )
    attrs_pm_vistos = set()
    for c_pm in ficha.classes:
        c_nome = (c_pm.nome or "").strip()
        d_pm = DADOS_CLASSES.get(c_nome, {})
        if not d_pm:
            base_pm = MAPA_SUBCLASSE_PARA_CLASSE.get(c_nome)
            if base_pm:
                d_pm = DADOS_CLASSES.get(base_pm, {})
        attr_pm = d_pm.get("pm_atributo")
        sub_pm = (c_pm.subclasse or "").strip()

        if c_nome == "Arcanista" and sub_pm == "Feiticeiro":
            attr_pm = "car"
        elif c_nome == "Arcanista" and sub_pm in ("Bruxo", "Mago"):
            attr_pm = "int"

        if usa_magia_instintiva and c_nome in ("Arcanista", "Bardo", "Necromante", "Magimarcialista"):
            attr_pm = "sab"
        if usa_cancao_divina and c_nome == "Bardo":
            attr_pm = "sab"

        if attr_pm:
            attr_cod = str(attr_pm).lower()[:3]
            if attr_cod in attrs_pm_vistos:
                continue
            attrs_pm_vistos.add(attr_cod)
            mod_pm = calcular_modificador(
                getattr(ficha.atributos, mapa_attr.get(attr_cod, 'inteligencia'))
            )
            if mod_pm != 0:
                pm_calc.adicionar_bonus(
                    fonte=f"Atributo-chave: {attr_cod.upper()}",
                    categoria="Atributo",
                    valor=mod_pm
                )

    for c in ficha.classes:
        n = c.nivel - 1 if c == c_prim else c.nivel
        if n > 0:
            d = DADOS_CLASSES.get(c.nome or "", {})
            pm_calc.adicionar_bonus(
                fonte=f"Classe: {c.nome} ({n} {'níveis' if n > 1 else 'nível'})",
                categoria="Classe",
                valor=n * d.get("pm_nivel", 5)
            )

    # ═══════════════════════════════════════════
    # 🌟 BÔNUS GLOBAIS POR NÍVEL (Habilidades)
    # ═══════════════════════════════════════════
    nivel_total = sum(c.nivel for c in ficha.classes)
    
    for nome, v in fontes_pv_nivel:
        pv_calc.adicionar_bonus(
            fonte=f"{nome} (+{v} PV/nível)",
            categoria="Poder",
            valor=nivel_total * v
        )
    for nome, v in fontes_pm_nivel:
        pm_calc.adicionar_bonus(
            fonte=f"{nome} (+{v} PM/nível)",
            categoria="Poder",
            valor=nivel_total * v
        )
    impares = (nivel_total + 1) // 2
    for nome, v in fontes_pm_impar:
        pm_calc.adicionar_bonus(
            fonte=f"{nome} (+{v} PM/nível ímpar)",
            categoria="Poder",
            valor=impares * v
        )

    # Bônus fixo de PM inicial (pm_max_ini) e por patamar (Coração Heroico: 1º/5º/11º/17º)
    patamares = 1 + (1 if nivel_total >= 5 else 0) + (1 if nivel_total >= 11 else 0) + (1 if nivel_total >= 17 else 0)
    for hab in ficha.habilidades:
        ef_pm = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            ef_pm.update(hab.escolhas_aplicadas)
        v_ini = ef_pm.get("pm_max_ini", 0)
        if v_ini:
            pm_calc.adicionar_bonus(
                fonte=f"{hab.nome} (+{v_ini} PM)",
                categoria="Poder",
                valor=int(v_ini),
            )
        v_pat = ef_pm.get("pm_por_patamar", 0)
        if v_pat:
            pm_calc.adicionar_bonus(
                fonte=f"{hab.nome} (+{v_pat} PM × {patamares} patamar{'es' if patamares > 1 else ''})",
                categoria="Poder",
                valor=int(v_pat) * patamares,
            )
        v_pv_pat = ef_pm.get("pv_por_patamar", 0)
        if not v_pv_pat and (hab.nome or "") == "Bom de Garfo":
            v_pv_pat = 3
        if v_pv_pat:
            pv_calc.adicionar_bonus(
                fonte=f"{hab.nome} (+{v_pv_pat} PV × {patamares} patamar{'es' if patamares > 1 else ''})",
                categoria="Poder",
                valor=int(v_pv_pat) * patamares,
            )
        v_2nv = ef_pm.get("pm_por_2_niveis", 0) or ef_pm.get("pm_cada_2_niveis", 0)
        if v_2nv and nivel_total >= 2:
            pm_calc.adicionar_bonus(
                fonte=f"{hab.nome} (+{v_2nv} PM/2 níveis)",
                categoria="Poder",
                valor=(nivel_total // 2) * int(v_2nv),
            )

    # Nova Regra: Devoção Ampla (Deuses de Arton, Cap. 1, p. 11)
    # Clérigos e frades do Panteão, druidas de Arton e paladinos do bem recebem +2 PM por patamar.
    _deus_norm = (ficha.cabecalho.deus or "").strip().lower()
    _nomes_classes = {(c.nome or "").strip() for c in ficha.classes}
    _devocao_ampla_auto = (
        (_deus_norm in {"panteão", "panteao"} and bool(_nomes_classes & {"Clérigo", "Frade"}))
        or (_deus_norm == "arton" and "Druida" in _nomes_classes)
        or (_deus_norm in {"bem", "o bem"} and "Paladino" in _nomes_classes)
    )
    if _devocao_ampla_auto or "devocao_ampla" in (getattr(ficha, "regras_opcionais_ativas", None) or []):
        pm_calc.adicionar_bonus(
            fonte=f"Devoção Ampla (+2 PM × {patamares} patamar{'es' if patamares > 1 else ''})",
            categoria="Devoção",
            valor=2 * patamares,
        )

    # Guia de Deuses Menores (p. 4): devotos de classes divinas recebem 1 poder
    # concedido e, no lugar do 2º poder, PM adicionais = min(nível, 1 + status_divino).
    from ..dados_deuses_menores import DADOS_DEUSES_MENORES
    _deus_nome_pm = (ficha.cabecalho.deus or "").strip()
    _dm_info = DADOS_DEUSES_MENORES.get(_deus_nome_pm)
    if _dm_info and (_nomes_classes & {"Clérigo", "Druida", "Frade", "Paladino"}):
        _st_div = int(_dm_info.get("status_divino") or 1)
        _pm_dm = min(nivel_total, 1 + _st_div)
        if _pm_dm > 0:
            pm_calc.adicionar_bonus(
                fonte=f"Devoção a Deus Menor ({_deus_nome_pm}, Status {_st_div})",
                categoria="Devoção",
                valor=_pm_dm,
            )

    # Armadura de folhas (Heróis de Arton): +2 PM se treinado em Sobrevivência
    per_sobrev = ficha.pericias.get("Sobrevivência")
    if per_sobrev and per_sobrev.treino and any(
        it.equipado and (it.nome or "").strip().lower() == "armadura de folhas"
        for it in ficha.inventario.equipamentos
    ):
        pm_calc.adicionar_bonus(
            fonte="Armadura de folhas (+2 PM)",
            categoria="Equipamento",
            valor=2,
        )

    # Sandálias (Deuses de Arton, Tabela 1-3): +1 PM quando vestidas
    if any(
        it.equipado and (it.nome or "").strip().lower() == "sandálias"
        for it in ficha.inventario.equipamentos
    ):
        pm_calc.adicionar_bonus(
            fonte="Sandálias (+1 PM)",
            categoria="Equipamento",
            valor=1,
        )

    # Totem Espiritual (T20 p.42): soma SAB no total de PM
    mapa_attr_pm = {
        "for": "forca", "des": "destreza", "con": "constituicao",
        "int": "inteligencia", "sab": "sabedoria", "car": "carisma"
    }
    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        attr_pm = efeitos.get("pm_soma_atributo")
        if attr_pm:
            full = mapa_attr_pm.get(str(attr_pm).lower()[:3], str(attr_pm))
            val = getattr(ficha.atributos, full, 0)
            if val != 0:
                pm_calc.adicionar_bonus(
                    fonte=f"Poder: {hab.nome} (PM)",
                    categoria="Poder",
                    valor=val
                )

        # Sarado (Lutador, T20 p.77): soma Força no total de PV
        attr_pv = efeitos.get("pv_soma_atributo")
        if attr_pv:
            full = mapa_attr_pm.get(str(attr_pv).lower()[:3], str(attr_pv))
            val = getattr(ficha.atributos, full, 0)
            if val != 0:
                pv_calc.adicionar_bonus(
                    fonte=f"Poder: {hab.nome} (PV)",
                    categoria="Poder",
                    valor=val
                )

        # Bravata Audaz (Bucaneiro, T20 p.47): se cumprida, +2 PM por nível de bucaneiro
        pm_bravata = efeitos.get("pm_por_nivel_se_cumprida")
        conds_pm = set(getattr(ficha, "condicoes_ativas", None) or [])
        if pm_bravata and ({"bravata_audaz", "sit:bravata_audaz:cumprida"} & conds_pm):
            nivel_buc = next((int(c.nivel or 0) for c in (ficha.classes or []) if (c.nome or "") == "Bucaneiro"), nivel_total)
            if nivel_buc > 0:
                pm_calc.adicionar_bonus(
                    fonte=f"Poder: {hab.nome} (+{pm_bravata} PM/nível)",
                    categoria="Poder",
                    valor=int(pm_bravata) * nivel_buc
                )

    # Virtudes Paladinescas (Paladino, T20 p.83): +1 / +3 / +6 / +10 / +15 PM para 1..5 Virtudes
    virtudes_unicas = {
        (h.nome or "").strip()
        for h in ficha.habilidades
        if (h.efeitos or {}).get("virtude_paladinesca")
        or (h.efeitos or {}).get("pm_bonus_virtude")
        or (h.nome or "").startswith("Virtude Paladinesca:")
        or (h.nome or "").startswith("Virtude:")
    }
    qtd_virtudes = min(5, len(virtudes_unicas))
    if qtd_virtudes > 0:
        bonus_virtudes = qtd_virtudes * (qtd_virtudes + 1) // 2
        pm_calc.adicionar_bonus(
            fonte=f"Virtudes Paladinescas ({qtd_virtudes})",
            categoria="Poder",
            valor=bonus_virtudes
        )

    # Situacionais de PM por patamar (ex.: Nobre Zakharoviano +2 PM/patamar)
    from .situacionais import somar_alvo as _somar_sit_pm_pat
    patamar = 1 if nivel_total <= 4 else (2 if nivel_total <= 10 else (3 if nivel_total <= 16 else 4))
    for fonte_sit, v_pat in _somar_sit_pm_pat(ficha, "pm_por_patamar"):
        pm_calc.adicionar_bonus(fonte=fonte_sit, categoria="Situacional", valor=int(v_pat) * patamar)

    # Chapéu arcano (T20 JdA p.159): +1 PM se possuir Caminho do Arcanista
    equipados_low = {
        (it.nome or "").strip().lower()
        for it in (getattr(ficha.inventario, "equipamentos", None) or [])
        if it.equipado
    }
    tem_caminho_arc = any((c.nome or "") == "Arcanista" for c in (ficha.classes or [])) or any(
        (h.nome or "") == "Caminho do Arcanista" for h in (ficha.habilidades or [])
    )
    if tem_caminho_arc and "chapéu arcano" in equipados_low:
        pm_calc.adicionar_bonus(
            fonte="Item: Chapéu arcano",
            categoria="Item",
            valor=1,
        )
    # Acessórios mágicos de PV/PM (T20 JdA p.342 + Ameaças de Arton p.402-403)
    if "anel da vitalidade" in equipados_low:
        pv_calc.adicionar_bonus(fonte="Item Mágico: Anel da vitalidade", categoria="Item", valor=10)
    if "anel da energia" in equipados_low:
        pm_calc.adicionar_bonus(fonte="Item Mágico: Anel da energia", categoria="Item", valor=5)
    if "fragmento de filactério" in equipados_low:
        pm_calc.adicionar_bonus(fonte="Item Mágico: Fragmento de filactério", categoria="Item", valor=20)
    if "amuleto do abutre" in equipados_low:
        pm_calc.adicionar_bonus(fonte="Artefato: Amuleto do Abutre", categoria="Item", valor=50)

    if "vampiro_dieta_espirito" in (getattr(ficha, "condicoes_ativas", None) or []):
        pm_calc.adicionar_bonus(
            fonte=f"Dieta de Sangue (Espírito, +{2 * patamar} PM)",
            categoria="Condição",
            valor=2 * patamar,
        )

    ficha.status.pm_calc = pm_calc
    ficha.status.pv_calc = pv_calc
    ficha.status.pv.maximo = pv_calc.total
    ficha.status.pm.maximo = pm_calc.total

    for stat in [ficha.status.pv, ficha.status.pm]:
        if stat.atual == 0 or stat.atual > stat.maximo:
            stat.atual = stat.maximo


def calcular_defesa_e_deslocamento(ficha: Personagem):
    logger.info("--- [5] Defesa/Deslocamento Detalhada ---")
    mod_des = calcular_modificador(ficha.atributos.destreza)

    # ═══════════════════════════════════════════
    # 🛡️ DEFESA - PILHA DE MODIFICADORES
    # ═══════════════════════════════════════════
    defesa_calc = StatCalculado(base=10, total=10)

    # Destreza (só se não usar armadura pesada)
    usa_pesada = any(
        item.equipado and 
        (catalogo_do_item(item.nome) or {}).get("tipo_armadura") == "Pesada"
        for item in ficha.inventario.equipamentos
    )
    usa_qualquer_armadura = any(
        item.equipado and
        (catalogo_do_item(item.nome) or {}).get("tipo_armadura") in ("Leve", "Pesada")
        for item in ficha.inventario.equipamentos
    )
    condicoes_ativas = getattr(ficha, "condicoes_ativas", None) or []
    tem_liberdade_mov = (not usa_pesada) and ("imovel" not in condicoes_ativas)
    nivel_total = int(ficha.cabecalho.nivel_total or 1)

    if mod_des != 0 and not usa_pesada:
        defesa_calc.adicionar_bonus(
            fonte="Destreza",
            categoria="Atributo",
            valor=mod_des
        )
    
    # Armadura vestida e escudo empunhado (respeitando Avariado / Destruído — Ameaças de Arton p. 375)
    for item in ficha.inventario.equipamentos:
        if not item.equipado:
            continue
        cond_item = (getattr(item, "condicao", None) or "").strip()
        if cond_item == "Destruído":
            continue
        cat = catalogo_do_item(item.nome)
        if not cat:
            continue
        tipo_arm = cat.get("tipo_armadura")
        mels_it = set(getattr(item, "melhorias", None) or [])
        mat_it = (getattr(item, "material_especial", None) or "").strip()
        encs_it = set(getattr(item, "encantos", None) or [])
        if tipo_arm in ["Leve", "Pesada", "Escudo"]:
            bonus_def = cat.get("bonus_defesa", 0)
            if bonus_def > 0:
                defesa_calc.adicionar_bonus(
                    fonte=f"Equipamento: {item.nome}",
                    categoria="Equipamento",
                    valor=bonus_def
                )
            if "Reforçada" in mels_it:
                defesa_calc.adicionar_bonus(
                    fonte=f"Melhoria Reforçada ({item.nome})",
                    categoria="Equipamento",
                    valor=1,
                )
            if "Guardião" in encs_it:
                defesa_calc.adicionar_bonus(
                    fonte=f"Encanto Guardião ({item.nome})",
                    categoria="Equipamento",
                    valor=4,
                )
            elif "Defensor" in encs_it:
                defesa_calc.adicionar_bonus(
                    fonte=f"Encanto Defensor ({item.nome})",
                    categoria="Equipamento",
                    valor=2,
                )
            if tipo_arm == "Pesada" and mod_des > 0:
                if mat_it == "Mitral":
                    defesa_calc.adicionar_bonus(
                        fonte=f"Material Mitral ({item.nome})",
                        categoria="Equipamento",
                        valor=min(mod_des, 2),
                    )
                elif "Delicada" in mels_it:
                    defesa_calc.adicionar_bonus(
                        fonte=f"Melhoria Delicada ({item.nome})",
                        categoria="Equipamento",
                        valor=1,
                    )
            if cond_item == "Avariado":
                defesa_calc.adicionar_bonus(
                    fonte=f"Avariado: {item.nome}",
                    categoria="Condição de Item",
                    valor=-5
                )
        if "Defensora" in encs_it:
            defesa_calc.adicionar_bonus(
                fonte=f"Encanto Defensora ({item.nome})",
                categoria="Equipamento",
                valor=2,
            )
        if "Guarda" in mels_it:
            defesa_calc.adicionar_bonus(
                fonte=f"Melhoria Guarda ({item.nome})",
                categoria="Equipamento",
                valor=1,
            )
        if "Vigilante" in mels_it and cat.get("subcategoria") == "Esotérico":
            defesa_calc.adicionar_bonus(
                fonte=f"Melhoria Vigilante ({item.nome})",
                categoria="Equipamento",
                valor=2,
            )

    qtd_tormenta = sum(
        1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)

    # Pele de Aço substitui Pele de Ferro (T20 p.42)
    tem_pele_aco = any(
        (h.nome == "Pele de Aço") for h in ficha.habilidades
    )

    mapa_attr_def = {
        "for": "forca", "des": "destreza", "con": "constituicao",
        "int": "inteligencia", "sab": "sabedoria", "car": "carisma",
    }

    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        exige_lib = bool(efeitos.get("exige_liberdade_movimento"))

        val_fixo = efeitos.get("defesa_bonus", 0)
        if val_fixo != 0:
            # Pele de Ferro/Aço so valem sem armadura pesada (T20 p.42)
            aplicar_defesa = True
            if hab.nome == "Pele de Ferro" and (usa_pesada or tem_pele_aco):
                aplicar_defesa = False
            elif hab.nome == "Pele de Aço" and usa_pesada:
                aplicar_defesa = False
            elif exige_lib and not tem_liberdade_mov:
                aplicar_defesa = False

            if aplicar_defesa:
                val_final = int(val_fixo)
                escala = efeitos.get("escala_nivel")
                if isinstance(escala, dict) and escala.get("cada"):
                    inicio = int(escala.get("inicio", 1) or 1)
                    cada = int(escala.get("cada", 0) or 0)
                    passo = int(escala.get("bonus", 1) or 1)
                    classe_esc = escala.get("classe")
                    nivel_ref = nivel_total
                    if classe_esc:
                        nivel_ref = next(
                            (int(c.nivel or 0) for c in (ficha.classes or []) if (c.nome or "") == classe_esc),
                            nivel_total,
                        )
                    if nivel_ref >= inicio and cada > 0:
                        val_final = int(val_fixo) + ((nivel_ref - inicio) // cada) * passo
                defesa_calc.adicionar_bonus(
                    fonte=f"Poder: {hab.nome}",
                    categoria="Poder",
                    valor=val_final
                )

        # Soma de atributo na Defesa (Insolência, Casca Grossa, Braços Calejados)
        dsa = efeitos.get("defesa_soma_atributo")
        if dsa:
            if isinstance(dsa, dict):
                attr_cod = str(dsa.get("atributo", "")).lower()[:3]
                limite_nivel = bool(dsa.get("limite_por_nivel"))
                exige_lib_dsa = bool(dsa.get("exige_liberdade_movimento", exige_lib))
                sem_armadura = bool(dsa.get("sem_armadura"))
                sem_pesada = bool(dsa.get("sem_armadura_pesada"))
            else:
                attr_cod = str(dsa).lower()[:3]
                limite_nivel = False
                exige_lib_dsa = exige_lib
                sem_armadura = False
                sem_pesada = False
            bloqueado = (
                (exige_lib_dsa and not tem_liberdade_mov)
                or (sem_armadura and usa_qualquer_armadura)
                or (sem_pesada and usa_pesada)
            )
            if not bloqueado:
                campo = mapa_attr_def.get(attr_cod)
                if campo:
                    mod_val = calcular_modificador(getattr(ficha.atributos, campo, 0))
                    if limite_nivel:
                        mod_val = min(mod_val, nivel_total)
                    if mod_val > 0:
                        defesa_calc.adicionar_bonus(
                            fonte=f"Poder: {hab.nome}",
                            categoria="Poder",
                            valor=mod_val
                        )

        # Casca Grossa (Lutador, T20 p.77): +1 Defesa no 7º e a cada 4 níveis (sem armadura pesada)
        cg_esc = efeitos.get("casca_grossa_escala")
        if isinstance(cg_esc, dict) and not usa_pesada:
            inicio = int(cg_esc.get("inicio", 7) or 7)
            cada = int(cg_esc.get("cada", 4) or 4)
            passo = int(cg_esc.get("bonus", 1) or 1)
            nivel_lut = next(
                (int(c.nivel or 0) for c in (ficha.classes or []) if (c.nome or "") == "Lutador"),
                nivel_total,
            )
            if nivel_lut >= inicio and cada > 0:
                val_cg = passo + ((nivel_lut - inicio) // cada) * passo
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Casca Grossa (escala)",
                    categoria="Poder",
                    valor=val_cg
                )

        # En Garde (Bucaneiro, T20 p.48): +2 Defesa quando postura ativa
        if (hab.nome or "") == "En Garde" and "en_garde" in condicoes_ativas:
            defesa_calc.adicionar_bonus(
                fonte="Poder: En Garde",
                categoria="Poder",
                valor=2
            )

        # Conforto do Aço (Heróis de Arton): +2 Defesa usando armadura pesada
        if usa_pesada and efeitos.get("defesa_bonus_armadura_pesada"):
            defesa_calc.adicionar_bonus(
                fonte=f"Poder: {hab.nome}",
                categoria="Poder",
                valor=int(efeitos["defesa_bonus_armadura_pesada"]),
            )

        # Explorador (Caçador, T20 p.51): +Sab (mínimo +1) na Defesa no terreno escolhido
        if efeitos.get("explorador_terreno") and ({"terreno_explorador", "sit:explorador:terreno"} & set(condicoes_ativas)):
            mod_sab = max(1, calcular_modificador(ficha.atributos.sabedoria))
            defesa_calc.adicionar_bonus(
                fonte="Poder: Explorador (terreno)",
                categoria="Poder",
                valor=mod_sab
            )

        # Escaramuça / Escaramuça Superior (Caçador, T20 p.50): +2/+5 Defesa (sem armadura pesada)
        if "escaramuca" in condicoes_ativas and not usa_pesada:
            if efeitos.get("escaramuca_superior"):
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Escaramuça Superior",
                    categoria="Poder",
                    valor=5
                )
            elif efeitos.get("escaramuca") and not any(
                (h.efeitos or {}).get("escaramuca_superior") or (h.nome or "") == "Escaramuça Superior"
                for h in ficha.habilidades
            ):
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Escaramuça",
                    categoria="Poder",
                    valor=2
                )

        # Escudeiro (Cavaleiro, T20 p.54): sua armadura concede +1 na Defesa
        def_arm = efeitos.get("defesa_bonus_armadura", 0)
        if def_arm:
            usa_armadura = any(
                it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") in ("Leve", "Pesada")
                for it in ficha.inventario.equipamentos
            )
            if usa_armadura:
                defesa_calc.adicionar_bonus(
                    fonte=f"Poder: {hab.nome} (armadura)",
                    categoria="Poder",
                    valor=int(def_arm)
                )

        # Postura de Combate: Torre Inabalável (Cavaleiro, T20 p.54): soma Con na Defesa
        if (hab.nome or "") == "Postura de Combate: Torre Inabalável" and "torre_inabalavel" in condicoes_ativas:
            mod_con = calcular_modificador(ficha.atributos.constituicao)
            if mod_con > 0:
                defesa_calc.adicionar_bonus(
                    fonte="Postura: Torre Inabalável",
                    categoria="Poder",
                    valor=mod_con
                )

        # Postura de Combate: Muralha Intransponível (Cavaleiro, T20 p.54): +1 Defesa com escudo
        if (hab.nome or "") == "Postura de Combate: Muralha Intransponível" and "muralha_intransponivel" in condicoes_ativas:
            usa_escudo = any(
                it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") == "Escudo"
                for it in ficha.inventario.equipamentos
            )
            if usa_escudo:
                defesa_calc.adicionar_bonus(
                    fonte="Postura: Muralha Intransponível",
                    categoria="Poder",
                    valor=1
                )

        # Missa: Escudo Divino (Clérigo, T20 p.58): +1 Defesa (dobra com Mestre Celebrante)
        if (hab.nome or "") == "Missa: Escudo Divino" and "missa_escudo_divino" in condicoes_ativas:
            mult_missa = 2 if any(
                (h.efeitos or {}).get("mestre_celebrante") or (h.nome or "") == "Mestre Celebrante"
                for h in ficha.habilidades
            ) else 1
            defesa_calc.adicionar_bonus(
                fonte="Missa: Escudo Divino",
                categoria="Poder",
                valor=1 * mult_missa
            )

        # Couraceiro (Inventor, T20 p.69): usando armadura leve, usa Int no lugar de Des se for maior
        if efeitos.get("couraceiro_int_defesa") and not usa_pesada:
            usa_leve = any(
                it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") == "Leve"
                for it in ficha.inventario.equipamentos
            )
            if usa_leve:
                mod_int = calcular_modificador(ficha.atributos.inteligencia)
                if mod_int > mod_des:
                    defesa_calc.adicionar_bonus(
                        fonte="Poder: Couraceiro (Int no lugar de Des)",
                        categoria="Poder",
                        valor=mod_int - mod_des
                    )

        # Blindagem (Inventor, T20 p.69): usando armadura pesada, soma Int na Defesa
        if efeitos.get("blindagem_int_pesada") and usa_pesada:
            mod_int = calcular_modificador(ficha.atributos.inteligencia)
            if mod_int > 0:
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Blindagem (Int)",
                    categoria="Poder",
                    valor=mod_int
                )

        # Autoconfiança (Nobre, T20 p.79): sem armadura pesada, usa Car no lugar de Des se for maior
        if efeitos.get("autoconfianca_car_defesa") and not usa_pesada:
            mod_car = calcular_modificador(ficha.atributos.carisma)
            if mod_car > mod_des:
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Autoconfiança (Car no lugar de Des)",
                    categoria="Poder",
                    valor=mod_car - mod_des
                )

        # Armadura Brilhante (Nobre, T20 p.79): usando armadura pesada, soma Car na Defesa
        if efeitos.get("armadura_brilhante_car_pesada") and usa_pesada:
            mod_car = calcular_modificador(ficha.atributos.carisma)
            if mod_car > 0:
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Armadura Brilhante (Car)",
                    categoria="Poder",
                    valor=mod_car
                )

        # Égide Sagrada (Paladino, T20 p.83): sob condição ativa, soma Car na Defesa (cumulativo)
        if (hab.nome or "") == "Bênção da Justiça" and "egide_sagrada" in condicoes_ativas:
            esc_raw = (hab.escolhas_aplicadas or {}).get("bencao") or (hab.escolhas_aplicadas or {}).get("escolha_bencao")
            _classe_pal = next(
                (c for c in (ficha.classes or []) if (c.nome or "") in ("Paladino", "Santo")),
                ficha.classes[0] if ficha.classes else None,
            )
            esc_bencao = esc_raw if isinstance(esc_raw, str) else (
                _classe_pal.subclasse if _classe_pal else ""
            )
            if str(esc_bencao).strip() != "Montaria Sagrada":
                mod_car = calcular_modificador(ficha.atributos.carisma)
                if mod_car > 0:
                    defesa_calc.adicionar_bonus(
                        fonte="Habilidade: Égide Sagrada (Car)",
                        categoria="Poder",
                        valor=mod_car
                    )

        if "defesa_bonus_tormenta" in efeitos:
            bonus_carapaca = 1 + max(0, qtd_tormenta - 1) // 2
            defesa_calc.adicionar_bonus(
                fonte=f"Poder: {hab.nome} (Tormenta x{qtd_tormenta})",
                categoria="Poder",
                valor=bonus_carapaca
            )

        # Defesa Armada (Heróis de Arton): +2 na Defesa usando arma corpo a corpo de duas mãos
        if efeitos.get("defesa_armada_duas_maos"):
            usa_2m_cac = any(
                it.equipado
                and (catalogo_do_item(it.nome) or {}).get("proposito") == "Corpo a Corpo"
                and (catalogo_do_item(it.nome) or {}).get("empunhadura") == "Duas Mãos"
                for it in ficha.inventario.equipamentos
            )
            if usa_2m_cac:
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Defesa Armada",
                    categoria="Poder",
                    valor=2,
                )

        # Estilo Clássico (Heróis de Arton): +2 na Defesa empunhando espada e escudo
        if efeitos.get("estilo_classico"):
            usa_escudo = any(
                it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") == "Escudo"
                for it in ficha.inventario.equipamentos
            )
            usa_espada = any(
                it.equipado
                and any(tok in (it.nome or "").lower() for tok in ("espada", "espadim", "florete", "rapieira", "cimitarra", "katana", "montante", "gládio", "khopesh"))
                for it in ficha.inventario.equipamentos
            )
            if usa_escudo and usa_espada:
                defesa_calc.adicionar_bonus(
                    fonte="Poder: Estilo Clássico",
                    categoria="Poder",
                    valor=2,
                )

        if hab.nome == "Esquiva" and not efeitos.get("defesa_bonus"):
            defesa_calc.adicionar_bonus(
                fonte="Poder: Esquiva",
                categoria="Poder",
                valor=2
            )

    # Acessórios mágicos de Defesa (T20 JdA p.342–345)
    equipados_def_low = {
        (it.nome or "").strip().lower()
        for it in (getattr(ficha.inventario, "equipamentos", None) or [])
        if it.equipado
    }
    usa_armadura_eq = any(
        it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") in ("Leve", "Pesada")
        for it in (getattr(ficha.inventario, "equipamentos", None) or [])
    )
    # Braceletes de bronze (+4) / ouro (+8): cumulativos com outros itens mágicos, mas não com armaduras
    if not usa_armadura_eq:
        if "braceletes de ouro" in equipados_def_low:
            defesa_calc.adicionar_bonus(fonte="Item Mágico: Braceletes de ouro", categoria="Item", valor=8)
        elif "braceletes de bronze" in equipados_def_low:
            defesa_calc.adicionar_bonus(fonte="Item Mágico: Braceletes de bronze", categoria="Item", valor=4)
    # Outros acessórios de Defesa (não acumulam entre si — usa o maior)
    melhor_def_acess = None
    if "anel da proteção" in equipados_def_low:
        melhor_def_acess = ("Anel da proteção", 2)
    if "colar guardião" in equipados_def_low:
        melhor_def_acess = ("Colar guardião", 5)
    eh_conj_arc = any((c.nome or "") in ("Arcanista", "Bardo") for c in (ficha.classes or []))
    if eh_conj_arc and "robe do arquimago" in equipados_def_low:
        val_robe = 5 + max(1, int(ficha.combate.circulo_maximo or 1))
        if melhor_def_acess is None or val_robe > melhor_def_acess[1]:
            melhor_def_acess = ("Robe do arquimago", val_robe)
    if melhor_def_acess:
        defesa_calc.adicionar_bonus(
            fonte=f"Item Mágico: {melhor_def_acess[0]}",
            categoria="Item",
            valor=melhor_def_acess[1],
        )

    # Condições oficiais ativas (Apêndice, T20 JdA p.394–395) — não acumulam, aplica a mais severa
    if condicoes_ativas:
        from .condicoes import calcular_efeitos_condicoes
        ef_cond = calcular_efeitos_condicoes(condicoes_ativas)
        if ef_cond["defesa"]:
            defesa_calc.adicionar_bonus(
                fonte=f"Condições ({', '.join(ef_cond['condicoes_efetivas'])})",
                categoria="Condição",
                valor=ef_cond["defesa"],
            )

    # Regra Opcional: Defesa Épica (Heróis de Arton, p. 297): +1 Defesa por nível par
    if "defesa_epica" in (getattr(ficha, "regras_opcionais_ativas", None) or []):
        bonus_epica = nivel_total // 2
        if bonus_epica > 0:
            defesa_calc.adicionar_bonus(
                fonte=f"Defesa Épica (+{bonus_epica})",
                categoria="Regra Opcional",
                valor=bonus_epica,
            )

    # Buffs ativos
    if hasattr(ficha.status, 'buffs'):
        for b in ficha.status.buffs:
            if b.atributo.lower() == "defesa":
                defesa_calc.adicionar_bonus(
                    fonte=f"Buff: {b.origem}",
                    categoria="Magia",
                    valor=b.valor
                )

    # Modificadores situacionais ativos (toggles / automáticos por equipamento)
    from .situacionais import somar_alvo as _somar_sit
    for fonte_sit, val_sit in _somar_sit(ficha, "defesa"):
        defesa_calc.adicionar_bonus(
            fonte=f"Situacional: {fonte_sit}",
            categoria="Situacional",
            valor=val_sit,
        )

    # ═══════════════════════════════════════════
    # 🏃 DESLOCAMENTO - PILHA DE MODIFICADORES
    # ═══════════════════════════════════════════
    desl_base = ficha.status.deslocamento  # Valor racial (setado em aplicar_bonus_atributos_raciais)
    deslocamento_calc = StatCalculado(base=desl_base, total=desl_base)
    deslocamento_calc.fontes.append(FonteBonus(
        fonte="Deslocamento Racial", categoria="Racial", valor=desl_base
    ))

    desl = desl_base
    if "botas velozes" in equipados_def_low:
        desl += 3
        deslocamento_calc.adicionar_bonus(
            fonte="Item Mágico: Botas velozes",
            categoria="Item",
            valor=3,
        )
    # 1ª passada: sobrescritas de deslocamento base (ex.: Tamanho do Duende, Pernas Caprinas)
    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        if "deslocamento" in efeitos:
            novo_val = int(efeitos["deslocamento"])
            desl = novo_val  # Sobrescrita
            deslocamento_calc.fontes.append(FonteBonus(
                fonte=f"Poder: {hab.nome}", categoria="Poder",
                valor=novo_val, descricao="Define o deslocamento"
            ))
            deslocamento_calc.total = novo_val
    # 2ª passada: bônus aditivos de deslocamento (ex.: Voo do Duende +3m, Indolente -3m)
    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        if "deslocamento_bonus" in efeitos:
            bonus_desl = int(efeitos["deslocamento_bonus"])
            desl += bonus_desl
            deslocamento_calc.adicionar_bonus(
                fonte=f"Poder: {hab.nome}",
                categoria="Poder",
                valor=bonus_desl
            )

    # Posturas de Cavaleiro que alteram deslocamento
    if "torre_inabalavel" in condicoes_ativas and any(
        (h.nome or "") == "Postura de Combate: Torre Inabalável" for h in ficha.habilidades
    ):
        desl = 0
        deslocamento_calc.total = 0
    elif "muralha_intransponivel" in condicoes_ativas and any(
        (h.nome or "") == "Postura de Combate: Muralha Intransponível" for h in ficha.habilidades
    ):
        desl = 3
        deslocamento_calc.total = 3

    # Licantropia — Forma de Lobo (Bestiário p. 111): deslocamento se torna 15m
    if "licantropia_lupina" in condicoes_ativas:
        desl = 15.0
        deslocamento_calc.fontes.append(FonteBonus(
            fonte="Licantropia (Forma de Lobo)",
            categoria="Condição",
            valor=15,
            descricao="Deslocamento se torna 15m",
        ))
        deslocamento_calc.total = 15

    # Forma de Morcego (Vampiro, Bestiário p. 161): deslocamento se torna 3m (voo 12m)
    if "sit:forma_de_morcego:forma_morcego" in condicoes_ativas:
        desl = 3.0
        deslocamento_calc.fontes.append(FonteBonus(
            fonte="Forma de Morcego (Voo 12m)",
            categoria="Poder",
            valor=3,
            descricao="Deslocamento terrestre 3m e voo 12m",
        ))
        deslocamento_calc.total = 3

    # Fuga Formidável (Ladino, T20 p.73): +3m deslocamento sob condição ativa
    if "fuga_formidavel" in condicoes_ativas and any(
        (h.efeitos or {}).get("fuga_formidavel") or (h.nome or "") == "Fuga Formidável"
        for h in ficha.habilidades
    ):
        desl += 3
        deslocamento_calc.adicionar_bonus(
            fonte="Poder: Fuga Formidável", categoria="Poder", valor=3
        )

    # Armadura pesada vestida: -3m deslocamento (respeita imunidade, Armadura de quitina e Mitral)
    usa_pesada_com_pen_mov = any(
        item.equipado
        and (getattr(item, "condicao", None) or "").strip() != "Destruído"
        and (catalogo_do_item(item.nome) or {}).get("tipo_armadura") == "Pesada"
        and not (catalogo_do_item(item.nome) or {}).get("sem_penalidade_deslocamento")
        and (getattr(item, "material_especial", None) or "").strip() != "Mitral"
        for item in ficha.inventario.equipamentos
    )
    if usa_pesada_com_pen_mov:
        # Verificar imunidade
        tem_imunidade = any(
            "imunidade_penalidade_mov" in (h.efeitos or {})
            for h in ficha.habilidades
        )
        if not tem_imunidade:
            desl = max(0, desl - 3)
            deslocamento_calc.total = desl
            deslocamento_calc.fontes.append(FonteBonus(
                fonte="Armadura Pesada", categoria="Equipamento",
                valor=-3, descricao="Reduz deslocamento em 3m"
            ))
    
    # Sobrecarga: -3m deslocamento (respeita imunidade)
    if ficha.inventario.sobrecargado:
        tem_imunidade = any(
            "imunidade_penalidade_mov" in (h.efeitos or {})
            for h in ficha.habilidades
        )
        if not tem_imunidade:
            desl = max(0, desl - 3)
            deslocamento_calc.total = desl
            deslocamento_calc.fontes.append(FonteBonus(
                fonte="Sobrecarga", categoria="Inventário",
                valor=-3, descricao="Reduz deslocamento em 3m"
            ))
    
    if hasattr(ficha.status, 'buffs'):
        for b in ficha.status.buffs:
            if b.atributo.lower() == "deslocamento":
                desl += b.valor
                deslocamento_calc.adicionar_bonus(
                    fonte=f"Buff: {b.origem}", categoria="Magia", valor=b.valor
                )

    for fonte_sit, val_sit in _somar_sit(ficha, "deslocamento"):
        desl += val_sit
        deslocamento_calc.adicionar_bonus(
            fonte=f"Situacional: {fonte_sit}", categoria="Situacional", valor=val_sit
        )

    # Complicação Vagaroso (condição lento permanente): deslocamento reduzido à metade
    if any((h.efeitos or {}).get("condicao_permanente") == "lento" for h in ficha.habilidades):
        desl_antigo = desl
        desl = max(1.5, round((desl / 2.0) * 2) / 2)
        diff_lento = desl - desl_antigo
        if diff_lento != 0:
            deslocamento_calc.fontes.append(FonteBonus(
                fonte="Complicação: Vagaroso (Lento)",
                categoria="Complicação",
                valor=int(diff_lento),
                descricao="Deslocamento reduzido à metade",
            ))
            deslocamento_calc.total = int(desl)

    # 💾 SALVAR
    ficha.status.deslocamento_calc = deslocamento_calc
    ficha.status.defesa_calc = defesa_calc
    ficha.status.defesa.total = defesa_calc.total
    ficha.status.deslocamento = desl

    # Mantém o dicionário de detalhes antigo (compatibilidade)
    detalhes_defesa = {"Base": 10}
    if mod_des != 0:
        detalhes_defesa["Destreza"] = mod_des
    for fonte in defesa_calc.fontes:
        if fonte.fonte != "Destreza":
            detalhes_defesa[fonte.fonte] = fonte.valor
    try:
        setattr(ficha.status.defesa, "detalhes", detalhes_defesa)
    except AttributeError:
        pass
    # ═══════════════════════════════════════════
    # 💾 SALVAR NA FICHA
    # ═══════════════════════════════════════════
    ficha.status.defesa_calc = defesa_calc
    
    # Sincroniza com campos antigos (compatibilidade frontend)
    ficha.status.defesa.total = defesa_calc.total
    ficha.status.deslocamento = desl

    # Mantém o dicionário de detalhes antigo para não quebrar nada
    detalhes_defesa = {"Base": 10}
    if mod_des != 0:
        detalhes_defesa["Destreza"] = mod_des
    for fonte in defesa_calc.fontes:
        if fonte.fonte not in ["Destreza"]:
            detalhes_defesa[fonte.fonte] = fonte.valor
    try:
        setattr(ficha.status.defesa, "detalhes", detalhes_defesa)
    except AttributeError:
        pass


def calcular_furia(ficha: Personagem) -> Optional[Dict[str, int]]:
    """Calcula o bônus/custo ativo de Fúria do Bárbaro.

    Livro (T20 p.41):
        Fúria (1º): 2 PM para +2 ataque/dano corpo a corpo.
        A cada 5 níveis, pode gastar +1 PM para aumentar o bônus em +1.
        Fúria Titânica (20º): o bônus é dobrado.

    Retorna None se o personagem não tem a habilidade Fúria.
    """
    furia = next(
        (h for h in ficha.habilidades if (h.nome or "") == "Fúria"), None)
    if furia is None:
        return None
    efeitos = furia.efeitos or {}
    ativavel = efeitos.get("acao_ativavel") or efeitos.get("habilidade_ativavel")
    if not isinstance(ativavel, dict):
        return None

    bonus_base = int(ativavel.get("ataque_bonus", 0) or 0)
    custo_base = int(ativavel.get("custo_pm", 0) or 0)
    escala = ativavel.get("escala_nivel") or {}
    cada = int(escala.get("cada", 0) or 0)
    passo = int(escala.get("bonus", 0) or 0)

    # Nível de classe do Bárbaro (habilidade é de classe, suporta multiclasse)
    nivel_classe = 1
    _classe_barb = next(
        (c for c in (ficha.classes or []) if (c.nome or "") in ("Bárbaro", "Machado de Pedra")),
        None,
    )
    if _classe_barb:
        nivel_classe = int(_classe_barb.nivel or 1)

    if cada > 0 and nivel_classe >= 1:
        passos = (nivel_classe - 1) // cada
        bonus = bonus_base + passos * passo
        custo = custo_base + passos * passo
    else:
        bonus = bonus_base
        custo = custo_base

    # Fúria Titânica (20º): dobra o bônus
    if any((h.nome or "") == "Fúria Titânica" for h in ficha.habilidades):
        bonus *= 2

    aplica_arremesso = any(
        (h.efeitos or {}).get("furia_arremesso") or (h.nome or "") == "Fúria da Savana"
        for h in ficha.habilidades
    )

    return {"bonus": bonus, "custo": custo, "aplica_arremesso": aplica_arremesso}


def calcular_inspiracao(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula os parâmetros ativos de Inspiração do Bardo (T20 JdA, p. 43-44).

    Regras oficiais:
        - Nível 1: ação padrão, 2 PM, alcance curto, cena, +1 em testes de perícia.
        - A cada 4 níveis (5º, 9º, 13º, 17º): +2 PM para +1 bônus (+1..+5, 2..10 PM).
        - Inspiração Marcial: aplica o bônus também em rolagens de dano.
        - Arte Mágica: sob Inspiração, CD das habilidades de bardo +2.
        - Artista Completo (20º): ação livre; sob Inspiração, habilidades de bardo
          (incluindo magias) custam metade dos PM (após aprimoramentos e reduções).
        - Golpe Elemental: sob Inspiração, 1 PM (+1 PM a cada 4 níveis) para +1d6/PM.

    Retorna None se o personagem não possui a habilidade Inspiração.
    """
    insp = next(
        (h for h in ficha.habilidades if (h.nome or "") == "Inspiração"), None
    )
    if insp is None:
        return None
    efeitos = insp.efeitos or {}
    ativavel = efeitos.get("acao_ativavel") or efeitos.get("habilidade_ativavel")
    if not isinstance(ativavel, dict):
        return None

    bonus_base = int(ativavel.get("bonus_pericias_aliados", 1) or 1)
    custo_base = int(ativavel.get("custo_pm", 2) or 2)
    escala = ativavel.get("escala_nivel") or {}
    if isinstance(escala, dict):
        cada = int(escala.get("cada", 4) or 4)
        passo_bonus = int(escala.get("bonus", 1) or 1)
        passo_custo = int(escala.get("custo_pm_extra", 2) or 2)
    else:
        cada = int(escala or 4)
        passo_bonus = 1
        passo_custo = 2

    # Nível de classe do Bardo (suporta multiclasse)
    nivel_classe = 1
    for c in ficha.classes or []:
        if (c.nome or "") == "Bardo":
            nivel_classe = int(c.nivel or 1)
            break

    passos = (nivel_classe - 1) // cada if cada > 0 and nivel_classe >= 1 else 0
    bonus = bonus_base + passos * passo_bonus
    custo = custo_base + passos * passo_custo

    artista_completo = any(
        (h.efeitos or {}).get("artista_completo") or (h.nome or "") == "Artista Completo"
        for h in ficha.habilidades
    )
    aplica_dano = any(
        (h.efeitos or {}).get("inspiracao_aplica_dano") or (h.nome or "") == "Inspiração Marcial"
        for h in ficha.habilidades
    )
    cd_bonus = 0
    for h in ficha.habilidades:
        v = (h.efeitos or {}).get("cd_bardo_inspiracao")
        if v:
            cd_bonus += int(v)
        elif (h.nome or "") == "Arte Mágica":
            cd_bonus += 2

    tem_golpe_elemental = any(
        (h.nome or "") == "Golpe Elemental" for h in ficha.habilidades
    )
    golpe_elemental_max_dados = (1 + (nivel_classe - 1) // 4) if tem_golpe_elemental else 0

    condicoes = getattr(ficha, "condicoes_ativas", None) or []
    ativa = "inspiracao" in condicoes

    return {
        "bonus": bonus,
        "custo": custo,
        "acao": "Livre" if artista_completo else "Padrão",
        "alcance": "Curto",
        "duracao": "Cena",
        "ativa": ativa,
        "aplica_dano": aplica_dano,
        "cd_bonus": cd_bonus,
        "reduz_custo_metade": artista_completo,
        "golpe_elemental_max_dados": golpe_elemental_max_dados,
    }


def calcular_marca_presa(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula os parâmetros de Marca da Presa do Caçador (T20 JdA, p. 49-51).

    Tabela 1-9:
        1º-4º: +1d4 (1 PM)
        5º-8º: +1d8 (2 PM)
        9º-12º: +1d12 (3 PM)
        13º-16º: +2d8 (4 PM)
        17º-20º: +2d10 (5 PM)
    """
    marca = next(
        (h for h in ficha.habilidades if (h.nome or "") == "Marca da Presa"), None
    )
    if marca is None:
        return None

    nivel_classe = 1
    for c in ficha.classes or []:
        if (c.nome or "") == "Caçador":
            nivel_classe = int(c.nivel or 1)
            break

    progressao = ["1d4", "1d8", "1d12", "2d8", "2d10"]
    degrau = min(len(progressao) - 1, max(0, (nivel_classe - 1) // 4))
    dado = progressao[degrau]
    custo_max = degrau + 1

    mestre = any(
        (h.efeitos or {}).get("mestre_cacador") or (h.nome or "") == "Mestre Caçador"
        for h in ficha.habilidades
    )
    olho_falcao = any(
        (h.efeitos or {}).get("marca_presa_alcance") == "Longo" or (h.nome or "") == "Olho do Falcão"
        for h in ficha.habilidades
    )
    tem_espreitar = any(
        (h.efeitos or {}).get("espreitar_marca_presa") or (h.nome or "") == "Espreitar"
        for h in ficha.habilidades
    )
    ponto_fraco_margem = 2 if any(
        (h.efeitos or {}).get("ponto_fraco_margem") or (h.nome or "") == "Ponto Fraco"
        for h in ficha.habilidades
    ) else 0

    return {
        "dado": dado,
        "custo_base": 1,
        "custo_max": custo_max,
        "acao": "Livre" if mestre else "Movimento",
        "alcance": "Longo" if olho_falcao else "Curto",
        "duracao": "Cena",
        "espreitar_bonus_max": custo_max if tem_espreitar else 0,
        "ponto_fraco_margem": ponto_fraco_margem,
        "mestre_cacador": mestre,
    }


def calcular_cavaleiro(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros de Baluarte, Duelo, Armadura da Honra e Estandarte (T20 JdA p.52-55)."""
    baluarte_hab = next(
        (h for h in ficha.habilidades if (h.nome or "") == "Baluarte"), None
    )
    if baluarte_hab is None:
        return None

    nivel_classe = 1
    for c in ficha.classes or []:
        if (c.nome or "") == "Cavaleiro":
            nivel_classe = int(c.nivel or 1)
            break

    # Baluarte: +2 (1º), +4 (5º), +6 (9º), +8 (13º), +10 (17º); custo 1..5 PM
    passos_bal = min(4, max(0, (nivel_classe - 1) // 4))
    baluarte = {
        "bonus": 2 + passos_bal * 2,
        "custo": 1 + passos_bal,
        "aliados_adjacentes": nivel_classe >= 7,
        "aliados_alcance_curto": nivel_classe >= 15,
    }

    # Duelo (2º): +2 (2º), +3 (7º), +4 (12º), +5 (17º); custo 2..5 PM
    duelo = None
    if any((h.nome or "") == "Duelo" for h in ficha.habilidades) and nivel_classe >= 2:
        passos_duelo = min(3, max(0, (nivel_classe - 2) // 5))
        duelo = {
            "bonus": 2 + passos_duelo,
            "custo": 2 + passos_duelo,
        }

    mod_car = calcular_modificador(ficha.atributos.carisma)
    nivel_total = int(ficha.cabecalho.nivel_total or 1)
    armadura_honra = (
        max(0, nivel_total + mod_car)
        if any((h.efeitos or {}).get("armadura_honra_pv_temp") or (h.nome or "") == "Armadura da Honra" for h in ficha.habilidades)
        else 0
    )
    estandarte = (
        max(1, mod_car)
        if any((h.efeitos or {}).get("estandarte_pm_temp") or (h.nome or "") == "Estandarte" for h in ficha.habilidades)
        else 0
    )

    return {
        "baluarte": baluarte,
        "duelo": duelo,
        "armadura_honra_pv_temp": armadura_honra,
        "estandarte_pm_temp": estandarte,
    }


def calcular_clerigo(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros de Missas, Mestre Celebrante e Canalizar Energia do Clérigo (T20 JdA p.56-58)."""
    eh_clerigo = any((c.nome or "") == "Clérigo" for c in (ficha.classes or []))
    if not eh_clerigo:
        return None

    mod_sab = calcular_modificador(ficha.atributos.sabedoria)
    nivel_total = int(ficha.cabecalho.nivel_total or 1)
    mestre_cel = any(
        (h.efeitos or {}).get("mestre_celebrante") or (h.nome or "") == "Mestre Celebrante"
        for h in ficha.habilidades
    )
    mult_benef = 2 if mestre_cel else 1
    mult_pessoas = 10 if mestre_cel else 1

    tem_canalizar = any(
        "Canalizar Energia" in (h.nome or "") for h in ficha.habilidades
    )
    canalizar_amplo = any(
        (h.efeitos or {}).get("canalizar_alcance_medio") or (h.nome or "") == "Canalizar Amplo"
        for h in ficha.habilidades
    )

    return {
        "canalizar_alcance": ("Médio" if canalizar_amplo else "Curto") if tem_canalizar else None,
        "missa_pessoas": max(1, 1 + mod_sab) * mult_pessoas,
        "missa_multiplicador": mult_benef,
        "missa_bencao_pv_temp": max(0, nivel_total + mod_sab) * mult_benef,
        "missa_elevacao_pm_temp": max(0, mod_sab) * mult_benef,
        "missa_escudo_bonus": 1 * mult_benef,
        "missa_chamado_bonus": 1 * mult_benef,
    }


def calcular_ataque_especial(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros de Ataque Especial, Romper Resistências e Campeão (T20 JdA p.64-66).

    Tabela 1-13:
        1º-4º: +4 (1 PM)
        5º-8º: +8 (2 PM)
        9º-12º: +12 (3 PM)
        13º-16º: +16 (4 PM)
        17º-20º: +20 (5 PM)
    """
    ae = next(
        (h for h in ficha.habilidades if (h.nome or "") == "Ataque Especial"), None
    )
    if ae is None:
        return None

    nivel_classe = 1
    for c in ficha.classes or []:
        if (c.nome or "") == "Guerreiro":
            nivel_classe = int(c.nivel or 1)
            break

    passos = min(4, max(0, (nivel_classe - 1) // 4))
    bonus = 4 + passos * 4
    custo = 1 + passos

    romper = any(
        (h.efeitos or {}).get("romper_resistencias_rd") or (h.nome or "") == "Romper Resistências"
        for h in ficha.habilidades
    )
    campeao = any(
        (h.efeitos or {}).get("campeao") or (h.nome or "") == "Campeão"
        for h in ficha.habilidades
    )

    return {
        "bonus": bonus,
        "custo": custo,
        "romper_resistencias": romper,
        "campeao_recupera_metade": campeao,
        "campeao_passo_dano": campeao,
    }


def calcular_inventor(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros do Inventor (T20 JdA p.67-71): melhorias, item mágico, engenhocas e fórmulas."""
    nivel_inv = 0
    for c in ficha.classes or []:
        if (c.nome or "") == "Inventor":
            nivel_inv = int(c.nivel or 0)
            break
    if nivel_inv <= 0:
        return None

    # Fabricar Item Superior: 1 (2º), 2 (5º), 3 (8º), 4 (11º)
    melhorias_max = 0
    for nv_req, qtd in ((2, 1), (5, 2), (8, 3), (11, 4)):
        if nivel_inv >= nv_req:
            melhorias_max = qtd

    # Fabricar Item Mágico: Menor (9º), Médio (13º), Maior (17º)
    item_magico = None
    if nivel_inv >= 17:
        item_magico = "Maior"
    elif nivel_inv >= 13:
        item_magico = "Médio"
    elif nivel_inv >= 9:
        item_magico = "Menor"

    mod_int = calcular_modificador(ficha.atributos.inteligencia)

    # Engenhoqueiro: limite = Int (+3 com Manutenção Eficiente); círculo = 1 (1º), 2 (6º), 3 (10º), 4 (14º), 5 (18º)
    tem_eng = any((h.efeitos or {}).get("fabricar_engenhoca") or (h.nome or "") == "Engenhoqueiro" for h in ficha.habilidades)
    limite_eng = 0
    circulo_eng = 0
    if tem_eng:
        bonus_eng = sum(int((h.efeitos or {}).get("limite_engenhocas_bonus", 0) or 0) for h in ficha.habilidades)
        limite_eng = max(0, mod_int) + bonus_eng
        circulo_eng = 1
        for nv_req, circ in ((6, 2), (10, 3), (14, 4), (18, 5)):
            if nivel_inv >= nv_req:
                circulo_eng = circ

    # Alquimista Iniciado / Mestre Alquimista: fórmulas = 3 + (nivel - 1) + 3 * Conhecimento de Fórmulas
    tem_alq = any((h.efeitos or {}).get("fabricar_pocao") or (h.nome or "") == "Alquimista Iniciado" for h in ficha.habilidades)
    mestre_alq = any((h.efeitos or {}).get("mestre_alquimista") or (h.nome or "") == "Mestre Alquimista" for h in ficha.habilidades)
    circulo_pocao = 0
    formulas_total = 0
    if tem_alq:
        circulo_pocao = 2 if nivel_inv >= 6 else 1
        if mestre_alq:
            for nv_req, circ in ((10, 3), (14, 4), (18, 5)):
                if nivel_inv >= nv_req:
                    circulo_pocao = circ
        extras = sum(int((h.efeitos or {}).get("formulas_adicionais", 0) or 0) for h in ficha.habilidades)
        formulas_total = 3 + max(0, nivel_inv - 1) + extras

    return {
        "melhorias_max": melhorias_max,
        "item_magico": item_magico,
        "limite_engenhocas": limite_eng,
        "circulo_engenhoca": circulo_eng,
        "circulo_pocao": circulo_pocao,
        "formulas_total": formulas_total,
    }


def calcular_ataque_furtivo(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula Ataque Furtivo (1d6..10d6), Assassinar, Especialista e Roubo de Mana (T20 JdA p.72-74)."""
    af = next((h for h in ficha.habilidades if (h.nome or "") == "Ataque Furtivo"), None)
    if af is None:
        return None

    nivel_lad = 1
    for c in ficha.classes or []:
        if (c.nome or "") == "Ladino":
            nivel_lad = int(c.nivel or 1)
            break

    dados = min(10, 1 + max(0, nivel_lad - 1) // 2)
    tem_assassinar = any((h.efeitos or {}).get("assassinar") or (h.nome or "") == "Assassinar" for h in ficha.habilidades)
    tem_roubo = any((h.efeitos or {}).get("roubo_de_mana") or (h.nome or "") == "Roubo de Mana" for h in ficha.habilidades)
    mod_int = calcular_modificador(ficha.atributos.inteligencia)

    return {
        "dados": dados,
        "formula": f"{dados}d6",
        "assassinar_formula": f"{dados * 2}d6" if tem_assassinar else None,
        "especialista_slots": max(1, mod_int),
        "roubo_mana_pm": dados if tem_roubo else 0,
    }


def calcular_briga(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros de Briga do Lutador (T20 JdA p.75-77)."""
    briga = next((h for h in ficha.habilidades if (h.nome or "") == "Briga"), None)
    if briga is None:
        return None

    nivel_lut = 1
    for c in ficha.classes or []:
        if (c.nome or "") == "Lutador":
            nivel_lut = int(c.nivel or 1)
            break

    dono = any((h.efeitos or {}).get("dono_da_rua") or (h.nome or "") == "Dono da Rua" for h in ficha.habilidades)
    if dono:
        dado = "2d10"
    else:
        prog = ["1d6", "1d8", "1d10", "2d6", "2d8"]
        degrau = min(len(prog) - 1, max(0, (nivel_lut - 1) // 4))
        dado = prog[degrau]

    from .situacionais import _subir_passo_dano
    passos_extra_briga = 0
    if any((h.nome or "") == "Corpo Aberrante" or (h.efeitos or {}).get("corpo_aberrante_passos") for h in ficha.habilidades):
        qtd_torm = sum(1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)
        passos_extra_briga += 1 + max(0, qtd_torm - 1) // 4
    if any((h.nome or "") == "Campeão" or (h.efeitos or {}).get("passo_dano_global") for h in ficha.habilidades):
        passos_extra_briga += 1
    if passos_extra_briga:
        dado = _subir_passo_dano(dado, passos_extra_briga)

    margem = 20 - sum(int((h.efeitos or {}).get("desarmado_margem_ameaca", 0) or 0) for h in ficha.habilidades)
    mult = 2 + sum(int((h.efeitos or {}).get("desarmado_multiplicador_critico", 0) or 0) for h in ficha.habilidades)
    trincado = any((h.efeitos or {}).get("desarmado_soma_con_dano") or (h.nome or "") == "Trincado" for h in ficha.habilidades)
    ignora_rd = max(
        [int((h.efeitos or {}).get("desarmado_ignora_rd", 0) or 0) for h in ficha.habilidades] or [0]
    )

    return {
        "dado": dado,
        "margem_ameaca": margem,
        "multiplicador": mult,
        "dano_con_trincado": calcular_modificador(ficha.atributos.constituicao) if trincado else 0,
        "ignora_rd": ignora_rd,
        "dono_da_rua": dono,
    }


def calcular_nobre(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros do Nobre (T20 JdA p.78-80): Palavras Afiadas, Presença Aristocrática, Orgulho e Voz Poderosa."""
    nivel_nob = 0
    for c in ficha.classes or []:
        if (c.nome or "") == "Nobre":
            nivel_nob = int(c.nivel or 0)
            break
    tem_presenca_vampiro = any(
        (h.efeitos or {}).get("concede_presenca_aristocratica")
        for h in (ficha.habilidades or [])
    )
    if nivel_nob <= 0 and not tem_presenca_vampiro:
        return None

    mod_car = calcular_modificador(ficha.atributos.carisma)
    nivel_total = int(ficha.cabecalho.nivel_total or 1)
    voz_pod = any((h.efeitos or {}).get("voz_poderosa_alcance") or (h.nome or "") == "Voz Poderosa" for h in ficha.habilidades)
    grito_tir = any((h.efeitos or {}).get("grito_tiranico") or (h.nome or "") == "Grito Tirânico" for h in ficha.habilidades)
    realeza = any((h.efeitos or {}).get("realeza") or (h.nome or "") == "Realeza" for h in ficha.habilidades)

    # Palavras Afiadas (2º): 2d6 (2º), 4d6 (6º), 6d6 (10º), 8d6 (14º), 10d6 (18º); custo 1..5 PM
    palavras = None
    if nivel_nob >= 2:
        degrau = min(4, max(0, (nivel_nob - 2) // 4))
        dados = 2 + degrau * 2
        tipo_dado = "d8" if grito_tir else "d6"
        palavras = {
            "dados": dados,
            "formula": f"{dados}{tipo_dado}",
            "custo_max": 1 + degrau,
        }

    ja_tem_nobre_presenca = nivel_nob >= 5
    cd_presenca = None
    if ja_tem_nobre_presenca or tem_presenca_vampiro:
        cd_presenca = (
            10
            + (nivel_total // 2)
            + mod_car
            + (5 if (ja_tem_nobre_presenca and realeza) else 0)
            + (2 if (ja_tem_nobre_presenca and tem_presenca_vampiro) else 0)
        )

    out = {
        "palavras_afiadas": palavras,
        "alcance_habilidades": "Médio" if (nivel_nob > 0 and voz_pod) else "Curto",
        "presenca_aristocratica_cd": cd_presenca,
        "orgulho_max_pm": max(0, mod_car) if nivel_nob > 0 else 0,
        "realeza": realeza if nivel_nob > 0 else False,
    }
    if ja_tem_nobre_presenca and tem_presenca_vampiro:
        out["presenca_aristocratica_custo_pm"] = 1
    elif tem_presenca_vampiro:
        out["presenca_aristocratica_custo_pm"] = 2
    return out


def calcular_paladino(ficha: Personagem) -> Optional[Dict[str, Any]]:
    """Calcula parâmetros do Paladino (T20 JdA p.81-84): Golpe Divino, Cura pelas Mãos,
    Aura Sagrada, Bênção da Justiça, Julgamento Divino: Vindicação, Virtudes e Vingador Sagrado."""
    nivel_pal = 0
    subclasse_pal = ""
    for c in ficha.classes or []:
        if (c.nome or "") == "Paladino":
            nivel_pal = int(c.nivel or 0)
            subclasse_pal = (c.subclasse or "").strip()
            break
    if nivel_pal <= 0:
        return None

    mod_car = calcular_modificador(ficha.atributos.carisma)
    nivel_total = int(ficha.cabecalho.nivel_total or 1)
    conds = getattr(ficha, "condicoes_ativas", None) or []

    def _tem(chave_ef: str, nome_hab: str) -> bool:
        return any(
            (h.efeitos or {}).get(chave_ef) or (h.nome or "") == nome_hab
            for h in ficha.habilidades
        )

    arma_sagrada = _tem("arma_sagrada", "Arma Sagrada")
    fulgor_divino = _tem("fulgor_divino", "Fulgor Divino")
    aura_poderosa = _tem("aura_poderosa", "Aura Poderosa")
    aura_cura = _tem("aura_cura", "Aura de Cura")
    aura_ardente = _tem("aura_ardente", "Aura Ardente")
    aura_antimagia = _tem("aura_antimagia", "Aura Antimagia")
    aura_invencibilidade = _tem("aura_invencibilidade", "Aura de Invencibilidade")
    tem_vindicacao = _tem("julgamento_vindicacao", "Julgamento Divino: Vindicação")
    virtude_caridade = _tem("virtude_caridade", "Virtude Paladinesca: Caridade")
    virtude_compaixao = _tem("virtude_compaixao", "Virtude Paladinesca: Compaixão")
    virtude_humildade = _tem("virtude_humildade", "Virtude Paladinesca: Humildade")
    tem_vingador = nivel_pal >= 20 or _tem("vingador_sagrado", "Vingador Sagrado")
    vingador_ativo = tem_vingador and ("vingador_sagrado" in conds)

    # Golpe Divino (1º): +1d8 (1º), +2d8 (5º), +3d8 (9º), +4d8 (13º), +5d8 (17º); 2 PM + 1 PM/degrau
    degrau_gd = min(4, max(0, (nivel_pal - 1) // 4))
    dados_gd_base = 1 + degrau_gd
    dados_gd_total = dados_gd_base + (2 if vingador_ativo else 0)
    tipo_dado_gd = "d12" if arma_sagrada else "d8"
    custo_gd_base = 2
    custo_gd_max = 2 + degrau_gd
    if vingador_ativo:
        custo_gd_base = custo_gd_base // 2
        custo_gd_max = custo_gd_max // 2

    golpe_divino = {
        "dados_base": dados_gd_base,
        "dados_total": dados_gd_total,
        "tipo_dado": tipo_dado_gd,
        "formula": f"+{dados_gd_total}{tipo_dado_gd}",
        "bonus_ataque": mod_car,
        "custo_base_pm": custo_gd_base,
        "custo_max_pm": custo_gd_max,
        "fulgor_divino": fulgor_divino,
    }

    # Cura pelas Mãos (2º): 1d8+1 (2º) até 5d8+5 (18º); Compaixão -> 2d6+1 e alcance Curto
    cura_pelas_maos = None
    if nivel_pal >= 2:
        degrau_cura = min(4, max(0, (nivel_pal - 2) // 4))
        qtd_cura = 1 + degrau_cura
        if virtude_compaixao:
            dado_por_pm = "2d6+1"
            formula_max = f"{qtd_cura * 2}d6+{qtd_cura}"
            alcance_cura = "Curto"
        else:
            dado_por_pm = "1d8+1"
            formula_max = f"{qtd_cura}d8+{qtd_cura}"
            alcance_cura = "Corpo a corpo"
        cura_pelas_maos = {
            "degraus": qtd_cura,
            "dado_por_pm": dado_por_pm,
            "formula_max": formula_max,
            "alcance": alcance_cura,
            "custo_max_pm": qtd_cura,
            "reducao_pm_aliado": 1 if virtude_caridade else 0,
            "remove_condicoes": nivel_pal >= 6,
            "cd_mortos_vivos": 10 + (nivel_total // 2) + mod_car,
        }

    # Aura Sagrada (3º): raio 9m (30m com Aura Poderosa), +Car resistências
    aura_sagrada = None
    if nivel_pal >= 3:
        aura_sagrada = {
            "ativa": "aura_sagrada" in conds,
            "raio_m": 30 if aura_poderosa else 9,
            "bonus_resistencias": mod_car,
            "aura_cura_pv": (5 + mod_car) if aura_cura else None,
            "aura_ardente_dano": (5 + mod_car) if aura_ardente else None,
            "aura_antimagia": aura_antimagia,
            "aura_invencibilidade": aura_invencibilidade,
        }

    # Bênção da Justiça (5º): Égide Sagrada ou Montaria Sagrada
    bencao_justica = None
    if nivel_pal >= 5:
        escolha_bencao = subclasse_pal or None
        for h in ficha.habilidades:
            if (h.nome or "") == "Bênção da Justiça":
                esc = (h.escolhas_aplicadas or {}).get("bencao") or (h.escolhas_aplicadas or {}).get("escolha_bencao")
                if isinstance(esc, str) and esc.strip():
                    escolha_bencao = esc.strip()
                break
        bencao_justica = {
            "escolha": escolha_bencao,
            "egide_bonus_defesa": mod_car if escolha_bencao == "Égide Sagrada" else None,
            "egide_reverter_magia": (nivel_pal >= 11) if escolha_bencao == "Égide Sagrada" else False,
            "montaria_patamar": ("Mestre" if nivel_pal >= 11 else "Veterano") if escolha_bencao == "Montaria Sagrada" else None,
        }

    # Julgamento Divino: Vindicação (2 PM: +1/+1d8; +1 PM a cada 5 níveis)
    vindicacao = None
    if tem_vindicacao:
        degraus_vind = 1 + (nivel_pal // 5)
        vindicacao = {
            "bonus_ataque_max": degraus_vind,
            "bonus_dano_max": f"+{degraus_vind}d8",
            "custo_max_pm": 1 + degraus_vind,
        }

    # Virtudes Paladinescas (1..5 -> +1/+3/+6/+10/+15 PM)
    virtudes_unicas = {
        (h.nome or "").strip()
        for h in ficha.habilidades
        if (h.efeitos or {}).get("virtude_paladinesca")
        or (h.efeitos or {}).get("pm_bonus_virtude")
        or (h.nome or "").startswith("Virtude Paladinesca:")
        or (h.nome or "").startswith("Virtude:")
    }
    qtd_virtudes = min(5, len(virtudes_unicas))
    virtudes = {
        "quantidade": qtd_virtudes,
        "pm_bonus": qtd_virtudes * (qtd_virtudes + 1) // 2,
        "caridade": virtude_caridade,
        "compaixao": virtude_compaixao,
        "humildade_pm_temp": max(0, mod_car) if virtude_humildade else None,
    }

    vingador_sagrado = None
    if tem_vingador:
        vingador_sagrado = {
            "ativo": vingador_ativo,
            "voo_m": 18,
            "rd": 20,
        }

    return {
        "golpe_divino": golpe_divino,
        "cura_pelas_maos": cura_pelas_maos,
        "aura_sagrada": aura_sagrada,
        "bencao_justica": bencao_justica,
        "vindicacao": vindicacao,
        "virtudes": virtudes,
        "vingador_sagrado": vingador_sagrado,
    }


def calcular_descanso(ficha: Personagem) -> Dict[str, Any]:
    """Calcula recuperação de PV e PM por noite de descanso (T20 JdA p.106).

    Condições: Ruim (nível//2, mín 1), Normal (nível), Confortável (2×nível), Luxuosa (3×nível).
    Respeita bônus de categoria (Estoico, Mordomo) e recuperação mínima igual ao nível (Vida Rústica).
    """
    nivel = max(1, int(ficha.cabecalho.nivel_total or 1))
    bonus_cat = 0
    minimo_nivel = False
    relento_confortavel = False

    for h in ficha.habilidades or []:
        ef = h.efeitos or {}
        if ef.get("descanso_categoria_bonus"):
            bonus_cat += int(ef["descanso_categoria_bonus"])
        if ef.get("descanso_categoria_acima"):
            bonus_cat += int(ef["descanso_categoria_acima"])
        if ef.get("recuperacao_minima_nivel") or ef.get("recuperacao_minima"):
            minimo_nivel = True
        if ef.get("descanso_ao_relento_confortavel") or (h.nome or "") == "Descanso Natural":
            relento_confortavel = True

    valores = [max(1, nivel // 2), nivel, nivel * 2, nivel * 3]

    def _rec(idx: int) -> int:
        v = valores[min(3, idx + bonus_cat)]
        return max(nivel, v) if minimo_nivel else v

    ruim_val = _rec(0)
    if relento_confortavel:
        ruim_val = max(ruim_val, _rec(2))

    _mapa_custo_vida = {
        "pobre": "ruim",
        "medio": "normal",
        "médio": "normal",
        "rico": "confortavel",
        "luxuoso": "luxuosa",
    }
    regras_ativas_desc = getattr(ficha, "regras_opcionais_ativas", None) or []
    cond_cv = None
    if "custo_de_vida" in regras_ativas_desc:
        cv_raw = (getattr(ficha, "custo_de_vida_nivel", None) or "").strip().lower()
        cond_cv = _mapa_custo_vida.get(cv_raw)

    return {
        "ruim": ruim_val,
        "normal": _rec(1),
        "confortavel": _rec(2),
        "luxuosa": _rec(3),
        "bonus_categoria": bonus_cat,
        "minimo_nivel": minimo_nivel,
        "condicao_padrao_custo_vida": cond_cv,
    }


def _nivel_inicio_da_habilidade(hab) -> int:
    """Extrai o nível de início de uma habilidade de classe a partir da
    fonte. Ex.: 'Bárbaro (5)' -> 5; 'Bárbaro' -> 1."""
    fonte = hab.fonte or ""
    if "(" in fonte and fonte.endswith(")"):
        try:
            return int(fonte.rsplit("(", 1)[1].rstrip(")"))
        except ValueError:
            pass
    return 1


def calcular_reducoes_dano(ficha: Personagem):
    logger.info("--- [7] Calculando RD e Resistências ---")
    lista_rd = []
    bonus_dano_geral = 0
    rd_armadura_pesada_total = 0
    nivel_total = int(ficha.cabecalho.nivel_total or 1)
    ficha.status.resistencia_magia = 0  # reset idempotente

    usa_pesada_rd = any(
        it.equipado and (catalogo_do_item(it.nome) or {}).get("tipo_armadura") == "Pesada"
        for it in ficha.inventario.equipamentos
    )

    qtd_tormenta = sum(
        1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)
    tem_alma_fornalha = any(
        (h.nome or "") == "Alma da Fornalha" for h in (ficha.habilidades or [])
    )

    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        rmag = efeitos.get("resistencia_magia_bonus", 0)
        if rmag:
            ficha.status.resistencia_magia += int(rmag)

        if "resistencia_rd" in efeitos:
            for t, v in efeitos["resistencia_rd"].items():
                if (hab.nome or "") == "Resiliência Sombria" and t == "geral":
                    lista_rd.append(f"{v}/luz")
                elif tem_alma_fornalha and (hab.nome or "") == "Cria das Chamas" and t == "fogo":
                    continue
                else:
                    lista_rd.append(f"{t} {v}")

        rd_esc = efeitos.get("resistencia_rd_escolha")
        if isinstance(rd_esc, str) and rd_esc:
            lista_rd.append(f"{rd_esc} 10")

        if "rd_escalavel_tormenta" in efeitos:
            dados = efeitos["rd_escalavel_tormenta"]
            elementos = dados.get("elementos", [])
            base = dados.get("base", 0)
            bonus_por_poder = dados.get("por_poder", 0)
            qtd_outros = max(0, qtd_tormenta - 1)
            total = base + ((qtd_outros // 2) * bonus_por_poder)
            for elem in elementos:
                lista_rd.append(f"{elem} {total}")

        # ── RD FIXA ESCALÁVEL (Bárbaro, Cavaleiro, Lutador) ──
        # Ex.: {"rd_fixa": 2, "escala_nivel": {"cada": 3, "bonus": 2}}
        # Bárbaro nv 5 = RD 2; nv 8 = RD 4; nv 17 = RD 10 (usa nível da classe dona).
        if "rd_fixa" in efeitos:
            rd_base = int(efeitos["rd_fixa"])
            escala = efeitos.get("escala_nivel") or {}
            cada = int(escala.get("cada", 0) or 0)
            passo = int(escala.get("bonus", 0) or 0)
            rd_max = efeitos.get("rd_max")
            nivel_inicio = _nivel_inicio_da_habilidade(hab)
            fonte_rd = (hab.fonte or "").strip()
            classe_rd = next((c for c in (ficha.classes or []) if c.nome and fonte_rd.startswith(c.nome)), None)
            nivel_ref_rd = int(classe_rd.nivel or 1) if classe_rd else nivel_total
            if nivel_ref_rd >= nivel_inicio and cada > 0:
                extra = (nivel_ref_rd - nivel_inicio) // cada
                rd_total = rd_base + extra * passo
                if isinstance(rd_max, (int, float)) and rd_total > rd_max:
                    rd_total = int(rd_max)
                lista_rd.append(f"geral {rd_total}")

        # ── RD DE ARMADURA PESADA ACUMULATIVA (Bastião + Especialização em Armadura + Encastelado) ──
        if usa_pesada_rd:
            if efeitos.get("rd_armadura_pesada"):
                rd_armadura_pesada_total += int(efeitos["rd_armadura_pesada"])
            if efeitos.get("encastelado_rd"):
                outros_enc = sum(
                    1 for h2 in ficha.habilidades
                    if (h2.nome or "") in ("Inexpugnável", "Fanático", "Catafractário")
                )
                rd_armadura_pesada_total += 2 + outros_enc
            if (hab.nome or "") == "Caminho do Cavaleiro":
                _classe_cav = next(
                    (c for c in (ficha.classes or []) if (c.nome or "") in ("Cavaleiro", "Vassalo")),
                    ficha.classes[0] if ficha.classes else None,
                )
                escolha_cam = (hab.escolhas_aplicadas or {}).get("caminho") or (
                    _classe_cav.subclasse if _classe_cav else ""
                )
                if str(escolha_cam).strip() == "Bastião":
                    rd_armadura_pesada_total += 5

        # ── BÔNUS DE DANO GERAL (Instinto Selvagem do Bárbaro, Escudeiro do Cavaleiro) ──
        if "dano_bonus" in efeitos:
            dano_base = int(efeitos["dano_bonus"])
            escala = efeitos.get("escala_nivel") or {}
            cada = int(escala.get("cada", 0) or 0)
            passo = int(escala.get("bonus", 0) or 0)
            nivel_inicio = _nivel_inicio_da_habilidade(hab)
            fonte_dn = (hab.fonte or "").strip()
            classe_dn = next((c for c in (ficha.classes or []) if c.nome and fonte_dn.startswith(c.nome)), None)
            nivel_ref_dn = int(classe_dn.nivel or 1) if classe_dn else nivel_total
            if cada > 0:
                if nivel_ref_dn >= nivel_inicio:
                    extra = (nivel_ref_dn - nivel_inicio) // cada
                    bonus_dano_geral += dano_base + extra * passo
            else:
                bonus_dano_geral += dano_base

    # Materiais especiais e Encantos Mágicos em armaduras/escudos equipados
    usa_rd_combinada = "rd_combinada" in (getattr(ficha, "regras_opcionais_ativas", None) or [])
    rd_por_slot: Dict[str, Dict[str, int]] = {"armadura": {}, "escudo": {}}
    rd_itens_raw: List[str] = []

    def _add_rd_item(t_arm: str, tipo_dano: str, val: int) -> None:
        slot = "escudo" if t_arm == "Escudo" else "armadura"
        rd_itens_raw.append(f"{tipo_dano} {val}")
        prev = rd_por_slot[slot].get(tipo_dano, 0)
        rd_por_slot[slot][tipo_dano] = max(prev, val) if slot == "armadura" else max(prev, val)

    for it_rd in (ficha.inventario.equipamentos or []):
        if not it_rd.equipado or (getattr(it_rd, "condicao", None) or "").strip() == "Destruído":
            continue
        mat_rd = (getattr(it_rd, "material_especial", None) or "").strip()
        encs_rd = set(getattr(it_rd, "encantos", None) or [])
        cat_rd = catalogo_do_item(it_rd.nome) or {}
        t_arm_rd = cat_rd.get("tipo_armadura")
        if mat_rd in ("Adamante", "Gelo Eterno") and t_arm_rd in ("Leve", "Pesada", "Escudo"):
            if mat_rd == "Adamante":
                val_rd = 5 if t_arm_rd == "Pesada" else 2
                _add_rd_item(t_arm_rd, "geral", val_rd)
            else:
                val_rd = 10 if t_arm_rd == "Pesada" else 5
                _add_rd_item(t_arm_rd, "fogo", val_rd)
        if encs_rd:
            slot_enc = t_arm_rd or "Leve"
            if "Invulnerável" in encs_rd:
                _add_rd_item(slot_enc, "geral", 2 if t_arm_rd == "Escudo" else 5)
            if "Abençoado" in encs_rd:
                _add_rd_item(slot_enc, "trevas", 10)
            if "Cáustica" in encs_rd or "Esmérico" in encs_rd:
                _add_rd_item(slot_enc, "ácido", 10)
            if "Gélido" in encs_rd:
                _add_rd_item(slot_enc, "frio", 10)
            if "Incandescente" in encs_rd:
                _add_rd_item(slot_enc, "fogo", 10)
            if "Relampejante" in encs_rd:
                _add_rd_item(slot_enc, "eletricidade", 10)
            if "Opaco" in encs_rd:
                for _t_op in ("ácido", "eletricidade", "fogo", "frio"):
                    _add_rd_item(slot_enc, _t_op, 10)
            if "Abissal" in encs_rd:
                _add_rd_item(slot_enc, "ácido", 10)
                _add_rd_item(slot_enc, "fogo", 10)
            if "Geomântico" in encs_rd:
                _add_rd_item(slot_enc, "impacto", 10)

    if usa_rd_combinada:
        tipos_rd_it = set(rd_por_slot["armadura"].keys()) | set(rd_por_slot["escudo"].keys())
        for tipo_rd_it in sorted(tipos_rd_it):
            soma_it = rd_por_slot["armadura"].get(tipo_rd_it, 0) + rd_por_slot["escudo"].get(tipo_rd_it, 0)
            if soma_it > 0:
                lista_rd.append(f"{tipo_rd_it} {soma_it}")
    else:
        lista_rd.extend(rd_itens_raw)

    if rd_armadura_pesada_total > 0:
        lista_rd.append(f"geral {rd_armadura_pesada_total}")

    # Vingador Sagrado (Paladino 20º, T20 p.84): RD 20 enquanto ativo
    if "vingador_sagrado" in (getattr(ficha, "condicoes_ativas", None) or []):
        if any(
            (h.efeitos or {}).get("vingador_sagrado") or (h.nome or "") == "Vingador Sagrado"
            for h in ficha.habilidades
        ):
            lista_rd.append("geral 20")

    from .situacionais import somar_alvo as _somar_sit_rd
    for _, val_rd_sit in _somar_sit_rd(ficha, "rd"):
        if val_rd_sit > 0:
            lista_rd.append(f"geral {val_rd_sit}")

    # Append (nao overwrite): preserva RD vinda de outras fontes (linhagens)
    ficha.status.rd = sorted(set(ficha.status.rd + lista_rd))
    if bonus_dano_geral > 0:
        ficha.combate.bonus_dano_geral = bonus_dano_geral


def calcular_proficiencias_e_extras(ficha: Personagem):
    logger.info("--- [6] Proficiências e Extras ---")
    from .combate import normalizar_proficiencia

    proficiencias = set()
    imunidades = set()
    sentidos = set()

    if ficha.classes:
        classe_primaria = next((c for c in ficha.classes if getattr(c, "primaria", False)), ficha.classes[0])
        dc = DADOS_CLASSES.get(classe_primaria.nome or "", {})
        lista_prof = dc.get("proficiencias", []) or dc.get("proficiencias_iniciais", [])
        for p in lista_prof:
            np = normalizar_proficiencia(p)
            if np:
                proficiencias.add(np)

    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        keys_prof = [
            "proficiencia_add", "proficiencia_simples", "proficiencia_marcial",
            "proficiencia_marciais", "proficiencia_exotica", "proficiencia_armadura",
            "proficiencia_escudo", "proficiencia_escudos", "proficiencia_fogo",
            "proficiencia_adicional", "proficiencia", "proficiencia_escolha"
        ]

        for k in keys_prof:
            if k in efeitos:
                val = efeitos[k]
                if isinstance(val, list):
                    for v in val:
                        nv = normalizar_proficiencia(str(v))
                        if nv:
                            proficiencias.add(nv)
                elif isinstance(val, str):
                    nv = normalizar_proficiencia(val)
                    if nv:
                        proficiencias.add(nv)
                elif val is True:
                    nome_legivel = k.replace("proficiencia_", "").capitalize()
                    if nome_legivel == "Simples":
                        nome_legivel = "Armas Simples"
                    elif nome_legivel in ("Marcial", "Marciais"):
                        nome_legivel = "Armas Marciais"
                    elif nome_legivel in ("Escudo", "Escudos"):
                        nome_legivel = "Escudos"
                    elif nome_legivel == "Fogo":
                        nome_legivel = "Armas de Fogo"
                    proficiencias.add(normalizar_proficiencia(nome_legivel))

        # Abençoar Arma (Clérigo): proficiência com a arma preferida da divindade
        if efeitos.get("proficiencia_arma_divindade"):
            deus_nome = (getattr(ficha.cabecalho, "deus", "") or "").strip()
            if deus_nome:
                from ..dados_deuses import DADOS_DEUSES
                from ..dados_deuses_menores import DADOS_DEUSES_MENORES
                info_d = DADOS_DEUSES.get(deus_nome) or DADOS_DEUSES_MENORES.get(deus_nome) or {}
                arma_fav = (info_d.get("arma") or "").strip()
                if arma_fav:
                    proficiencias.add(arma_fav)

        # Invenção Potente (Inventor): +2 na CD de itens/engenhocas
        if efeitos.get("invencao_potente_cd"):
            bonus_cd_inv = int(efeitos.get("invencao_potente_cd") or 2)
            if isinstance(getattr(ficha.combate, "inventor_calc", None), dict):
                ficha.combate.inventor_calc["cd_bonus"] = bonus_cd_inv

        if "imunidade" in efeitos:
            val = efeitos["imunidade"]
            if isinstance(val, list):
                imunidades.update(val)
            else:
                imunidades.add(str(val))
        # Golem: espírito elemental escolhido vira imunidade a dano
        val_imn_elem = efeitos.get("imunidade_dano_escolha")
        if isinstance(val_imn_elem, str) and val_imn_elem:
            imunidades.add(f"Imune a {val_imn_elem}")

        if "imunidade_penalidade_mov" in efeitos:
            imunidades.add("Deslocamento (Armadura/Carga)")

        if "sentido" in efeitos:
            val = efeitos["sentido"]
            if isinstance(val, list):
                sentidos.update(val)
            else:
                sentidos.add(str(val))

        if efeitos.get("visao_escuro"):
            sentidos.add("Visão no Escuro")

        if efeitos.get("visao_penumbra"):
            sentidos.add("Visão na Penumbra")

        if efeitos.get("faro"):
            sentidos.add("Faro")

        if (hab.nome or "") == "Alma da Fornalha":
            imunidades.add("Imune a Fogo")

        if efeitos.get("deslocamento_escalada_igual"):
            sentidos.add(f"Escalada ({int(ficha.status.deslocamento or 9)}m)")

        if efeitos.get("ignora_terreno_dificil_natural"):
            imunidades.add("Terreno difícil natural (Deslocamento)")

    conds_extras = {str(c).strip() for c in (getattr(ficha, "condicoes_ativas", None) or [])}
    if conds_extras & {"licantropia_humana", "licantropia_hibrida", "licantropia_lupina"}:
        sentidos.add("Faro")
        sentidos.add("Visão na Penumbra")
    if "sit:forma_de_morcego:forma_morcego" in conds_extras:
        sentidos.add("Voo 12m (Forma de Morcego)")
    if "vampiro_dieta_espirito" in conds_extras:
        if getattr(ficha.combate, "cd_magias_calc", None) is None:
            base_cd = int(getattr(ficha.combate, "cd_magias", 10) or 10)
            ficha.combate.cd_magias_calc = StatCalculado(base=base_cd, total=base_cd)
        if not any(f.fonte == "Dieta de Sangue (Espírito)" for f in ficha.combate.cd_magias_calc.fontes):
            ficha.combate.cd_magias_calc.adicionar_bonus(
                fonte="Dieta de Sangue (Espírito)",
                categoria="Condição",
                valor=2,
            )
        ficha.combate.cd_magias = ficha.combate.cd_magias_calc.total

    # ── VULNERABILIDADES (Kliren/Trog/Salamandra) ──
    vulnerabilidades = []
    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        vuln = efeitos.get("vulnerabilidade_dado")
        if vuln and isinstance(vuln, dict):
            tipo = vuln.get("tipo", "")
            valor = vuln.get("valor", 1)
            vulnerabilidades.append(f"{tipo.capitalize()} +{valor}/dado")

    # Append (nao overwrite) com deduplicacao case-insensitive: preserva valores de outras fontes
    mapa_profs = {}
    for p in list(ficha.status.proficiencias or []) + list(proficiencias):
        np = normalizar_proficiencia(p)
        if np:
            mapa_profs.setdefault(np.lower(), np)
    ficha.status.proficiencias = sorted(mapa_profs.values())
    ficha.status.imunidades = sorted(set(ficha.status.imunidades + list(imunidades)))
    ficha.status.sentidos = sorted(set(ficha.status.sentidos + list(sentidos)))
    ficha.status.vulnerabilidades = sorted(list(set(vulnerabilidades)))