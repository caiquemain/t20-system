import logging
from collections import Counter
from typing import Dict, List, Tuple
from ..models import Personagem, TamanhoEnum, StatCalculado
from ..dados_racas import DADOS_RACAS
from .utils import calcular_modificador

logger = logging.getLogger("RegrasT20")

MAPA_ATRIBUTOS = {
    'for': 'forca', 'des': 'destreza', 'con': 'constituicao',
    'int': 'inteligencia', 'sab': 'sabedoria', 'car': 'carisma'
}

ATRIBUTOS_VALIDOS = set(MAPA_ATRIBUTOS.values())


def _normalizar_chave_atributo(attr) -> str:
    if not attr:
        return ""
    short_key = str(attr).lower()[:3]
    return MAPA_ATRIBUTOS.get(short_key, str(attr).lower())


def obter_slots_raciais(ficha: Personagem) -> Tuple[List[int], Dict[str, int]]:
    """Retorna (slots_ordenados, padrao_fixo) para a regra opcional Raças Abertas.

    Unifica os modificadores fixos da raça (ou o líquido de base + chassi + tamanho
    para Golem Desperto, filtrando zeros) com as escolhas variáveis (ex.: +1xN).
    """
    raca_nome = ficha.cabecalho.raca
    dados_raca = DADOS_RACAS.get(raca_nome)
    if not dados_raca:
        return ([], {})

    liquido: Dict[str, int] = {}
    for attr, val in (dados_raca.get("attrs") or {}).items():
        full_key = _normalizar_chave_atributo(attr)
        if full_key in ATRIBUTOS_VALIDOS and val:
            liquido[full_key] = liquido.get(full_key, 0) + int(val)

    if raca_nome == "Golem Desperto":
        from ..dados_golem_desperto import (
            CHASSIS_GOLEM_DESPERTO,
            TAMANHOS_GOLEM_DESPERTO,
            normalizar_golem_config,
        )
        cfg = normalizar_golem_config(ficha.golem_config)
        chassi_info = CHASSIS_GOLEM_DESPERTO[cfg["chassi"]]
        tam_info = TAMANHOS_GOLEM_DESPERTO[cfg["tamanho"]]
        for attr, val in (chassi_info.get("attrs") or {}).items():
            full_key = _normalizar_chave_atributo(attr)
            if full_key in ATRIBUTOS_VALIDOS and val:
                liquido[full_key] = liquido.get(full_key, 0) + int(val)
        for attr, val in (tam_info.get("attrs") or {}).items():
            full_key = _normalizar_chave_atributo(attr)
            if full_key in ATRIBUTOS_VALIDOS and val:
                liquido[full_key] = liquido.get(full_key, 0) + int(val)
        qtd_escolhas = int(chassi_info.get("escolhas_attrs") or 0)
    else:
        qtd_escolhas = int(dados_raca.get("escolhas") or 0)

    padrao_fixo = {k: v for k, v in liquido.items() if v != 0}
    bonus_escolha = int(dados_raca.get("bonus_por_escolha", 1))
    slots = sorted(
        list(padrao_fixo.values()) + ([bonus_escolha] * max(0, qtd_escolhas)),
        reverse=True,
    )
    return (slots, padrao_fixo)


def validar_atributos_raciais_abertos(ficha: Personagem, slots: List[int]) -> Dict[str, int]:
    """Valida o mapa de Raças Abertas contra o multiconjunto de slots permitidos."""
    restantes = Counter(slots)
    validado: Dict[str, int] = {}
    for attr_raw, val_raw in (getattr(ficha, "atributos_raciais_abertos", None) or {}).items():
        full_key = _normalizar_chave_atributo(attr_raw)
        if full_key not in ATRIBUTOS_VALIDOS or full_key in validado:
            continue
        try:
            val = int(val_raw)
        except (TypeError, ValueError):
            continue
        if val == 0 or restantes[val] <= 0:
            continue
        validado[full_key] = val
        restantes[val] -= 1
    return validado


def _inicializar_atributos_calc(ficha: Personagem):
    """Copia os atributos base para a pilha de cálculo e reseta os totais."""
    if not ficha.atributos_calc:
        ficha.atributos_calc = {}
    
    for attr_full in MAPA_ATRIBUTOS.values():
        base_val = getattr(ficha.atributos_base, attr_full)
        if attr_full not in ficha.atributos_calc:
            ficha.atributos_calc[attr_full] = StatCalculado() # Usa o import implícito do models
        ficha.atributos_calc[attr_full].resetar(base_val)

def aplicar_bonus_atributos_raciais(ficha: Personagem):
    logger.info(f"--- [1] Aplicando Raça: {ficha.cabecalho.raca} ---")

    # 1. Inicializa a pilha com os valores base
    _inicializar_atributos_calc(ficha)
    
    # Reseta o objeto antigo de atributos para não acumular sujeira
    ficha.atributos = ficha.atributos_base.model_copy()
    ficha.status.deslocamento = 9.0

    raca_nome = ficha.cabecalho.raca
    dados_raca = DADOS_RACAS.get(raca_nome)
    ficha.modificadores_raciais = {}
    usa_racas_abertas = "racas_abertas" in (getattr(ficha, "regras_opcionais_ativas", None) or [])

    if dados_raca:
        # C. Tamanho e Deslocamento
        tamanho = dados_raca.get("tamanho", TamanhoEnum.MEDIO)
        ficha.descricao.tamanho = tamanho
        if "deslocamento" in dados_raca:
            ficha.status.deslocamento = dados_raca["deslocamento"]

        # D. Golem Desperto (Ameaças de Arton p. 134–135 / Mashin p. 160):
        #    normaliza configuração e aplica tamanho/deslocamento sempre.
        chassi_info = None
        tam_info = None
        if raca_nome == "Golem Desperto":
            from ..dados_golem_desperto import (
                CHASSIS_GOLEM_DESPERTO,
                TAMANHOS_GOLEM_DESPERTO,
                normalizar_golem_config,
            )
            cfg = normalizar_golem_config(ficha.golem_config)
            ficha.golem_config = cfg
            chassi_info = CHASSIS_GOLEM_DESPERTO[cfg["chassi"]]
            tam_info = TAMANHOS_GOLEM_DESPERTO[cfg["tamanho"]]
            ficha.descricao.tamanho = TamanhoEnum(tam_info["tamanho_enum"])
            ficha.status.deslocamento = float(chassi_info.get("deslocamento", 9))

        # A. Atributos Raciais (Raças Abertas vs Padrão)
        if usa_racas_abertas:
            slots, padrao_fixo = obter_slots_raciais(ficha)
            if slots:
                mapa_aberto_raw = getattr(ficha, "atributos_raciais_abertos", None)
                if mapa_aberto_raw:
                    aplicar_map = validar_atributos_raciais_abertos(ficha, slots)
                    fonte_label = f"Raça Aberta: {raca_nome}"
                else:
                    # Fallback seguro quando a regra está ligada sem distribuição explícita
                    aplicar_map = padrao_fixo
                    fonte_label = f"Raça: {raca_nome}"
                for full_key, val in aplicar_map.items():
                    if full_key in ficha.atributos_calc:
                        ficha.atributos_calc[full_key].adicionar_bonus(
                            fonte=fonte_label,
                            categoria="Racial",
                            valor=int(val),
                        )
                        ficha.modificadores_raciais[full_key] = int(val)
        else:
            if "attrs" in dados_raca:
                for attr, val in dados_raca["attrs"].items():
                    if not attr:
                        continue
                    full_key = _normalizar_chave_atributo(attr)
                    if full_key in ficha.atributos_calc:
                        ficha.atributos_calc[full_key].adicionar_bonus(
                            fonte=f"Raça: {raca_nome}",
                            categoria="Racial",
                            valor=int(val)
                        )
                        ficha.modificadores_raciais[full_key] = int(val)

            if chassi_info and tam_info:
                for attr, val in (chassi_info.get("attrs") or {}).items():
                    full_key = _normalizar_chave_atributo(attr)
                    if full_key in ficha.atributos_calc and val:
                        ficha.atributos_calc[full_key].adicionar_bonus(
                            fonte=f"Chassi: {chassi_info['nome']}",
                            categoria="Racial",
                            valor=int(val),
                        )
                        ficha.modificadores_raciais[full_key] = ficha.modificadores_raciais.get(full_key, 0) + int(val)

                for attr, val in (tam_info.get("attrs") or {}).items():
                    full_key = _normalizar_chave_atributo(attr)
                    if full_key in ficha.atributos_calc and val:
                        ficha.atributos_calc[full_key].adicionar_bonus(
                            fonte=f"Tamanho: {tam_info['nome']}",
                            categoria="Racial",
                            valor=int(val),
                        )
                        ficha.modificadores_raciais[full_key] = ficha.modificadores_raciais.get(full_key, 0) + int(val)

        # B. Escolhas Variáveis: agora em aplicar_escolhas_atributos_raciais
        #    (roda DEPOIS de calcular_atributos_finais, senão o rebuild apaga)

        # E. Suraggel Variante — Herança de Al-Gazara (Deuses de Arton, p. 36):
        #    +1 em um atributo aleatório definido em suraggel_config.escolhas.atributo.
        if raca_nome in ("Suraggel (Aggelus)", "Suraggel (Sulfure)"):
            from ..dados_suraggel_variantes import (
                normalizar_suraggel_config,
                obter_heranca_suraggel_ativa,
            )
            heranca_sg = obter_heranca_suraggel_ativa(ficha)
            if heranca_sg and heranca_sg["id"] == "al_gazara":
                cfg_sg = normalizar_suraggel_config(getattr(ficha, "suraggel_config", None))
                attr_alg = cfg_sg["escolhas"].get("atributo")
                if attr_alg and attr_alg in ficha.atributos_calc:
                    ficha.atributos_calc[attr_alg].adicionar_bonus(
                        fonte="Herança de Al-Gazara",
                        categoria="Racial",
                        valor=1,
                    )
                    ficha.modificadores_raciais[attr_alg] = ficha.modificadores_raciais.get(attr_alg, 0) + 1

    return ficha


def calcular_atributos_finais(ficha: Personagem):
    logger.info("--- [2.5] Calculando Atributos Finais ---")
    
    for hab in ficha.habilidades:
        efeitos = (hab.efeitos or {}).copy()
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        mods = efeitos.get("atributo_bonus")

        if mods:
            # Correção de segurança para listas
            if isinstance(mods, list):
                temp_mods = {}
                for item in mods:
                    if isinstance(item, str) and item:
                        temp_mods[item] = temp_mods.get(item, 0) + 1
                mods = temp_mods

            if isinstance(mods, dict):
                for attr_short, valor in mods.items():
                    attr_full = MAPA_ATRIBUTOS.get(attr_short, attr_short)

                    # Exceção específica de regra do T20
                    if (hab.fonte == "Habilidade: Deformidade" and attr_short == "car" and int(valor) < 0):
                        continue

                    if attr_full in ficha.atributos_calc:
                        ficha.atributos_calc[attr_full].adicionar_bonus(
                            fonte=f"Poder: {hab.nome}",
                            categoria="Poder",
                            valor=int(valor)
                        )

        if "tamanho" in efeitos:
            try:
                ficha.descricao.tamanho = TamanhoEnum(efeitos["tamanho"])
            except ValueError:
                pass

    # Aumento de Atributo por escolha. Duas entradas validas:
    #  (a) efeitos traz "atributo_bonus_escolha": valor do catalogo;
    #  (b) teste/motor so passa escolhas_aplicadas = {"atributo": "forca"},
    #      caso em que assumimos +1 se o nome for "Aumento de Atributo".
    # Arcanista tem tratamento proprio em poderes_arcanista.py — pular.
    # --- REGRA OPCIONAL: IDADES VARIADAS (Heróis de Arton, p. 288–291) ---
    usa_idades_variadas = "idades_variadas" in (getattr(ficha, "regras_opcionais_ativas", None) or [])
    faixa_variada = None
    bloqueia_fisico = False
    if usa_idades_variadas:
        from .regras_opcionais_herois import resolver_faixa_etaria_variada
        from ..dados_regras_opcionais_herois import DADOS_IDADES_VARIADAS
        faixa_variada = resolver_faixa_etaria_variada(ficha)
        ficha.descricao.faixa_etaria = faixa_variada
        bloqueia_fisico = bool((DADOS_IDADES_VARIADAS.get(faixa_variada) or {}).get("bloqueia_aumento_fisico"))

    nivel_char = int(getattr(ficha.cabecalho, "nivel_total", 1) or 1)
    limite_aumento_patamar = 1 if nivel_char <= 4 else (2 if nivel_char <= 10 else (3 if nivel_char <= 16 else 4))
    contagem_aumento: Dict[str, int] = {}

    for hab in ficha.habilidades:
        efeitos = (hab.efeitos or {}).copy()
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        tipo = hab.tipo or ""
        if "Arcanista" in tipo and hab.nome != "Aumento de Atributo":
            continue

        attr_escolhido = efeitos.get("atributo")
        if not attr_escolhido:
            continue

        valor = efeitos.get("atributo_bonus_escolha")
        if valor is None:
            if hab.nome == "Aumento de Atributo":
                valor = 1
            else:
                continue

        attr_full = MAPA_ATRIBUTOS.get(str(attr_escolhido).lower()[:3], attr_escolhido)
        if bloqueia_fisico and hab.nome == "Aumento de Atributo" and attr_full in ("forca", "destreza", "constituicao"):
            continue
        if hab.nome == "Aumento de Atributo":
            if contagem_aumento.get(attr_full, 0) >= limite_aumento_patamar:
                continue
            contagem_aumento[attr_full] = contagem_aumento.get(attr_full, 0) + 1
        if attr_full in ficha.atributos_calc:
            ficha.atributos_calc[attr_full].adicionar_bonus(
                fonte=f"Poder: {hab.nome}",
                categoria="Poder",
                valor=int(valor)
            )

    if usa_idades_variadas:
        from ..dados_regras_opcionais_herois import DADOS_IDADES_VARIADAS
        mods_idade = dict((DADOS_IDADES_VARIADAS.get(faixa_variada or "Adulto") or {}).get("mod_atributos") or {})
        ficha.modificadores_envelhecimento = mods_idade
        for attr_full, val_env in mods_idade.items():
            if attr_full in ficha.atributos_calc:
                ficha.atributos_calc[attr_full].adicionar_bonus(
                    fonte=f"Idades Variadas ({faixa_variada})",
                    categoria="Envelhecimento",
                    valor=val_env,
                )
    else:
        # --- ENVELHECIMENTO (T20 JdA p.108) ---
        # Maduro (45 anos; x2 Anão/Qareen; x5 Dahllan/Elfo/Golem/Osteon/Sílfide): For/Des/Con -1, Int/Sab/Car +1
        # Velho  (70 anos; cumulativo): For/Des/Con -3, Int/Sab/Car +2
        _MULT_LONGEVIDADE = {
            "Anão": 2, "Qareen": 2, "Lâmia": 2, "Salamandra": 2,
            "Dahllan": 5, "Elfo": 5, "Elfo-do-Gelo": 5, "Golem": 5, "Golem Desperto": 5, "Mashin": 5, "Osteon": 5, "Sílfide": 5,
        }
        _MODS_FAIXA = {
            "Maduro": {"forca": -1, "destreza": -1, "constituicao": -1, "inteligencia": 1, "sabedoria": 1, "carisma": 1},
            "Velho": {"forca": -3, "destreza": -3, "constituicao": -3, "inteligencia": 2, "sabedoria": 2, "carisma": 2},
        }
        raca_env = (ficha.cabecalho.raca or "").strip()
        mult_env = _MULT_LONGEVIDADE.get(raca_env, 1)
        faixa = getattr(ficha.descricao, "faixa_etaria", "Adulto") or "Adulto"
        idade_val = getattr(ficha.descricao, "idade", None)
        if isinstance(idade_val, int) and idade_val > 0:
            if idade_val >= 70 * mult_env:
                faixa = "Velho"
            elif idade_val >= 45 * mult_env:
                faixa = "Maduro"
            else:
                faixa = "Adulto"
            ficha.descricao.faixa_etaria = faixa

        if faixa in _MODS_FAIXA:
            ficha.modificadores_envelhecimento = dict(_MODS_FAIXA[faixa])
            for attr_full, val_env in _MODS_FAIXA[faixa].items():
                if attr_full in ficha.atributos_calc:
                    ficha.atributos_calc[attr_full].adicionar_bonus(
                        fonte=f"Envelhecimento ({faixa})",
                        categoria="Envelhecimento",
                        valor=val_env,
                    )
        else:
            ficha.modificadores_envelhecimento = {}

    # --- PERDA DE CARISMA POR PODERES DA TORMENTA (T20 JdA p.136) ---
    # 1º poder = -1 Car; para cada 2 outros poderes, -1 Car adicional.
    # Afinidade com a Tormenta: o 1º poder da Tormenta não conta para perda de Carisma.
    qtd_tormenta_car = sum(
        1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo
    )
    tem_afinidade = any(
        (h.efeitos or {}).get("primeiro_poder_tormenta_sem_perda_car")
        or (h.nome or "") == "Afinidade com a Tormenta"
        for h in ficha.habilidades
    )
    qtd_efetiva_car = max(0, qtd_tormenta_car - (1 if tem_afinidade else 0))
    if qtd_efetiva_car > 0 and "carisma" in ficha.atributos_calc:
        perda_car = (qtd_efetiva_car + 1) // 2
        ficha.atributos_calc["carisma"].adicionar_bonus(
            fonte=f"Poderes da Tormenta ({qtd_tormenta_car})",
            categoria="Tormenta",
            valor=-perda_car,
        )

    # --- ACESSÓRIOS MÁGICOS DE ATRIBUTO (T20 JdA p.333, 342–345) ---
    # Bônus de itens na mesma característica não se acumulam — usa apenas o maior.
    from ..dados_recompensas import ACESSORIOS_MAGICOS
    _acess_lower = {k.lower(): (k, v) for k, v in ACESSORIOS_MAGICOS.items()}
    melhor_attr_item = {}
    for it in (getattr(ficha.inventario, "equipamentos", None) or []):
        if not it.equipado:
            continue
        par = _acess_lower.get((it.nome or "").strip().lower())
        if not par:
            continue
        nome_canon, dados_ac = par
        for attr_full, val_ac in (dados_ac.get("efeitos", {}).get("bonus_atributo") or {}).items():
            prev = melhor_attr_item.get(attr_full)
            if prev is None or val_ac > prev[1]:
                melhor_attr_item[attr_full] = (nome_canon, int(val_ac))
    for attr_full, (nome_canon, val_ac) in melhor_attr_item.items():
        if attr_full in ficha.atributos_calc and val_ac:
            ficha.atributos_calc[attr_full].adicionar_bonus(
                fonte=f"Item Mágico: {nome_canon}",
                categoria="Item",
                valor=val_ac,
            )

    # Dons do Duende (Heróis de Arton, p. 9): +1 em dois atributos DIFERENTES
    # (não pode colocar +2 no mesmo atributo; Natureza Animal soma separadamente).
    for hab in ficha.habilidades:
        efeitos = (hab.efeitos or {}).copy()
        esc = hab.escolhas_aplicadas or {}
        if efeitos.get("atributos_diferentes_escolha") or hab.nome == "Dons":
            escolhidos_raw = []
            if isinstance(esc.get("atributos"), list):
                escolhidos_raw.extend(esc["atributos"])
            for k in ("atributo_1", "atributo_2"):
                if esc.get(k):
                    escolhidos_raw.append(esc[k])
            vistos_dons = set()
            for attr_raw in escolhidos_raw:
                attr_full = MAPA_ATRIBUTOS.get(str(attr_raw).lower()[:3], str(attr_raw).lower())
                if attr_full in ficha.atributos_calc and attr_full not in vistos_dons:
                    vistos_dons.add(attr_full)
                    ficha.atributos_calc[attr_full].adicionar_bonus(
                        fonte=f"Poder: {hab.nome}",
                        categoria="Racial",
                        valor=1,
                    )
                    if len(vistos_dons) >= int(efeitos.get("atributos_diferentes_escolha") or 2):
                        break

    # --- CONDIÇÕES BESTIÁRIO: LICANTROPIA & DIETA DE SANGUE (VAMPIRO) ---
    conds_ativos_attr = {str(c).strip() for c in (getattr(ficha, "condicoes_ativas", None) or [])}
    if "licantropia_hibrida" in conds_ativos_attr or "licantropia_lupina" in conds_ativos_attr:
        if "forca" in ficha.atributos_calc:
            ficha.atributos_calc["forca"].adicionar_bonus(
                fonte="Licantropia (Forma Híbrida/Lupina)",
                categoria="Condição",
                valor=2,
            )
    if "vampiro_dieta_monstro" in conds_ativos_attr:
        if "forca" in ficha.atributos_calc:
            ficha.atributos_calc["forca"].adicionar_bonus(
                fonte="Dieta de Sangue (Monstro)",
                categoria="Condição",
                valor=1,
            )
    if "licantropia_lupina" in conds_ativos_attr or "sit:forma_de_lobo:forma_lobo" in conds_ativos_attr:
        ficha.descricao.tamanho = TamanhoEnum.MEDIO
    if "sit:forma_de_morcego:forma_morcego" in conds_ativos_attr:
        ficha.descricao.tamanho = TamanhoEnum.MINUSCULO

    # --- SINCRONIZAÇÃO FINAL (Compatibilidade com Frontend) ---
    # Copia os totais calculados para o objeto 'atributos' que o frontend já lê
    for attr_full, stat in ficha.atributos_calc.items():
        if hasattr(ficha.atributos, attr_full):
            setattr(ficha.atributos, attr_full, stat.total)

def aplicar_escolhas_atributos_raciais(ficha: Personagem):
    """Escolhas variáveis de atributos raciais (Humano/Lefou/Osteon/Sereia/Meio-Elfo/Vampiro: +1xN).

    Deve rodar DEPOIS de calcular_atributos_finais: o rebuild do
    atributos_calc apagava bônus aplicados antes dele.
    """
    usa_racas_abertas = "racas_abertas" in (getattr(ficha, "regras_opcionais_ativas", None) or [])
    if usa_racas_abertas and getattr(ficha, "atributos_raciais_abertos", None):
        return
    raca_nome = ficha.cabecalho.raca
    dados_raca = DADOS_RACAS.get(raca_nome) or {}
    max_escolhas = int(dados_raca.get("escolhas") or 0)
    if raca_nome == "Golem Desperto":
        from ..dados_golem_desperto import CHASSIS_GOLEM_DESPERTO, normalizar_golem_config
        cfg_g = normalizar_golem_config(ficha.golem_config)
        max_escolhas = int(CHASSIS_GOLEM_DESPERTO[cfg_g["chassi"]].get("escolhas_attrs") or 0)
        if max_escolhas <= 0:
            return
    elif dados_raca and "escolhas" in dados_raca and max_escolhas <= 0:
        return
    bonus = int(dados_raca.get("bonus_por_escolha", 1))
    exceto_raw = dados_raca.get("escolhas_exceto") or []
    exceto = {MAPA_ATRIBUTOS.get(str(x).lower()[:3], str(x).lower()) for x in exceto_raw}
    vistos = set()
    for key_escolha in ficha.escolhas_atributos_raciais or []:
        # Normaliza chave curta ('for') -> chave do modelo ('forca')
        chave = MAPA_ATRIBUTOS.get(str(key_escolha).lower()[:3], str(key_escolha).lower())
        if chave not in ficha.atributos_calc or chave in exceto or chave in vistos:
            continue
        vistos.add(chave)
        ficha.atributos_calc[chave].adicionar_bonus(
            fonte=f"Escolha Racial ({raca_nome})",
            categoria="Racial",
            valor=bonus
        )
        prev = ficha.modificadores_raciais.get(chave, 0)
        ficha.modificadores_raciais[chave] = prev + bonus
        # Reflete no total final (o rebuild já passou)
        setattr(ficha.atributos, chave, getattr(ficha.atributos, chave, 0) + bonus)
        if max_escolhas > 0 and len(vistos) >= max_escolhas:
            break
