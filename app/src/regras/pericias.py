import math
import logging
from typing import Dict, List, Any, Optional, Union

from ..models import Personagem, PericiaInfo, TamanhoEnum, StatCalculado, FonteBonus
from ..dados_classes import DADOS_CLASSES
from ..dados_pericias import DADOS_PERICIAS
from .utils import calcular_modificador

logger = logging.getLogger("RegrasT20")

# ── Bônus condicionais de perícia (T20 JdA) ──
CONDICOES_BONUS_PERICIA = {
    "Conhecimento das Rochas": "no subterrâneo",
    "Reptiliano": "sem armadura ou roupas pesadas",
    "Envolto em Mistério": "vs alvos não treinados em Conhecimento ou Misticismo",
}
# Condições situacionais ativáveis pelo jogador (aba Efeitos & Condições)
CONDICAO_POR_HABILIDADE = {
    "Conhecimento das Rochas": "subterraneo",
    "Reptiliano": "sem_armadura",
}
CONDICOES_DISPONIVEIS = {
    "subterraneo": "No subterrâneo",
    "sem_armadura": "Sem armadura ou roupas pesadas",
}


def _garantir_chave_str(valor: Any) -> str:
    """Função auxiliar para garantir chaves de dicionário como string para o Pylance."""
    if valor is None:
        return ""
    return str(valor)


# T20 JdA p.153: penalidade de armadura aplica em Acrobacia,
# Furtividade e Ladinagem (+ Atletismo em natação; simplificado: toda a perícia)
PERICIAS_PENALIDADE_ARMADURA = {"Acrobacia", "Furtividade", "Ladinagem", "Atletismo"}


def inicializar_pericias(ficha: Personagem):
    logger.info("--- [3] Inicializando Perícias (Refatorado & Genérico) ---")

    # 1. Modificadores de Atributo
    modificadores: Dict[str, int] = {}
    mapa_atributos = {
        'for': 'forca', 'des': 'destreza', 'con': 'constituicao',
        'int': 'inteligencia', 'sab': 'sabedoria', 'car': 'carisma'
    }

    for k_short, k_full in mapa_atributos.items():
        val_attr = getattr(ficha.atributos, k_full)
        modificadores[k_short] = calcular_modificador(val_attr)

    nivel = max(1, ficha.cabecalho.nivel_total)
    bonus_metade_nivel = math.floor(nivel / 2)

    # 2. Coleta de Dados de Habilidades
    opcoes_atributos_extras: Dict[str, List[str]] = {}
    fontes_atributos_extras: Dict[str, Dict[str, List[str]]] = {}
    pendentes_ou_bonus: List[tuple] = []
    detalhamento_bonus: Dict[str, List[Dict[str, Any]]] = {}
    bonus_por_atributo: Dict[str, int] = {}
    bonus_condicional: Dict[str, List[Dict[str, Any]]] = {}

    def _registrar_opcao_attr(p_alvo: str, novo_attr: str, fonte: str) -> None:
        attr_norm = (novo_attr or "").strip().lower()[:3]
        if not p_alvo or not attr_norm:
            return
        lista = opcoes_atributos_extras.setdefault(p_alvo, [])
        if attr_norm not in lista:
            lista.append(attr_norm)
        mapa_f = fontes_atributos_extras.setdefault(p_alvo, {})
        fontes_a = mapa_f.setdefault(attr_norm, [])
        if fonte and fonte not in fontes_a:
            fontes_a.append(fonte)

    tamanho = getattr(ficha.descricao, "tamanho", TamanhoEnum.MEDIO)
    # T20 JdA p.106, Tabela 1-4: modificador de Furtividade por categoria
    # de tamanho. Minusculo +5, Pequeno +2, Medio 0, Grande -2, Enorme -5,
    # Colossal -10. O nome da variavel mantem 'penalidade' por compatibilidade
    # com o bloco abaixo, mas valores positivos aqui sao bonus.
    _MOD_FURT_TAMANHO = {
        TamanhoEnum.MINUSCULO: 5,
        TamanhoEnum.PEQUENO: 2,
        TamanhoEnum.MEDIO: 0,
        TamanhoEnum.GRANDE: -2,
        TamanhoEnum.ENORME: -5,
        TamanhoEnum.COLOSSAL: -10,
    }
    penalidade_tamanho_furt = _MOD_FURT_TAMANHO.get(tamanho, 0)
    # Penalidade de armadura/escudo/sobrecarga já calculada pelo motor de equipamento
    # Status guarda magnitude positiva; aqui precisa ser NEGATIVA (subtrai do total)
    penalidade_armadura = -abs(getattr(ficha.status, "penalidade_armadura", 0) or 0)

    # Regra de NÃO PROFICIÊNCIA (p.152): se veste armadura/escudo sem ser proficiente,
    # TODAS as perícias de FOR e DES sofrem a penalidade (além das 3 de agilidade)
    _nao_prof_armadura = False
    if penalidade_armadura != 0:  # valor é negativo (sinal corrigido); != cobre ambos
        from .inventario import catalogo_do_item
        _profs = " ".join(
            list(getattr(ficha, "proficiencias", None) or []) +
            list(getattr(ficha.status, "proficiencias", None) or [])
        ).lower()
        _vestidas = []
        for _it in getattr(ficha.inventario, "equipamentos", []) or []:
            if not _it.equipado:
                continue
            _cat = catalogo_do_item(_it.nome)
            if _cat and _cat.get("_categoria") in ("Leve", "Pesada", "Escudo"):
                _vestidas.append(_cat)
        if _vestidas:
            _nao_prof_armadura = any(
                not (
                    True if _c["_categoria"] == "Leve"
                    else (
                        "escudos" in _profs if _c["_categoria"] == "Escudo"
                        else f"armaduras {_c['_categoria'].lower()}" in _profs
                    )
                )
                for _c in _vestidas
            )

    qtd_tormenta = sum(
        1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)

    for hab in ficha.habilidades:
        efeitos = (hab.efeitos or {}).copy()
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
            if "pericia_bonus_escolha" not in efeitos and "bonus_pericia_escolha" in efeitos:
                efeitos["pericia_bonus_escolha"] = efeitos["bonus_pericia_escolha"]

        # penalidade_armadura de habilidades já está incluída em ficha.status.penalidade_armadura
        # (via calcular_penalidade_armadura em inventario.py) — evitar dupla contagem.

        if "pericia_atributo_opcao" in efeitos and isinstance(efeitos["pericia_atributo_opcao"], dict):
            for p_alvo, novo_attr in efeitos["pericia_atributo_opcao"].items():
                if isinstance(p_alvo, str) and isinstance(novo_attr, str):
                    _registrar_opcao_attr(p_alvo, novo_attr, hab.nome)

        if "pericia_atributo_opcao_ou_bonus" in efeitos and isinstance(efeitos["pericia_atributo_opcao_ou_bonus"], dict):
            pendentes_ou_bonus.append((hab.nome, efeitos["pericia_atributo_opcao_ou_bonus"]))

        # 1. Bônus Específicos Diretos (Fixo ou Escalável por nível, ex.: Esquiva Sagaz)
        if "bonus_pericia" in efeitos and isinstance(efeitos["bonus_pericia"], dict):
            exige_lib = bool(efeitos.get("exige_liberdade_movimento"))
            aplicar_bp = True
            if exige_lib:
                from .inventario import catalogo_do_item as _cat_item
                _usa_pesada = any(
                    it.equipado and (_cat_item(it.nome) or {}).get("tipo_armadura") == "Pesada"
                    for it in (getattr(ficha.inventario, "equipamentos", None) or [])
                )
                _conds = getattr(ficha, "condicoes_ativas", None) or []
                if _usa_pesada or "imovel" in _conds:
                    aplicar_bp = False
            if aplicar_bp:
                escala = efeitos.get("escala_nivel")
                for p_nome, v_bonus in efeitos["bonus_pericia"].items():
                    if isinstance(p_nome, str) and isinstance(v_bonus, (int, float)):
                        val_final = int(v_bonus)
                        if isinstance(escala, dict) and escala.get("cada"):
                            inicio = int(escala.get("inicio", 1) or 1)
                            cada = int(escala.get("cada", 0) or 0)
                            passo = int(escala.get("bonus", 1) or 1)
                            classe_esc = escala.get("classe")
                            nivel_ref = int(ficha.cabecalho.nivel_total or 1)
                            if classe_esc:
                                nivel_ref = next(
                                    (int(c.nivel or 0) for c in (ficha.classes or []) if (c.nome or "") == classe_esc),
                                    nivel_ref,
                                )
                            if nivel_ref >= inicio and cada > 0:
                                val_final = int(v_bonus) + ((nivel_ref - inicio) // cada) * passo
                        if p_nome not in detalhamento_bonus:
                            detalhamento_bonus[p_nome] = []
                        detalhamento_bonus[p_nome].append(
                            {"fonte": hab.nome, "valor": val_final})

        # 1a-extra. Amigo Especial (Origem: Amigo dos Animais, T20 p.85): +2 em perícia escolhida (exceto Luta/Pontaria)
        p_amigo = efeitos.get("pericia_amigo_especial")
        if isinstance(p_amigo, str) and p_amigo and p_amigo not in ("Luta", "Pontaria"):
            detalhamento_bonus.setdefault(p_amigo, []).append(
                {"fonte": f"{hab.nome} (parceiro)", "valor": 2}
            )

        # 1b. Soma de Atributo Extra na Perícia (ex.: Presença Paralisante: +Car em Iniciativa)
        if "pericia_soma_atributo" in efeitos and isinstance(efeitos["pericia_soma_atributo"], dict):
            _mapa_attr = {
                "for": "forca", "des": "destreza", "con": "constituicao",
                "int": "inteligencia", "sab": "sabedoria", "car": "carisma",
            }
            for p_nome, attr_cod in efeitos["pericia_soma_atributo"].items():
                if isinstance(p_nome, str) and isinstance(attr_cod, str):
                    campo = _mapa_attr.get(attr_cod.lower()[:3])
                    if campo:
                        mod_val = calcular_modificador(getattr(ficha.atributos, campo, 0))
                        if mod_val != 0:
                            detalhamento_bonus.setdefault(p_nome, []).append(
                                {"fonte": hab.nome, "valor": mod_val}
                            )

        # 1b2. Líder Enérgico (Nobre): soma Carisma em Iniciativa
        if efeitos.get("iniciativa_soma_car"):
            mod_car_ini = calcular_modificador(getattr(ficha.atributos, "carisma", 0))
            if mod_car_ini != 0:
                detalhamento_bonus.setdefault("Iniciativa", []).append(
                    {"fonte": f"{hab.nome} (+CAR)", "valor": mod_car_ini}
                )

        # 1c. Explorador (Caçador, T20 p.51): +Sab (mín +1) nas 5 perícias no terreno escolhido
        if efeitos.get("explorador_terreno") and ({"terreno_explorador", "sit:explorador:terreno"} & set(getattr(ficha, "condicoes_ativas", None) or [])):
            mod_sab = max(1, calcular_modificador(ficha.atributos.sabedoria))
            for p_nome in (efeitos.get("pericias_terreno") or ["Acrobacia", "Atletismo", "Furtividade", "Percepção", "Sobrevivência"]):
                detalhamento_bonus.setdefault(p_nome, []).append(
                    {"fonte": "Explorador (terreno)", "valor": mod_sab}
                )

        # 1d. Escaramuça / Escaramuça Superior (Caçador, T20 p.50): +2/+5 Reflexos (sem armadura pesada)
        if "escaramuca" in (getattr(ficha, "condicoes_ativas", None) or []):
            from .inventario import catalogo_do_item as _cat_item_esc
            _usa_pesada_esc = any(
                it.equipado and (_cat_item_esc(it.nome) or {}).get("tipo_armadura") == "Pesada"
                for it in (getattr(ficha.inventario, "equipamentos", None) or [])
            )
            if not _usa_pesada_esc:
                if efeitos.get("escaramuca_superior"):
                    detalhamento_bonus.setdefault("Reflexos", []).append(
                        {"fonte": "Escaramuça Superior", "valor": 5}
                    )
                elif efeitos.get("escaramuca") and not any(
                    (h.efeitos or {}).get("escaramuca_superior") or (h.nome or "") == "Escaramuça Superior"
                    for h in ficha.habilidades
                ):
                    detalhamento_bonus.setdefault("Reflexos", []).append(
                        {"fonte": "Escaramuça", "valor": 2}
                    )

        # 1e. Solidez (Cavaleiro, T20 p.55): soma bônus de Defesa do escudo nos testes de resistência
        if efeitos.get("solidez_escudo_resistencias") or (hab.nome or "") == "Solidez":
            from .inventario import catalogo_do_item as _cat_item_sol
            bonus_escudo = 0
            for it in (getattr(ficha.inventario, "equipamentos", None) or []):
                if not it.equipado:
                    continue
                cat_it = _cat_item_sol(it.nome) or {}
                if cat_it.get("tipo_armadura") == "Escudo":
                    bonus_escudo = max(bonus_escudo, int(cat_it.get("bonus_defesa", 0) or 0))
            if bonus_escudo > 0:
                for p_res in ("Fortitude", "Reflexos", "Vontade"):
                    detalhamento_bonus.setdefault(p_res, []).append(
                        {"fonte": "Solidez (escudo)", "valor": bonus_escudo}
                    )

        # 1f. Postura de Combate: Muralha Intransponível (+1 Reflexos com escudo)
        if (hab.nome or "") == "Postura de Combate: Muralha Intransponível" and "muralha_intransponivel" in (getattr(ficha, "condicoes_ativas", None) or []):
            from .inventario import catalogo_do_item as _cat_item_mur
            if any(
                it.equipado and (_cat_item_mur(it.nome) or {}).get("tipo_armadura") == "Escudo"
                for it in (getattr(ficha.inventario, "equipamentos", None) or [])
            ):
                detalhamento_bonus.setdefault("Reflexos", []).append(
                    {"fonte": "Postura: Muralha Intransponível", "valor": 1}
                )

        # 1g. Aura Sagrada (Paladino, T20 p.83): +Carisma nos testes de resistência
        if (efeitos.get("aura_sagrada") or (hab.nome or "") == "Aura Sagrada") and "aura_sagrada" in (getattr(ficha, "condicoes_ativas", None) or []):
            mod_car_aura = calcular_modificador(ficha.atributos.carisma)
            if mod_car_aura != 0:
                for p_res in ("Fortitude", "Reflexos", "Vontade"):
                    detalhamento_bonus.setdefault(p_res, []).append(
                        {"fonte": "Aura Sagrada (Car)", "valor": mod_car_aura}
                    )

        # 1g. Missa: Escudo Divino (Clérigo, T20 p.58): +1 em resistências (dobra com Mestre Celebrante)
        if (hab.nome or "") == "Missa: Escudo Divino" and "missa_escudo_divino" in (getattr(ficha, "condicoes_ativas", None) or []):
            mult_m = 2 if any(
                (h.efeitos or {}).get("mestre_celebrante") or (h.nome or "") == "Mestre Celebrante"
                for h in ficha.habilidades
            ) else 1
            for p_res in ("Fortitude", "Reflexos", "Vontade"):
                detalhamento_bonus.setdefault(p_res, []).append(
                    {"fonte": "Missa: Escudo Divino", "valor": 1 * mult_m}
                )

        # 1h. Fuga Formidável (Ladino, T20 p.73): +5 Acrobacia e Atletismo
        if efeitos.get("fuga_formidavel") and "fuga_formidavel" in (getattr(ficha, "condicoes_ativas", None) or []):
            for p_ff in ("Acrobacia", "Atletismo"):
                detalhamento_bonus.setdefault(p_ff, []).append(
                    {"fonte": "Fuga Formidável", "valor": 5}
                )

        # 2. Bônus Genéricos por Atributo
        if "bonus_pericia_atributo" in efeitos and isinstance(efeitos["bonus_pericia_atributo"], dict):
            for attr_chave, v_bonus in efeitos["bonus_pericia_atributo"].items():
                if isinstance(attr_chave, str) and isinstance(v_bonus, (int, float)):
                    bonus_por_atributo[attr_chave] = bonus_por_atributo.get(
                        attr_chave, 0) + int(v_bonus)

        # 2b. Bônus CONDICIONAIS (Anão subterrâneo, Trog sem armadura)
        if "bonus_pericia_condicional" in efeitos and isinstance(efeitos["bonus_pericia_condicional"], dict):
            condicao_txt = CONDICOES_BONUS_PERICIA.get(hab.nome, "condição especial")
            for p_nome, v_bonus in efeitos["bonus_pericia_condicional"].items():
                if isinstance(p_nome, str) and isinstance(v_bonus, (int, float)):
                    if p_nome not in bonus_condicional:
                        bonus_condicional[p_nome] = []
                    bonus_condicional[p_nome].append(
                        {"fonte": hab.nome, "valor": int(v_bonus),
                         "condicao": condicao_txt,
                         "condicao_id": CONDICAO_POR_HABILIDADE.get(hab.nome, "")})

        # 2c. Resistência a veneno (ex.: Medusa — Natureza Venenosa: +5 em Fortitude contra veneno)
        if "resistencia_veneno" in efeitos and isinstance(efeitos["resistencia_veneno"], (int, float)):
            bonus_condicional.setdefault("Fortitude", []).append({
                "fonte": hab.nome,
                "valor": int(efeitos["resistencia_veneno"]),
                "condicao": "contra veneno",
                "condicao_id": "",
            })

        # 3. Bônus de Tormenta Escalável (+1, aumenta +1 a cada 2 outros poderes da Tormenta)
        if "bonus_pericia_tormenta" in efeitos:
            lista_alvos = efeitos["bonus_pericia_tormenta"]
            if isinstance(lista_alvos, list):
                bonus_val = 1 + max(0, qtd_tormenta - 1) // 2
                for p_nome in lista_alvos:
                    if isinstance(p_nome, str):
                        if p_nome not in detalhamento_bonus:
                            detalhamento_bonus[p_nome] = []
                        detalhamento_bonus[p_nome].append(
                            {"fonte": f"{hab.nome} (Tormenta)", "valor": bonus_val})

        # 4. Bônus em Perícias à Escolha (Genérico; aceita dict {"Ofício": 2})
        if "pericia_bonus_escolha" in efeitos:
            try:
                raw_bpe = efeitos["pericia_bonus_escolha"]
                if isinstance(raw_bpe, dict):
                    qtd_slots = 1
                    valor_do_bonus = int(list(raw_bpe.values())[0]) if raw_bpe else 2
                else:
                    qtd_slots = int(raw_bpe)
                    valor_do_bonus = int(efeitos.get("valor_bonus_escolha", 2))

                pericias_alvo = set()
                for i in range(qtd_slots):
                    escolha = efeitos.get(f"pericia_bonus_{i}")
                    if escolha and isinstance(escolha, str):
                        pericias_alvo.add(escolha)

                if hab.nome == "Deformidade":
                    legacy_1 = efeitos.get("pericia_1")
                    legacy_2 = efeitos.get("pericia_2")
                    if legacy_1:
                        pericias_alvo.add(legacy_1)
                    if legacy_2:
                        pericias_alvo.add(legacy_2)

                for p_nome in pericias_alvo:
                    if p_nome not in detalhamento_bonus:
                        detalhamento_bonus[p_nome] = []
                    detalhamento_bonus[p_nome].append(
                        {"fonte": hab.nome, "valor": valor_do_bonus}
                    )
            except Exception as e:
                logger.error(
                    f"Erro ao processar bônus de escolha em {hab.nome}: {e}")

    # O&R de Nimb (T20 JdA p.102): -5 em testes de perícias baseadas em Carisma
    if (getattr(ficha.cabecalho, "deus", "") or "").strip() == "Nimb":
        for p_nome, meta_p in DADOS_PERICIAS.items():
            if isinstance(meta_p, dict) and meta_p.get("atributo") == "car":
                detalhamento_bonus.setdefault(p_nome, []).append(
                    {"fonte": "Devoção: Nimb (O&R)", "valor": -5}
                )

    # Dieta de Sangue — Monstro (Vampiro, Bestiário p. 163): -2 em perícias baseadas em Carisma (exceto Intimidação)
    conds_per_extras = {str(c).strip() for c in (getattr(ficha, "condicoes_ativas", None) or [])}
    if "vampiro_dieta_monstro" in conds_per_extras:
        for p_nome, meta_p in DADOS_PERICIAS.items():
            if isinstance(meta_p, dict) and meta_p.get("atributo") == "car" and p_nome != "Intimidação":
                detalhamento_bonus.setdefault(p_nome, []).append(
                    {"fonte": "Dieta de Sangue (Monstro)", "valor": -2}
                )

    # Perda da Humanidade — Chamado das Trevas (Vampiro, Bestiário p. 162): -1 em perícias por bênção vampírica
    if "sit:perda_da_humanidade:chamado_trevas" in conds_per_extras:
        from ..dados_habilidades_raciais_bestiario import (
            BENCAOS_VAMPIRICAS_KEYS,
            DADOS_HABILIDADES_RACIAIS_BESTIARIO,
        )
        nomes_bencoes = {
            DADOS_HABILIDADES_RACIAIS_BESTIARIO[k]["nome"]
            for k in BENCAOS_VAMPIRICAS_KEYS
            if k in DADOS_HABILIDADES_RACIAIS_BESTIARIO
        }
        qtd_bencoes = sum(1 for h in (ficha.habilidades or []) if h.nome in nomes_bencoes)
        pen_chamado = -max(1, qtd_bencoes)
        for p_nome in DADOS_PERICIAS:
            detalhamento_bonus.setdefault(p_nome, []).append(
                {"fonte": f"Chamado das Trevas ({max(1, qtd_bencoes)} bênção/ões)", "valor": pen_chamado}
            )

    # Licantropia — Empatia com Lobos (+5 Adestramento com lobos) e Forma de Lobo (+10 Enganação como animal)
    if conds_per_extras & {"licantropia_humana", "licantropia_hibrida", "licantropia_lupina"}:
        bonus_condicional.setdefault("Adestramento", []).append({
            "fonte": "Licantropia (Empatia com Lobos)",
            "valor": 5,
            "condicao": "com lobos e lobos-das-cavernas",
        })
    if "licantropia_lupina" in conds_per_extras:
        bonus_condicional.setdefault("Enganação", []).append({
            "fonte": "Licantropia (Forma de Lobo)",
            "valor": 10,
            "condicao": "para se passar por animal comum",
        })

    # Bônus de itens equipados (T20 JdA p.153-159: Armadura acolchoada, Símbolo sagrado e Vestuário)
    _VESTUARIO_PERICIAS = {
        "bandana": {"Intimidação": 1},
        "camisa bufante": {"Atuação": 1},
        "capa esvoaçante": {"Enganação": 1},
        "capa pesada": {"Fortitude": 1},
        "farrapos de ermitão": {"Adestramento": 2, "Diplomacia": -2},
        "gorro de ervas": {"Vontade": 1},
        "luva de pelica": {"Ladinagem": 1},
        "manto eclesiástico": {"Religião": 1},
        "robe místico": {"Misticismo": 1},
        "sapatos de camurça": {"Acrobacia": 1},
        "tabardo": {"Diplomacia": 1},
        "veste de seda": {"Reflexos": 1},
    }
    tem_costas_largas = any(
        (h.nome or "") == "Costas Largas" for h in (ficha.habilidades or [])
    )
    limite_vestidos = 5 if tem_costas_largas else 4
    vestidos_usados = 0
    simbolo_aplicado = False
    for it in (getattr(ficha.inventario, "equipamentos", None) or []):
        if not it.equipado or (getattr(it, "condicao", None) or "").strip() == "Destruído":
            continue
        nome_low = (it.nome or "").strip().lower()
        if nome_low == "armadura acolchoada":
            detalhamento_bonus.setdefault("Fortitude", []).append(
                {"fonte": "Armadura acolchoada", "valor": 2}
            )
        elif nome_low == "armadura de ossos":
            detalhamento_bonus.setdefault("Intimidação", []).append(
                {"fonte": "Armadura de ossos", "valor": 1}
            )
        elif nome_low == "veste de teia de aranha":
            detalhamento_bonus.setdefault("Furtividade", []).append(
                {"fonte": "Veste de teia de aranha", "valor": 5}
            )
        elif nome_low.startswith("símbolo sagrado") and not simbolo_aplicado:
            if (getattr(ficha.cabecalho, "deus", "") or "").strip():
                simbolo_aplicado = True
                for p_res in ("Fortitude", "Reflexos", "Vontade"):
                    detalhamento_bonus.setdefault(p_res, []).append(
                        {"fonte": "Símbolo sagrado", "valor": 1}
                    )
        elif (
            nome_low == "símbolo abençoado"
            or "inscrito" in nome_low
            or any((m or "").strip().lower() == "inscrito" for m in (getattr(it, "melhorias", None) or []))
        ) and not simbolo_aplicado:
            if (getattr(ficha.cabecalho, "deus", "") or "").strip():
                simbolo_aplicado = True
                fonte_simb = "Símbolo abençoado" if nome_low == "símbolo abençoado" else f"Inscrito ({it.nome})"
                for p_res in ("Fortitude", "Reflexos", "Vontade"):
                    detalhamento_bonus.setdefault(p_res, []).append(
                        {"fonte": fonte_simb, "valor": 1}
                    )
        elif nome_low in _VESTUARIO_PERICIAS and vestidos_usados < limite_vestidos:
            vestidos_usados += 1
            for p_v, val_v in _VESTUARIO_PERICIAS[nome_low].items():
                detalhamento_bonus.setdefault(p_v, []).append(
                    {"fonte": it.nome, "valor": val_v}
                )

    # Acessórios mágicos de resistências e Furtividade (T20 JdA p.342–345)
    equipados_mag_low = {
        (it.nome or "").strip().lower()
        for it in (getattr(ficha.inventario, "equipamentos", None) or [])
        if it.equipado
    }
    res_mag_melhor = None
    if "manto da resistência" in equipados_mag_low:
        res_mag_melhor = ("Manto da resistência", 2)
    eh_conjurador_arcano = any((c.nome or "") in ("Arcanista", "Bardo") for c in (ficha.classes or []))
    if eh_conjurador_arcano and "robe do arquimago" in equipados_mag_low:
        bonus_robe_res = (5 + max(1, int(ficha.combate.circulo_maximo or 1))) // 2
        if res_mag_melhor is None or bonus_robe_res > res_mag_melhor[1]:
            res_mag_melhor = ("Robe do arquimago", bonus_robe_res)
    if res_mag_melhor:
        for p_res in ("Fortitude", "Reflexos", "Vontade"):
            detalhamento_bonus.setdefault(p_res, []).append(
                {"fonte": f"Item Mágico: {res_mag_melhor[0]}", "valor": res_mag_melhor[1]}
            )
    if "manto élfico" in equipados_mag_low or "manto do morcego" in equipados_mag_low:
        fonte_manto = "Manto do morcego" if "manto do morcego" in equipados_mag_low else "Manto élfico"
        detalhamento_bonus.setdefault("Furtividade", []).append(
            {"fonte": f"Item Mágico: {fonte_manto}", "valor": 5}
        )

    # Condições oficiais ativas (Apêndice, T20 JdA p.394–395) — aplica a penalidade mais severa por perícia
    conds_ativas_p = getattr(ficha, "condicoes_ativas", None) or []
    if conds_ativas_p:
        from .condicoes import calcular_efeitos_condicoes
        ef_cond_p = calcular_efeitos_condicoes(conds_ativas_p)
        if ef_cond_p["condicoes_efetivas"]:
            for p_nome_c, meta_c in DADOS_PERICIAS.items():
                attr_c = (meta_c.get("atributo") or "").lower()
                pen_c = ef_cond_p["pericias_todas"]
                if attr_c in ("for", "des", "con"):
                    pen_c = min(pen_c, ef_cond_p["pericias_fisicas"])
                if attr_c in ("for", "des"):
                    pen_c = min(pen_c, ef_cond_p["pericias_for_des"])
                if attr_c in ("int", "sab", "car"):
                    pen_c = min(pen_c, ef_cond_p["pericias_mentais"])
                if p_nome_c in ef_cond_p["pericias_especificas"]:
                    pen_c = min(pen_c, ef_cond_p["pericias_especificas"][p_nome_c])
                if pen_c < 0:
                    detalhamento_bonus.setdefault(p_nome_c, []).append(
                        {"fonte": f"Condição ({', '.join(ef_cond_p['condicoes_efetivas'])})", "valor": pen_c}
                    )

    # Modificadores situacionais de perícias (toggles e automáticos por equipamento)
    from .situacionais import bonus_pericias as _bonus_pericias_sit
    for _sit_p in _bonus_pericias_sit(ficha):
        bonus_condicional.setdefault(_sit_p["pericia"], []).append(_sit_p)

    # Melhorias de itens equipados (T20 JdA p.164-166): Banhado a ouro, Cravejado de gemas, Macabro, Selada
    for _it_m in (getattr(ficha.inventario, "equipamentos", None) or []):
        if not _it_m.equipado or (getattr(_it_m, "condicao", None) or "").strip() == "Destruído":
            continue
        _mels = set(getattr(_it_m, "melhorias", None) or [])
        if "Banhado a ouro" in _mels:
            detalhamento_bonus.setdefault("Diplomacia", []).append({"fonte": f"Banhado a ouro ({_it_m.nome})", "valor": 2})
        if "Cravejado de gemas" in _mels:
            detalhamento_bonus.setdefault("Enganação", []).append({"fonte": f"Cravejado de gemas ({_it_m.nome})", "valor": 2})
        if "Macabro" in _mels:
            detalhamento_bonus.setdefault("Intimidação", []).append({"fonte": f"Macabro ({_it_m.nome})", "valor": 2})
            detalhamento_bonus.setdefault("Diplomacia", []).append({"fonte": f"Macabro ({_it_m.nome})", "valor": -2})
        if "Selada" in _mels:
            for _res_p in ("Fortitude", "Reflexos", "Vontade"):
                detalhamento_bonus.setdefault(_res_p, []).append({"fonte": f"Selada ({_it_m.nome})", "valor": 1})
        _encs = set(getattr(_it_m, "encantos", None) or [])
        if "Protetor" in _encs:
            for _res_p in ("Fortitude", "Reflexos", "Vontade"):
                detalhamento_bonus.setdefault(_res_p, []).append({"fonte": f"Encanto Protetor ({_it_m.nome})", "valor": 2})
        if "Acrobático" in _encs:
            detalhamento_bonus.setdefault("Acrobacia", []).append({"fonte": f"Encanto Acrobático ({_it_m.nome})", "valor": 5})
        if "Sombrio" in _encs:
            detalhamento_bonus.setdefault("Furtividade", []).append({"fonte": f"Encanto Sombrio ({_it_m.nome})", "valor": 5})
        if "Sombria" in _encs:
            detalhamento_bonus.setdefault("Furtividade", []).append({"fonte": f"Encanto Sombria ({_it_m.nome})", "valor": 2})
        if "Astuto" in _encs:
            detalhamento_bonus.setdefault("Intuição", []).append({"fonte": f"Encanto Astuto ({_it_m.nome})", "valor": 5})
            detalhamento_bonus.setdefault("Percepção", []).append({"fonte": f"Encanto Astuto ({_it_m.nome})", "valor": 5})
        if "Cantante" in _encs:
            detalhamento_bonus.setdefault("Atuação", []).append({"fonte": f"Encanto Cantante ({_it_m.nome})", "valor": 2})
        if "Horrenda" in _encs:
            detalhamento_bonus.setdefault("Intimidação", []).append({"fonte": f"Encanto Horrenda ({_it_m.nome})", "valor": 2})
        if "Autoritário" in _encs:
            detalhamento_bonus.setdefault("Intimidação", []).append({"fonte": f"Encanto Autoritário ({_it_m.nome})", "valor": 2})
        if "Imaculado" in _encs:
            detalhamento_bonus.setdefault("Diplomacia", []).append({"fonte": f"Encanto Imaculado ({_it_m.nome})", "valor": 2})
        if "Insinuante" in _encs:
            detalhamento_bonus.setdefault("Enganação", []).append({"fonte": f"Encanto Insinuante ({_it_m.nome})", "valor": 2})
        if "Inscrito" in _mels:
            for _res_p in ("Fortitude", "Reflexos", "Vontade"):
                detalhamento_bonus.setdefault(_res_p, []).append({"fonte": f"Melhoria Inscrito ({_it_m.nome})", "valor": 1})
        if "Ajudante" in _encs:
            _per_ajud = (getattr(_it_m, "opcoes_melhorias", None) or {}).get("Ajudante", "").strip()
            if _per_ajud:
                detalhamento_bonus.setdefault(_per_ajud, []).append({"fonte": f"Encanto Ajudante ({_it_m.nome})", "valor": 2})

    # 3. Lista de Perícias Treinadas/Extras
    pericias_extras: List[str] = []

    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        chaves_busca = ["pericia_1", "pericia_2", "pericia_escolha",
                        "memoria_postuma", "poder_ambicao_0", "poder_ambicao_1"]
        for k_escolha in chaves_busca:
            val = efeitos.get(k_escolha)
            if val and isinstance(val, str):
                chave_teste = _garantir_chave_str(val)
                chave_base = "Ofício" if chave_teste.startswith(
                    "Ofício") else chave_teste
                if chave_base in DADOS_PERICIAS:
                    pericias_extras.append(val)

    if ficha.escolhas_origem:
        for e in ficha.escolhas_origem:
            if isinstance(e, str):
                chave_teste = _garantir_chave_str(e)
                chave_base = "Ofício" if chave_teste.startswith(
                    "Ofício") else chave_teste
                if chave_base in DADOS_PERICIAS:
                    pericias_extras.append(e)

    # pericias_treino: lista de pericias que uma habilidade forca como treinadas
    # (ex.: Linhagem Feerica Basica -> Enganacao). Padrao injetado pelo motor.
    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos = {**efeitos, **hab.escolhas_aplicadas}
        for p in (efeitos.get("pericia_treino") or []):
            if isinstance(p, str) and p:
                pericias_extras.append(p)

    fixas_classe: List[str] = []
    selecao_fixa: List[str] = []
    if ficha.classes:
        classe_primaria = next((c for c in ficha.classes if getattr(c, "primaria", False)), ficha.classes[0])
        nome_classe_safe = _garantir_chave_str(classe_primaria.nome)
        dados_classe = DADOS_CLASSES.get(nome_classe_safe, {})
        fixas = dados_classe.get("pericias_fixas", []) or dados_classe.get(
            "pericias_iniciais", [])
        if isinstance(fixas, list):
            for f in fixas:
                if isinstance(f, str):
                    fixas_classe.append(f)
        sel = dados_classe.get("pericias_fixas_selecao", []) or []
        if isinstance(sel, list):
            selecao_fixa = [x for x in sel if isinstance(x, str)]

    # 4. Construção da Lista Final de Perícias
    # Normaliza Ofício (...) case-insensitively entre detalhamento_bonus e ficha.pericias
    chaves_oficio_canon = {}
    for k_f in list(ficha.pericias.keys()) + list(pericias_extras) + list(detalhamento_bonus.keys()):
        if isinstance(k_f, str) and k_f.startswith("Ofício"):
            chaves_oficio_canon.setdefault(k_f.lower(), k_f)
    for k_d in list(detalhamento_bonus.keys()):
        if isinstance(k_d, str) and k_d.startswith("Ofício"):
            k_canon = chaves_oficio_canon.get(k_d.lower(), k_d)
            if k_canon != k_d:
                detalhamento_bonus.setdefault(k_canon, []).extend(detalhamento_bonus.pop(k_d))

    novas_pericias: Dict[str, PericiaInfo] = {}

    set_chaves = set(DADOS_PERICIAS.keys())
    for k in ficha.pericias.keys():
        if k.startswith("Ofício"):
            set_chaves.add(k)
    for k in pericias_extras:
        if k.startswith("Ofício"):
            set_chaves.add(k)
    for k in detalhamento_bonus.keys():
        if isinstance(k, str) and k.startswith("Ofício"):
            set_chaves.add(k)

    # Pass 1b: Trocas de atributo-chave vindas de toggles situacionais/equipamentos ativos
    from .situacionais import opcoes_atributo_pericias as _opcoes_attr_sit
    for p_sit, attr_sit, fonte_sit in _opcoes_attr_sit(ficha):
        _registrar_opcao_attr(p_sit, attr_sit, fonte_sit)

    # Pass 2: Habilidades "usa X ou, se já faz por outro efeito, +bonus" (ex.: Ciências Médicas, Tradição da Cura)
    for hab_nome_ob, mapa_ob in pendentes_ou_bonus:
        for p_alvo, cfg in mapa_ob.items():
            if not isinstance(p_alvo, str) or not isinstance(cfg, dict):
                continue
            attr_ob = str(cfg.get("atributo") or "").strip().lower()[:3]
            bonus_ob = int(cfg.get("bonus_se_ja_possui") or 0)
            if not attr_ob:
                continue
            if p_alvo.lower().startswith("ofício") and "alquim" in p_alvo.lower():
                alvos_reais = [
                    k for k in sorted(set_chaves)
                    if k.lower().startswith("ofício") and "alquim" in k.lower()
                ]
                if not alvos_reais:
                    alvos_reais = [p_alvo]
                    set_chaves.add(p_alvo)
            else:
                alvos_reais = [p_alvo]
                if p_alvo.startswith("Ofício"):
                    set_chaves.add(p_alvo)
            for alvo_real in alvos_reais:
                outras_fontes = [
                    f for f in fontes_atributos_extras.get(alvo_real, {}).get(attr_ob, [])
                    if f != hab_nome_ob
                ]
                if outras_fontes and bonus_ob:
                    detalhamento_bonus.setdefault(alvo_real, []).append({
                        "fonte": f"{hab_nome_ob} (já usa {attr_ob.upper()})",
                        "valor": bonus_ob,
                    })
                else:
                    _registrar_opcao_attr(alvo_real, attr_ob, hab_nome_ob)

    lista_ordenada = sorted(list(set_chaves))

    for nome_pericia in lista_ordenada:
        chave_base = "Ofício" if nome_pericia.startswith(
            "Ofício") else nome_pericia
        chave_base_safe = _garantir_chave_str(chave_base)
        dados_base = DADOS_PERICIAS.get(
            chave_base_safe, {"atributo": "int", "penalidade_armadura": False})

        info_antiga = ficha.pericias.get(nome_pericia, PericiaInfo())

        # Treinado: habilidades/origem, fixas da classe, OU escolha manual
        # validada no frontend (slots de classe/INT, requisito Luta/Pontaria)
        esta_treinado = (nome_pericia in pericias_extras) or (
            nome_pericia in fixas_classe) or (info_antiga.treino > 0)

        attr_padrao = str(dados_base.get("atributo", "int"))
        possiveis = [attr_padrao]
        # Ofícios podem usar qualquer atributo-chave (cada ofício é uma atividade)
        if nome_pericia.startswith("Ofício"):
            possiveis = ['for', 'des', 'con', 'int', 'sab', 'car']  # Ofício (atividade)
        if nome_pericia in opcoes_atributos_extras:
            for opt in opcoes_atributos_extras[nome_pericia]:
                if opt not in possiveis:
                    possiveis.append(opt)

        attr_final = attr_padrao
        if info_antiga.atributo_selecionado and info_antiga.atributo_selecionado in possiveis:
            attr_final = info_antiga.atributo_selecionado

        mod_attr = modificadores.get(attr_final, 0)

        bonus_treino = 0
        if esta_treinado:
            if nivel >= 15:
                bonus_treino = 6
            elif nivel >= 7:
                bonus_treino = 4
            else:
                bonus_treino = 2

        total_automatico = 0
        fontes_bonus: List[str] = []

        if nome_pericia in detalhamento_bonus:
            for item in detalhamento_bonus[nome_pericia]:
                val = int(item["valor"])
                total_automatico += val
                sinal = "+" if val >= 0 else ""
                fontes_bonus.append(f"{item['fonte']} ({sinal}{val})")

        bonus_attr_geral = bonus_por_atributo.get(attr_final, 0)
        if bonus_attr_geral != 0:
            total_automatico += bonus_attr_geral
            sinal = "+" if bonus_attr_geral >= 0 else ""
            fontes_bonus.append(f"Racial/Geral ({sinal}{bonus_attr_geral})")

        pericias_sem_pen_armadura = {
            p
            for h in ficha.habilidades
            for p in ((h.efeitos or {}).get("ignora_penalidade_armadura_pericias") or [])
            if isinstance(p, str)
        }
        penalidade_aplicada = 0
        # Regra p.153: perícias de agilidade (+Atletismo/natação) ou flag em dados_base
        if nome_pericia not in pericias_sem_pen_armadura:
            if dados_base.get("penalidade_armadura") or nome_pericia in PERICIAS_PENALIDADE_ARMADURA:
                penalidade_aplicada += penalidade_armadura
            # Regra p.152: não proficiente -> TODAS as perícias de FOR/DES sofrem
            elif _nao_prof_armadura and attr_final in ("for", "des"):
                penalidade_aplicada += penalidade_armadura

        if nome_pericia == "Furtividade" and penalidade_tamanho_furt != 0:
            penalidade_aplicada += penalidade_tamanho_furt
            fontes_bonus.append(f"Tamanho ({penalidade_tamanho_furt})")

        # Bônus condicionais com condição ATIVADA pelo jogador entram no total
        itens_cond = bonus_condicional.get(nome_pericia, [])
        condicoes_ativas = getattr(ficha, "condicoes_ativas", None) or []
        for item in itens_cond:
            if item.get("forcado") or (item.get("condicao_id") and item["condicao_id"] in condicoes_ativas):
                val = int(item["valor"])
                total_automatico += val
                sinal = "+" if val >= 0 else ""
                fontes_bonus.append(f"{item['fonte']} ({sinal}{val}, condição ativa)")

        # ── Engenhosidade (Kliren): soma INT na perícia escolhida ──
        engenhosidade_bonus = 0
        engenhosidade_pericia = getattr(ficha, "engenhosidade_pericia", None)
        if engenhosidade_pericia == nome_pericia:
            mod_int = modificadores.get("int", 0)
            engenhosidade_bonus = mod_int
            total_automatico += engenhosidade_bonus
            fontes_bonus.append(f"Engenhosidade (+{mod_int} INT)")

        sem_metade_nao_treinada = any(
            (h.efeitos or {}).get("sem_metade_nivel_nao_treinadas")
            for h in ficha.habilidades
        )
        bonus_nivel_efetivo = 0 if (sem_metade_nao_treinada and not esta_treinado) else bonus_metade_nivel

        # Herói dos Sete Instrumentos (Heróis de Arton): +1 em perícias não treinadas (+2 nv 7, +3 nv 15)
        if not esta_treinado and any(
            (h.efeitos or {}).get("bonus_pericia_nao_treinada_escalavel")
            for h in ficha.habilidades
        ):
            bonus_sete = 3 if nivel >= 15 else (2 if nivel >= 7 else 1)
            total_automatico += bonus_sete
            fontes_bonus.append(f"Herói dos Sete Instrumentos (+{bonus_sete})")

        # Defesa Armada (Heróis de Arton): +2 em Fortitude usando arma corpo a corpo de duas mãos
        if nome_pericia == "Fortitude" and any(
            (h.efeitos or {}).get("defesa_armada_duas_maos")
            for h in ficha.habilidades
        ):
            from .inventario import catalogo_do_item
            usa_2m_cac = any(
                it.equipado
                and (catalogo_do_item(it.nome) or {}).get("proposito") == "Corpo a Corpo"
                and (catalogo_do_item(it.nome) or {}).get("empunhadura") == "Duas Mãos"
                for it in ficha.inventario.equipamentos
            )
            if usa_2m_cac:
                total_automatico += 2
                fontes_bonus.append("Defesa Armada (+2)")

        # Armaduras de Heróis de Arton com bônus/penalidade passiva de perícia
        for it in ficha.inventario.equipamentos:
            if not it.equipado:
                continue
            it_low = (it.nome or "").strip().lower()
            if it_low == "cota de moedas" and nome_pericia == "Diplomacia":
                total_automatico += 2
                fontes_bonus.append("Cota de moedas (+2)")
            elif it_low == "armadura de engenhoqueiro goblin" and nome_pericia == "Furtividade":
                total_automatico -= 5
                fontes_bonus.append("Armadura de engenhoqueiro goblin (-5)")

        from .regras_opcionais_herois import contar_lesoes_ativas
        n_lesoes = contar_lesoes_ativas(ficha)
        penalidade_lesoes = -2 * n_lesoes if n_lesoes > 0 else 0
        if penalidade_lesoes != 0:
            fontes_bonus.append(f"Lesões ({n_lesoes}× –2)")

        total_final = bonus_nivel_efetivo + mod_attr + bonus_treino + \
            info_antiga.outros + total_automatico + penalidade_aplicada + engenhosidade_bonus + penalidade_lesoes

        # Bônus condicionais INATIVOS: linha informativa com total situacional
        for item in itens_cond:
            if item.get("condicao_id") and item["condicao_id"] in condicoes_ativas:
                continue
            sinal = "+" if item["valor"] >= 0 else ""
            fontes_bonus.append(
                item["fonte"] + ": " + sinal + str(item["valor"]) +
                " se " + item["condicao"] +
                " (não somado ao total base; total situacional: " +
                str(total_final + item["valor"]) + ")")

        # ═══ PILHA DE MODIFICADORES DA PERÍCIA ═══
        calc = StatCalculado(base=mod_attr, total=0)
        calc.fontes.append(FonteBonus(
            fonte=f"Atributo: {attr_final.upper()}", categoria="Atributo", valor=mod_attr
        ))
        calc.total = mod_attr

        if bonus_nivel_efetivo != 0:
            calc.adicionar_bonus(f"Nível (½ de {nivel})", "Nível", bonus_nivel_efetivo)
        if bonus_treino != 0:
            calc.adicionar_bonus("Treinamento", "Treino", bonus_treino)
        if info_antiga.outros != 0:
            calc.adicionar_bonus("Outros (manual)", "Outros", info_antiga.outros)
        for item in detalhamento_bonus.get(nome_pericia, []):
            calc.adicionar_bonus(item["fonte"], "Poder", int(item["valor"]))
        if bonus_attr_geral != 0:
            calc.adicionar_bonus("Bônus Geral", "Racial", bonus_attr_geral)
        if penalidade_aplicada != 0:
            calc.adicionar_bonus("Penalidade (Armadura/Tamanho)", "Penalidade", penalidade_aplicada)
        if penalidade_lesoes != 0:
            calc.adicionar_bonus(f"Lesões ({n_lesoes}× –2)", "Penalidade", penalidade_lesoes)
        if engenhosidade_bonus != 0:
            calc.adicionar_bonus("Engenhosidade", "Poder", engenhosidade_bonus)
        for item in itens_cond:
            if item.get("condicao_id") and item["condicao_id"] in condicoes_ativas:
                calc.adicionar_bonus(item["fonte"], "Condicional", int(item["valor"]))

        novas_pericias[nome_pericia] = PericiaInfo(
            treino=1 if esta_treinado else 0,
            bonus_nivel=bonus_nivel_efetivo,
            atributo_valor=mod_attr,
            outros=info_antiga.outros,
            total=total_final,
            bonus_automatico=total_automatico,
            atributo_selecionado=attr_final,
            atributos_possiveis=possiveis,
            fontes_atributos=fontes_atributos_extras.get(nome_pericia, {}),
            fontes_bonus=fontes_bonus,
            calculo=calc
        )

    ficha.pericias = novas_pericias
