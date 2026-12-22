from ..models import Personagem, Habilidade, FonteBonus
from ..dados_familiares import FAMILIARES_ARCANOS
from ..dados_progressao_magias import MAPA_SUBCLASSE_PARA_CLASSE
from .status import calcular_pv_pm
from .utils import calcular_modificador
from .custo_magia import eh_cura_luz
import logging

logger = logging.getLogger("RegrasT20")

def aplicar_poderes_arcanista(ficha: Personagem):
    ficha.combate.custo_arcano_metade = False
    """Processa todos os poderes de Arcanista e aplica efeitos."""
    logger.info("--- [8] Aplicando Poderes de Arcanista ---")
    
    # Verifica se é Arcanista
    classe_arcanista = None
    for c in ficha.classes:
        nome_classe = c.nome or ""
        nome_base = MAPA_SUBCLASSE_PARA_CLASSE.get(nome_classe, nome_classe)
        if nome_base == "Arcanista":
            classe_arcanista = c
            break
    
    if not classe_arcanista:
        return ficha
    
    subclasse = (classe_arcanista.subclasse or "").strip()
    
    # Reset de estados
    ficha.combate.custo_arcano_metade = False
    ficha.combate.fluxo_de_mana = False
    ficha.combate.foco_vital = False
    ficha.combate.reducao_pm_tipo = {}
    ficha.combate.bonus_dano_dado_tipo = {}
    ficha.combate.bonus_dano_magias = 0
    ficha.combate.cd_por_escola = {}
    ficha.combate.custo_por_escola = {}
    ficha.combate.cd_por_resistencia = {}
    
    # Determina atributo-chave
    if subclasse == "Feiticeiro":
        attr_chave = "carisma"
        mod_attr = calcular_modificador(ficha.atributos.carisma)
    else:  # Bruxo ou Mago
        attr_chave = "inteligencia"
        mod_attr = calcular_modificador(ficha.atributos.inteligencia)
    
    # Processa cada habilidade
    for hab in ficha.habilidades:
        nome = hab.nome
        efeitos = hab.efeitos or {}
        escolhas = hab.escolhas_aplicadas or {}
        
        # ═══════════════════════════════════════
        # PODERES DE ARCANISTA
        # ═══════════════════════════════════════
        
        # Alta Arcana (nível 20)
        if nome == "Alta Arcana" and classe_arcanista.nivel >= 20:
            ficha.combate.custo_arcano_metade = True
        
        # Arcano de Batalha
        elif nome == "Arcano de Batalha":
            ficha.combate.bonus_dano_magias += mod_attr
        
        # Aumento de Atributo: já aplicado em atributos.py antes de atualizar_status (garante PV/PM/CD corretos)
        elif nome == "Aumento de Atributo":
            pass
        
        # Conhecimento Mágico
        elif nome == "Conhecimento Mágico":
            # Apenas marca que aprende 2 magias (lógica externa)
            pass
        
        # Especialista em Escola
        elif nome == "Especialista em Escola":
            escola = escolhas.get("escola")
            if escola:
                atual = ficha.combate.cd_por_escola.get(escola, 0)
                ficha.combate.cd_por_escola[escola] = atual + 2
        
        # Mestre em Escola
        elif nome == "Mestre em Escola":
            escola = escolhas.get("escola")
            if escola:
                ficha.combate.custo_por_escola[escola] = ficha.combate.custo_por_escola.get(escola, 0) - 1
        
        # Familiar
        elif nome == "Familiar":
            familiar_escolhido = escolhas.get("familiar")
            if familiar_escolhido and familiar_escolhido in FAMILIARES_ARCANOS:
                ben = FAMILIARES_ARCANOS[familiar_escolhido]
                if not isinstance(hab.efeitos, dict):
                    hab.efeitos = {}
                if ben.get("descricao"):
                    hab.efeitos["familiar_efeito"] = ben["descricao"]
                if ben.get("deslocamento_natacao"):
                    nat_txt = f"Natação {ben['deslocamento_natacao']}m"
                    det = ficha.status.detalhes_deslocamento or ""
                    if nat_txt not in det:
                        ficha.status.detalhes_deslocamento = f"{det}, {nat_txt}".strip(", ")
                if ben.get("carga_bonus"):
                    hab.efeitos["carga_bonus"] = int(ben["carga_bonus"])
                    ficha.inventario.carga_maxima += int(ben["carga_bonus"])
                
                # Injeta habilidade_ativavel se presente (Coruja/Corvo/Asa-Assassina/Grifilho)
                if ben.get("habilidade_ativavel"):
                    hab.efeitos["habilidade_ativavel"] = ben["habilidade_ativavel"]
                
                # Sapo: soma mod_attr no PV
                if familiar_escolhido == "Sapo" and mod_attr > 0:
                    if ficha.status.pv_calc is None:
                        calcular_pv_pm(ficha)
                    ficha.status.pv_calc.adicionar_bonus(
                        fonte=f"Familiar: {familiar_escolhido}",
                        categoria="Poder",
                        valor=mod_attr
                    )
                    ficha.status.pv.maximo += mod_attr
                    if ficha.status.pv.atual > 0:
                        ficha.status.pv.atual += mod_attr
                
                # Borboleta: +1 CD Vontade
                elif familiar_escolhido == "Borboleta":
                    ficha.combate.cd_por_resistencia["Vontade"] = ficha.combate.cd_por_resistencia.get("Vontade", 0) + 1
                
                # Cobra: +1 CD Fortitude
                elif familiar_escolhido == "Cobra":
                    ficha.combate.cd_por_resistencia["Fortitude"] = ficha.combate.cd_por_resistencia.get("Fortitude", 0) + 1
                
                # Lagarto: +1 CD Reflexos
                elif familiar_escolhido == "Lagarto":
                    ficha.combate.cd_por_resistencia["Reflexos"] = ficha.combate.cd_por_resistencia.get("Reflexos", 0) + 1
                
                # Gato: Visão no Escuro + Furtividade
                elif familiar_escolhido == "Gato":
                    if "Visão no Escuro" not in ficha.status.sentidos:
                        ficha.status.sentidos.append("Visão no Escuro")
                    # +2 Furtividade injetado no card (lido por inicializar_pericias).
                    # Overwrite (nao acumula) para ser idempotente em recalc.
                    if not isinstance(hab.efeitos, dict):
                        hab.efeitos = {}
                    bpe = hab.efeitos.setdefault("bonus_pericia", {})
                    bpe["Furtividade"] = 2

                # Rato: usa atributo-chave em Fortitude no lugar de Constituição
                elif familiar_escolhido == "Rato":
                    if not isinstance(hab.efeitos, dict):
                        hab.efeitos = {}
                    from .custo_magia import obter_atributo_chave_magia
                    attr_arc = (obter_atributo_chave_magia(ficha, "Arcanista") or "").strip().lower()
                    mapa_3 = {"sabedoria": "sab", "carisma": "car", "inteligencia": "int"}
                    chave_attr = mapa_3.get(attr_arc) or ("car" if subclasse == "Feiticeiro" else "int")
                    pao = dict(hab.efeitos.get("pericia_atributo_opcao") or {})
                    pao["Fortitude"] = chave_attr
                    hab.efeitos["pericia_atributo_opcao"] = pao

                # Falcão: Imunidades
                elif familiar_escolhido == "Falcão":
                    if "Não pode ser surpreendido" not in ficha.status.imunidades:
                        ficha.status.imunidades.append("Não pode ser surpreendido")
                    if "Nunca fica desprevenido" not in ficha.status.imunidades:
                        ficha.status.imunidades.append("Nunca fica desprevenido")
                
                # Morcego: Percepção às cegas
                elif familiar_escolhido == "Morcego":
                    if "Percepção às cegas (curto)" not in ficha.status.sentidos:
                        ficha.status.sentidos.append("Percepção às cegas (curto)")
        
        # Fortalecimento Arcano
        elif nome == "Fortalecimento Arcano":
            bonus = 2 if ficha.combate.circulo_maximo >= 4 else 1
            ficha.combate.cd_magias += bonus
        
        # Poder Mágico
        elif nome == "Poder Mágico":
            bonus_pm = classe_arcanista.nivel
            if ficha.status.pm_calc is None:
                calcular_pv_pm(ficha)
            ficha.status.pm_calc.adicionar_bonus(
                fonte="Poder Mágico",
                categoria="Poder",
                valor=bonus_pm
            )
            ficha.status.pm.maximo += bonus_pm
            if ficha.status.pm.atual > 0:
                ficha.status.pm.atual += bonus_pm
        
        # Fluxo de Mana
        elif nome == "Fluxo de Mana":
            ficha.combate.fluxo_de_mana = True
        
        # Foco Vital
        elif nome == "Foco Vital":
            ficha.combate.foco_vital = True
        
        # Magia Pungente
        elif nome == "Magia Pungente":
            if not isinstance(hab.efeitos, dict):
                hab.efeitos = {}
            hab.efeitos["habilidade_ativavel"] = {
                "custo": 1,
                "acao": "Livre",
                "alcance": "Pessoal",
                "duracao": "Cena",
                "efeito": "+2 CD na próxima magia",
                "modificadores": [{"atributo": "cd_magias", "valor": 2}]
            }
        
        # Raio Arcano
        elif nome == "Raio Arcano":
            circulo = ficha.combate.circulo_maximo
            dado_base = "1d8"
            dado_bonus = f"+{circulo - 1}d8" if circulo > 1 else ""
            dano_total = f"{dado_base}{dado_bonus}"
            
            # Adiciona como ataque
            from ..models import Ataque
            ataque = Ataque(
                nome="Raio Arcano",
                bonus_ataque=f"+{mod_attr}",
                dano=dano_total,
                critico="x2",
                tipo="Essência",
                alcance="Curto",
                teste="Reflexos",
                especial="Reflexos reduz à metade"
            )
            ficha.combate.ataques.append(ataque)
        
        # Raio Poderoso
        elif nome == "Raio Poderoso":
            # Remove Raio Arcano antigo e adiciona versão melhorada
            ficha.combate.ataques = [a for a in ficha.combate.ataques if a.nome != "Raio Arcano"]
            circulo = ficha.combate.circulo_maximo
            dado_base = "1d12"
            dado_bonus = f"+{circulo - 1}d12" if circulo > 1 else ""
            dano_total = f"{dado_base}{dado_bonus}"
            
            from ..models import Ataque
            ataque = Ataque(
                nome="Raio Arcano",
                bonus_ataque=f"+{mod_attr}",
                dano=dano_total,
                critico="x2",
                tipo="Essência",
                alcance="Médio",
                teste="Reflexos",
                especial="Reflexos reduz à metade"
            )
            ficha.combate.ataques.append(ataque)
        
        # Raio Elemental
        elif nome == "Raio Elemental":
            # Marca que Raio Arcano pode causar dano elemental
            pass
    
    # Alta Arcana é habilidade de classe AUTOMÁTICA no 20º nível
    if classe_arcanista.nivel >= 20:
        ficha.combate.custo_arcano_metade = True

    # ── CD de magias: PILHA transparente (T20 p.173) ──
    # Fórmula: 10 + metade do nível do personagem + atributo-chave + bônus.
    import math as _math
    from ..models import StatCalculado as _SCcd
    cd_calc = _SCcd(base=10, total=10)
    nivel_pers = int(ficha.cabecalho.nivel_total or 1)
    metade_nivel = _math.floor(nivel_pers / 2)
    if metade_nivel:
        cd_calc.adicionar_bonus(
            fonte=f"Nível ({metade_nivel})", categoria="Nível",
            valor=metade_nivel)
    # Atributo-chave: Feiticeiro usa CAR, Bruxo/Mago usam INT
    mapa_attr = {
        "forca": "forca", "destreza": "destreza", "constituicao": "constituicao",
        "inteligencia": "inteligencia", "sabedoria": "sabedoria", "carisma": "carisma",
    }
    attr_chave_nome = "carisma" if subclasse == "Feiticeiro" else "inteligencia"
    mod_attr = calcular_modificador(getattr(ficha.atributos, attr_chave_nome, 0))
    if mod_attr:
        cd_calc.adicionar_bonus(
            fonte=f"Atributo: {attr_chave_nome.upper()}", categoria="Atributo",
            valor=mod_attr)
    if any(h.nome == "Fortalecimento Arcano" for h in ficha.habilidades):
        cd_calc.adicionar_bonus(
            fonte="Poder: Fortalecimento Arcano", categoria="Poder",
            valor=2 if (ficha.combate.circulo_maximo or 0) >= 4 else 1)
    for h in ficha.habilidades:
        ef_cd = h.efeitos or {}
        bonus_cd_arc = ef_cd.get("cd_magias_arcana_bonus")
        if isinstance(bonus_cd_arc, (int, float)) and bonus_cd_arc:
            cd_calc.adicionar_bonus(
                fonte=h.nome, categoria="Origem/Poder", valor=int(bonus_cd_arc))
    for b in ficha.status.buffs:
        if b.origem == "Magia Pungente" and b.atributo == "cd_magias":
            cd_calc.adicionar_bonus(
                fonte="Magia Pungente (ativa)", categoria="Poder", valor=b.valor)
    ficha.combate.cd_magias_calc = cd_calc
    ficha.combate.cd_magias = cd_calc.total

    # ═══════════════════════════════════════
    # LINHAGENS DO FEITICEIRO
    # ═══════════════════════════════════════
    
    if subclasse == "Feiticeiro":
        linhagem_draconica = any(h.nome == "Linhagem Dracônica" for h in ficha.habilidades)
        linhagem_feerica = any(h.nome == "Linhagem Feérica" for h in ficha.habilidades)
        heranca_aprimorada = any(h.nome == "Herança Aprimorada" for h in ficha.habilidades)
        heranca_superior = any(h.nome == "Herança Superior" for h in ficha.habilidades)
        
        # Linhagem Dracônica
        if linhagem_draconica:
            # Pega tipo de dano das escolhas
            tipo_dano = None
            for hab in ficha.habilidades:
                if hab.nome == "Linhagem Dracônica":
                    tipo_dano = (hab.escolhas_aplicadas or {}).get("tipo_dano")
                    break
            
            # Básica: +CAR no PV inicial + RD 5
            mod_car = calcular_modificador(ficha.atributos.carisma)
            if mod_car > 0:
                if ficha.status.pv_calc is None:
                    calcular_pv_pm(ficha)
                ficha.status.pv_calc.adicionar_bonus(
                    fonte="Linhagem Dracônica (básica)",
                    categoria="Poder",
                    valor=mod_car
                )
                ficha.status.pv.maximo += mod_car
                if ficha.status.pv.atual > 0:
                    ficha.status.pv.atual += mod_car
            
            if tipo_dano:
                rd_str = f"{tipo_dano} 5"
                if rd_str not in ficha.status.rd:
                    ficha.status.rd.append(rd_str)
            
            # Aprimorada/Superior: -1 PM e +1 dano por dado
            if heranca_aprimorada and tipo_dano:
                ficha.combate.reducao_pm_tipo[tipo_dano] = ficha.combate.reducao_pm_tipo.get(tipo_dano, 0) + 1
                ficha.combate.bonus_dano_dado_tipo[tipo_dano] = ficha.combate.bonus_dano_dado_tipo.get(tipo_dano, 0) + 1
            
            # Superior: dobra o bonus de Car nos PV (adicional +Car)
            if heranca_superior and mod_car > 0:
                if ficha.status.pv_calc is None:
                    calcular_pv_pm(ficha)
                ficha.status.pv_calc.adicionar_bonus(
                    fonte="Linhagem Dracônica (superior: dobra Car)",
                    categoria="Poder",
                    valor=mod_car)
                ficha.status.pv.maximo = ficha.status.pv_calc.total
                if ficha.status.pv.atual > 0:
                    ficha.status.pv.atual = min(
                        ficha.status.pv.atual + mod_car, ficha.status.pv.maximo)

            # Superior: imunidade ao tipo
            if heranca_superior and tipo_dano:
                imunidade_str = f"Imune a {tipo_dano}"
                if imunidade_str not in ficha.status.imunidades:
                    ficha.status.imunidades.append(imunidade_str)
        
        # Linhagem Feérica
        if linhagem_feerica:
            # Básica: +1 magia de 1º círculo
            if ficha.combate.magias_calc:
                ficha.combate.limite_magias = (ficha.combate.limite_magias or 3) + 1
            # Básica: treinado em Enganação. Injeta no card da Linhagem (padrão
            # Familiar); inicializar_pericias le 'pericia_treino' e marca treino.
            hab_feerica = next(
                (h for h in ficha.habilidades if h.nome == "Linhagem Feérica"), None)
            if hab_feerica is not None:
                if not isinstance(hab_feerica.efeitos, dict):
                    hab_feerica.efeitos = {}
                hab_feerica.efeitos["pericia_treino"] = ["Enganação"]
            
            # Aprimorada: +2 CD Encantamento/Ilusão, -1 PM
            if heranca_aprimorada:
                ficha.combate.cd_por_escola["Encantamento"] = ficha.combate.cd_por_escola.get("Encantamento", 0) + 2
                ficha.combate.cd_por_escola["Ilusão"] = ficha.combate.cd_por_escola.get("Ilusão", 0) + 2
                ficha.combate.custo_por_escola["Encantamento"] = ficha.combate.custo_por_escola.get("Encantamento", 0) - 1
                ficha.combate.custo_por_escola["Ilusão"] = ficha.combate.custo_por_escola.get("Ilusão", 0) - 1
            
            # Superior: +2 Carisma
            if heranca_superior:
                ficha.atributos.carisma += 2
                if "carisma" in ficha.atributos_calc:
                    ficha.atributos_calc["carisma"].adicionar_bonus(
                        fonte="Linhagem Feérica (superior)",
                        categoria="Poder",
                        valor=2
                    )
    
    # ── Linhagem Rubra (Tormenta) ──
    linhagem_rubra = any(h.nome == "Linhagem Rubra" for h in ficha.habilidades)
    if linhagem_rubra:
        qtd_tormenta = sum(1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)

        # Aprimorada: para cada poder da Tormenta, escolha 1 magia que passa
        # a custar -1 PM. Injetado como 'reducao_custo_magia' no card da
        # Linhagem (padrao lido por custo_magia.py).
        if heranca_aprimorada and qtd_tormenta > 0:
            hab_aprim = next(
                (h for h in ficha.habilidades if h.nome == "Herança Aprimorada"), None)
            if hab_aprim is not None:
                escolhas = hab_aprim.escolhas_aplicadas or {}
                magias_escolhidas = escolhas.get("magia_por_poder") or []
                if isinstance(magias_escolhidas, str):
                    magias_escolhidas = [magias_escolhidas]
                if magias_escolhidas:
                    hab_rubra = next(
                        (h for h in ficha.habilidades if h.nome == "Linhagem Rubra"), None)
                    if hab_rubra is not None:
                        if not isinstance(hab_rubra.efeitos, dict):
                            hab_rubra.efeitos = {}
                        hab_rubra.efeitos["reducao_custo_magia"] = {
                            "nomes": list(magias_escolhidas),
                            "valor": 1,
                        }

        # Superior: +4 PM para cada poder da Tormenta
        if heranca_superior and qtd_tormenta > 0:
            if ficha.status.pm_calc is None:
                calcular_pv_pm(ficha)
            ficha.status.pm_calc.adicionar_bonus(
                fonte=f"Linhagem Rubra (superior: {qtd_tormenta} poder(es) Tormenta)",
                categoria="Poder", valor=4 * qtd_tormenta)
            ficha.status.pm.maximo = ficha.status.pm_calc.total

    # ── Linhagem Abençoada (Deuses de Arton, Cap. 1, p. 33) ──
    linhagem_abencoada = any(h.nome == "Linhagem Abençoada" for h in ficha.habilidades)
    if linhagem_abencoada:
        hab_abenc = next((h for h in ficha.habilidades if h.nome == "Linhagem Abençoada"), None)
        if hab_abenc is not None:
            if not isinstance(hab_abenc.efeitos, dict):
                hab_abenc.efeitos = {}
            circulos_divinos = [1]
            if heranca_aprimorada:
                circulos_divinos = [1, 2, 3]
                hab_abenc.efeitos["linhagem_abencoada_aprimorada"] = True
            if heranca_superior:
                circulos_divinos = [1, 2, 3, 4, 5]
            hab_abenc.efeitos["circulos_divinos_feiticeiro"] = circulos_divinos
            hab_abenc.efeitos["poder_concedido_nivel_2"] = True

        # Básica: aprende 1 magia divina de 1º círculo
        if ficha.combate.magias_calc:
            ficha.combate.limite_magias = (ficha.combate.limite_magias or 3) + 1

        # Superior: +1 Sabedoria + 1 magia divina por círculo acessível (limitado por Sab)
        if heranca_superior:
            ficha.atributos.sabedoria += 1
            if "sabedoria" in ficha.atributos_calc:
                ficha.atributos_calc["sabedoria"].adicionar_bonus(
                    fonte="Linhagem Abençoada (superior)",
                    categoria="Poder",
                    valor=1,
                )
            if ficha.combate.magias_calc:
                sab_atual = max(0, getattr(ficha.atributos, "sabedoria", 0) or 0)
                if sab_atual > 0:
                    ficha.combate.limite_magias = (ficha.combate.limite_magias or 3) + min(5, sab_atual)

    # ═══════════════════════════════════════
    # ENVOLTO EM MISTÉRIO
    # ═══════════════════════════════════════
    
    if any(h.nome == "Envolto em Mistério" for h in ficha.habilidades):
        for pericia_nome in ["Enganação", "Intimidação"]:
            if pericia_nome in ficha.pericias:
                if not ficha.pericias[pericia_nome].fontes_bonus:
                    ficha.pericias[pericia_nome].fontes_bonus = []
                ficha.pericias[pericia_nome].fontes_bonus.append("Envolto em Mistério (+5 condicional)")
    
    # ═══════════════════════════════════════
    # 🧙 BRUXO: foco (RD 10, PV = metade dos seus)
    # ═══════════════════════════════════════
    
    if subclasse == "Bruxo":
        metade = ficha.status.pv.maximo // 2
        if ficha.combate.foco_pv_maximo != metade:
            ficha.combate.foco_pv_maximo = metade
            ficha.combate.foco_pv_atual = metade
        elif ficha.combate.foco_pv_atual > metade:
            ficha.combate.foco_pv_atual = metade
    else:
        ficha.combate.foco_pv_maximo = 0
        ficha.combate.foco_pv_atual = 0
    
    # Sincroniza atributos finais
    for attr_full, stat in ficha.atributos_calc.items():
        if hasattr(ficha.atributos, attr_full):
            setattr(ficha.atributos, attr_full, stat.total)
    
    return ficha


def _extrair_teste_resistencia(resistencia: str) -> str:
    res = (resistencia or "").strip()
    if not res:
        return "Automático"
    for per in ("Reflexos", "Fortitude", "Vontade"):
        if per.lower() in res.lower():
            return per
    return res.split()[0]


def sincronizar_ataques_magicos(ficha: Personagem):
    """Reconstrói ataques mágicos de forma idempotente:
    1) Raio Arcano (Arcanista, com Raio Poderoso / Raio Elemental)
    2) Todas as magias de dano do Grimório (ficha.combate.magias) com CD, custo em PM
       e bônus de dano mágico (ex.: Arcano de Batalha).
    """
    from ..models import Ataque
    from ..dados_magias import DADOS_MAGIAS
    from ..dados_progressao_magias import MAPA_SUBCLASSE_PARA_CLASSE
    from .custo_magia import calcular_custo_magia, calcular_cd_magia

    # 1) Remove ataques mágicos antigos (idempotência)
    ficha.combate.ataques = [
        a for a in ficha.combate.ataques
        if a.nome != "Raio Arcano" and not str(a.especial or "").startswith("Magia •")
    ]

    # 2) Sincroniza metadados de rolagem e adiciona magias de dano, cura e PV temp em combate.ataques
    import re as _re
    bonus_dano_mag = int(ficha.combate.bonus_dano_magias or 0)
    nomes_habs = {h.nome for h in (ficha.habilidades or [])}
    tem_cura_gentil = "Cura Gentil" in nomes_habs
    sem_devocao = not (ficha.cabecalho.deus or "").strip()
    tem_colegio_real = (
        ("Origem Regional: Estudante do Colégio Real" in nomes_habs or ficha.cabecalho.origem == "Estudante do Colégio Real")
        and sem_devocao
    )
    car_mod = int(ficha.atributos.carisma or 0)

    for m in (ficha.combate.magias or []):
        dados_m = DADOS_MAGIAS.get(m.nome) or {}
        if not m.rolagem and dados_m.get("rolagem"):
            m.rolagem = dict(dados_m["rolagem"])
        rol = m.rolagem or dados_m.get("rolagem")
        if not isinstance(rol, dict):
            continue
        tipo_rol = str(rol.get("tipo") or "").strip().lower()
        if tipo_rol not in ("dano", "cura", "pv_temp"):
            continue

        formula_base = str(rol.get("formula") or "").strip()
        if not formula_base:
            continue
        custo_pm = calcular_custo_magia(ficha, m).total

        if tipo_rol == "cura":
            bonus_cura_total = 0
            bonus_fixo_cura = 0
            bonus_por_dado = 0
            dano_fontes: List[str] = [f"Base ({m.nome}): {formula_base}"]
            if tem_cura_gentil and car_mod > 0:
                bonus_cura_total += car_mod
                bonus_fixo_cura += car_mod
                dano_fontes.append(f"Cura Gentil (Carisma): +{car_mod}")
            if tem_colegio_real:
                m_dados = _re.search(r"(\d+)d\d+", formula_base)
                qtd_dados_cura = int(m_dados.group(1)) if m_dados else 1
                bonus_col = 2 * qtd_dados_cura
                bonus_cura_total += bonus_col
                bonus_por_dado += 2
                dano_fontes.append(f"Estudante do Colégio Real (+2/dado × {qtd_dados_cura}): +{bonus_col}")
            if eh_cura_luz(m):
                for hab_mb in ficha.habilidades:
                    v_mb = (hab_mb.efeitos or {}).get("cura_luz_bonus_por_dado")
                    if v_mb:
                        m_d = _re.search(r"(\d+)d\d+", formula_base)
                        qtd_d = int(m_d.group(1)) if m_d else 1
                        bonus_cura_total += int(v_mb) * qtd_d
                        bonus_por_dado += int(v_mb)
                        dano_fontes.append(f"{hab_mb.nome} (+{int(v_mb)}/dado × {qtd_d}): +{int(v_mb) * qtd_d}")
                        break
            if "Aura Restauradora" in nomes_habs or any(
                (h.efeitos or {}).get("cura_bonus_por_dado_aura") for h in (ficha.habilidades or [])
            ):
                m_d = _re.search(r"(\d+)d\d+", formula_base)
                qtd_d = int(m_d.group(1)) if m_d else 1
                bonus_cura_total += qtd_d
                bonus_por_dado += 1
                dano_fontes.append(f"Aura Restauradora (+1/dado × {qtd_d}): +{qtd_d}")
            formula_final = f"{formula_base}+{bonus_cura_total}" if bonus_cura_total > 0 else formula_base
            dano_fontes.append(f"Total: {formula_final}")

            ficha.combate.ataques.append(Ataque(
                nome=m.nome,
                bonus_ataque="Cura",
                dano=formula_final,
                critico="-",
                tipo="Cura",
                alcance=m.alcance or dados_m.get("alcance") or "Toque",
                teste="Cura",
                especial=f"Magia • {m.circulo}º Círculo ({custo_pm} PM) • Cura",
                cd_fontes=["Magia de Cura — recupera PV diretamente (sem teste de resistência)."],
                dano_fontes=dano_fontes,
                cura_bonus_fixo=bonus_fixo_cura,
                cura_bonus_por_dado=bonus_por_dado,
            ))
            continue

        if tipo_rol == "pv_temp":
            dano_fontes = [f"Base ({m.nome}): {formula_base}", f"Total: {formula_base}"]
            ficha.combate.ataques.append(Ataque(
                nome=m.nome,
                bonus_ataque="PV Temp",
                dano=formula_base,
                critico="-",
                tipo="PV Temp",
                alcance=m.alcance or dados_m.get("alcance") or "Pessoal",
                teste="PV Temp",
                especial=f"Magia • {m.circulo}º Círculo ({custo_pm} PM) • PV Temporários",
                cd_fontes=["Magia de PV Temporários — concede PV temporários (não cumulativos)."],
                dano_fontes=dano_fontes,
            ))
            continue

        tipo_dano = str(rol.get("tipo_dano") or "Essência")
        tipo_dano_low = tipo_dano.strip().lower()
        bonus_por_dado_elem = 0
        fontes_elem: List[str] = []
        m_dados_mag = _re.search(r"(\d+)d\d+", formula_base)
        qtd_dados_mag = int(m_dados_mag.group(1)) if m_dados_mag else 1

        mapa_elem = getattr(ficha.combate, "bonus_dano_dado_tipo", None) or {}
        for k_elem, v_elem in mapa_elem.items():
            if k_elem and k_elem.strip().lower() == tipo_dano_low and int(v_elem or 0) > 0:
                b_el = int(v_elem) * qtd_dados_mag
                bonus_por_dado_elem += b_el
                fontes_elem.append(f"Linhagem Elemental ({k_elem}, +{int(v_elem)}/dado × {qtd_dados_mag}): +{b_el}")
        if tipo_dano_low == "frio":
            for hab_f in (ficha.habilidades or []):
                v_frio = (hab_f.efeitos or {}).get("bonus_dano_dado_frio")
                if v_frio:
                    b_fr = int(v_frio) * qtd_dados_mag
                    bonus_por_dado_elem += b_fr
                    fontes_elem.append(f"{hab_f.nome} (+{int(v_frio)}/dado × {qtd_dados_mag}): +{b_fr}")
                    break

        bonus_dano_total = bonus_dano_mag + bonus_por_dado_elem
        eh_arcana_mag = "arcan" in str(m.tipo or dados_m.get("tipo") or "").lower()
        if eh_arcana_mag and ("Origem Regional: Recruta Arcano" in nomes_habs or ficha.cabecalho.origem == "Recruta Arcano"):
            bonus_dano_total += 1
            fontes_elem.append("Origem Regional: Recruta Arcano (+1 dano arcano): +1")
        dano_final = f"{formula_base}+{bonus_dano_total}" if bonus_dano_total > 0 else formula_base
        res_txt = (m.resistencia or dados_m.get("resistencia") or "").strip()
        teste = _extrair_teste_resistencia(res_txt)
        cd = calcular_cd_magia(ficha, m) if (m.atributo_chave or "").strip() else int(ficha.combate.cd_magias or 10)

        # Auditoria da CD da magia
        cd_fontes: List[str] = []
        if teste != "Automático":
            if (m.atributo_chave or "").strip():
                nv_metade = (ficha.cabecalho.nivel_total or 1) // 2
                attr_cod = (m.atributo_chave or "").strip().lower()[:3]
                attr_nomes = {"for": "Força", "des": "Destreza", "con": "Constituição", "int": "Inteligência", "sab": "Sabedoria", "car": "Carisma"}
                attr_map = {
                    "for": ficha.atributos.forca, "des": ficha.atributos.destreza,
                    "con": ficha.atributos.constituicao, "int": ficha.atributos.inteligencia,
                    "sab": ficha.atributos.sabedoria, "car": ficha.atributos.carisma,
                }
                val_attr = attr_map.get(attr_cod, 0)
                cd_fontes.append("Base: 10")
                if nv_metade:
                    cd_fontes.append(f"Metade do nível: +{nv_metade}")
                cd_fontes.append(f"Atributo-chave ({attr_nomes.get(attr_cod, attr_cod.upper())}): {val_attr:+d}")
                extra_cd = cd - (10 + nv_metade + val_attr)
                if extra_cd:
                    cd_fontes.append(f"Poderes / Escola / Itens: {extra_cd:+d}")
            elif ficha.combate.cd_magias_calc:
                cd_fontes.append(f"Base: {ficha.combate.cd_magias_calc.base}")
                for b in ficha.combate.cd_magias_calc.fontes:
                    cd_fontes.append(f"{b.fonte}: {b.valor:+d}")
            else:
                cd_fontes.append(f"CD de Magias: {cd}")
            cd_fontes.append(f"Total: CD {cd}")

        # Auditoria dos dados de dano
        dano_fontes = [f"Base ({m.nome}): {formula_base}"]
        if bonus_dano_mag > 0:
            dano_fontes.append(f"Bônus de dano mágico (poderes/itens): +{bonus_dano_mag}")
        dano_fontes.extend(fontes_elem)
        dano_fontes.append(f"Total: {dano_final}")

        ficha.combate.ataques.append(Ataque(
            nome=m.nome,
            bonus_ataque="Auto" if teste == "Automático" else f"CD {cd}",
            dano=dano_final,
            critico="-",
            tipo=tipo_dano,
            alcance=m.alcance or dados_m.get("alcance") or "Curto",
            teste=teste,
            especial=f"Magia • {m.circulo}º Círculo ({custo_pm} PM) • {res_txt or 'Sem resistência'}",
            cd_fontes=cd_fontes,
            dano_fontes=dano_fontes,
        ))

    # 3) Raio Arcano (apenas se possuir o poder)
    if not any(h.nome == "Raio Arcano" for h in ficha.habilidades):
        return ficha

    classe_arcanista = None
    for c in ficha.classes:
        nome_base = MAPA_SUBCLASSE_PARA_CLASSE.get(c.nome or "", c.nome or "")
        if nome_base == "Arcanista":
            classe_arcanista = c
            break
    if not classe_arcanista:
        return ficha

    subclasse = (classe_arcanista.subclasse or "").strip()
    if subclasse == "Feiticeiro":
        mod_attr = calcular_modificador(ficha.atributos.carisma)
    else:
        mod_attr = calcular_modificador(ficha.atributos.inteligencia)

    circulo = ficha.combate.circulo_maximo or 0
    poderoso = any(h.nome == "Raio Poderoso" for h in ficha.habilidades)
    elemental = any(h.nome == "Raio Elemental" for h in ficha.habilidades)

    tipo_dado = "d12" if poderoso else "d8"
    alcance = "Médio" if poderoso else "Curto"
    qtd_dados = max(1, circulo)
    dano = f"{qtd_dados}{tipo_dado}"

    especial = "Reflexos reduz à metade"
    if elemental:
        especial += " • +1 PM: dano elemental (ácido/eletricidade/fogo/frio/trevas) + condição"

    ficha.combate.ataques.append(Ataque(
        nome="Raio Arcano",
        bonus_ataque=f"+{mod_attr}",
        dano=dano,
        critico="x2",
        tipo="Essência",
        alcance=alcance,
        teste="Reflexos",
        especial=especial,
        dano_fontes=[
            f"Círculo máximo ({qtd_dados} dado{'s' if qtd_dados > 1 else ''}): {qtd_dados}{tipo_dado}",
            *(["Raio Poderoso: dado sobe de d8 para d12"] if poderoso else []),
            f"Total: {dano}",
        ],
    ))
    return ficha

