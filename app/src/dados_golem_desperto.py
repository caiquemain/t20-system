# -*- coding: utf-8 -*-
"""Catálogo oficial do Golem Desperto (Ameaças de Arton v1.0, p. 134–135 e Mashin p. 160)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

FONTE_GOLEM_DESPERTO = "Ameaças de Arton"

BASE_ATTRS_GOLEM_DESPERTO: Dict[str, int] = {"for": 1, "car": -1}

ELEMENTOS_GOLEM: Dict[str, Dict[str, str]] = {
    "agua": {"nome": "Água", "dano": "Frio"},
    "ar": {"nome": "Ar", "dano": "Eletricidade"},
    "fogo": {"nome": "Fogo", "dano": "Fogo"},
    "terra": {"nome": "Terra", "dano": "Ácido"},
}

CHASSIS_GOLEM_DESPERTO: Dict[str, Dict[str, Any]] = {
    "barro": {
        "nome": "Barro",
        "attrs": {"con": 2},
        "escolhas_attrs": 0,
        "deslocamento": 9,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": [],
        "imunidades": [],
        "rd": [],
        "fontes_bloqueadas": [],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "ignora_terreno_dificil": True,
        "descricao": (
            "Constituição +2. Seu deslocamento não é afetado por terreno difícil e você passa "
            "automaticamente em testes de Acrobacia para passar por espaços apertados. Se permanecer "
            "mais de um dia sem contato com água, você não recupera PM com descanso até voltar para a água."
        ),
    },
    "bronze": {
        "nome": "Bronze",
        "attrs": {},
        "escolhas_attrs": 2,
        "deslocamento": 9,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": ["armadura", "carga"],
        "imunidades": [],
        "rd": [],
        "fontes_bloqueadas": [],
        "tamanho_fixo": None,
        "armadura_acoplada": False,
        "descricao": (
            "+1 em dois atributos a sua escolha. Seu deslocamento não é reduzido por armaduras pesadas "
            "ou excesso de carga. Sua armadura não é acoplada ao seu corpo; você pode removê-la e "
            "colocá-la no tempo normal, mas ela conta em seu limite de itens vestidos."
        ),
    },
    "carne": {
        "nome": "Carne",
        "attrs": {"con": 2, "for": 1, "car": -1},
        "escolhas_attrs": 0,
        "deslocamento": 6,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": ["armadura", "carga"],
        "imunidades": ["metamorfose", "trevas"],
        "rd": [],
        "fontes_bloqueadas": ["elemental:agua", "elemental:fogo", "vapor"],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "descricao": (
            "Constituição +2, Força +1, Carisma –1. Seu deslocamento é 6m, mas não é reduzido por uso "
            "de armadura ou excesso de carga. Você recebe imunidade a metamorfose e trevas, mas não pode "
            "escolher elemental (água ou fogo) ou vapor como fonte de energia, e dano mágico de fogo e "
            "frio o deixa lento por 1d4 rodadas."
        ),
    },
    "espelhos": {
        "nome": "Espelhos",
        "attrs": {"car": 2, "sab": 1, "con": -1},
        "escolhas_attrs": 0,
        "deslocamento": 9,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": [],
        "imunidades": [],
        "rd": [],
        "fontes_bloqueadas": [],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "custo_pm": 1,
        "descricao": (
            "Carisma +2, Sabedoria +1, Constituição –1. Quando uma criatura em alcance curto usa uma "
            "habilidade de classe que você possa ver, você pode gastar 1 PM para copiar essa habilidade. "
            "Até o fim do seu próximo turno, você pode usá-la como uma habilidade de raça (usando Carisma "
            "se depender de atributo). Se copiar outra habilidade, perde a anterior."
        ),
    },
    "ferro": {
        "nome": "Ferro",
        "attrs": {"for": 1, "con": 1},
        "escolhas_attrs": 0,
        "deslocamento": 6,
        "defesa_bonus": 2,
        "penalidade_armadura": -2,
        "imunidade_penalidade_mov": ["armadura", "carga"],
        "imunidades": [],
        "rd": [],
        "fontes_bloqueadas": [],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "descricao": (
            "Força +1 e Constituição +1. Seu deslocamento é 6m, mas não é reduzido por uso de armadura "
            "ou excesso de carga. Você recebe +2 na Defesa, mas possui penalidade de armadura –2."
        ),
    },
    "gelo_eterno": {
        "nome": "Gelo Eterno",
        "attrs": {"con": 2},
        "escolhas_attrs": 0,
        "deslocamento": 6,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": ["armadura", "carga"],
        "imunidades": ["frio"],
        "rd": ["fogo 10"],
        "fontes_bloqueadas": ["elemental:fogo", "vapor"],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "descricao": (
            "Constituição +2. Seu deslocamento é 6m, mas não é reduzido por uso de armadura ou excesso "
            "de carga. Você recebe imunidade a frio e redução de fogo 10, mas não pode escolher elemental "
            "(fogo) ou vapor como sua fonte de energia."
        ),
    },
    "pedra": {
        "nome": "Pedra",
        "attrs": {"con": 2},
        "escolhas_attrs": 0,
        "deslocamento": 6,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": ["armadura", "carga"],
        "imunidades": [],
        "rd": ["corte 5", "fogo 5", "perfuração 5"],
        "fontes_bloqueadas": [],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "nao_pode_correr": True,
        "descricao": (
            "Constituição +2. Você não pode correr e seu deslocamento é 6m, mas não é reduzido por uso "
            "de armadura ou excesso de carga. Você recebe redução de corte, fogo e perfuração 5."
        ),
    },
    "sucata": {
        "nome": "Sucata",
        "attrs": {"for": 1, "con": 1},
        "escolhas_attrs": 0,
        "deslocamento": 6,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": ["armadura", "carga"],
        "imunidades": [],
        "rd": [],
        "fontes_bloqueadas": [],
        "tamanho_fixo": None,
        "armadura_acoplada": True,
        "descricao": (
            "Força +1 e Constituição +1. Seu deslocamento é 6m, mas não é reduzido por uso de armadura "
            "ou excesso de carga. Quando recebe cuidados prolongados com a perícia Ofício (artesão), sua "
            "recuperação de PV aumenta em +2 por nível nesse dia (em vez de +1)."
        ),
    },
    "mashin": {
        "nome": "Mashin",
        "attrs": {},
        "escolhas_attrs": 2,
        "deslocamento": 9,
        "defesa_bonus": 0,
        "penalidade_armadura": 0,
        "imunidade_penalidade_mov": [],
        "imunidades": [],
        "rd": [],
        "fontes_bloqueadas": [],
        "tamanho_fixo": "medio",
        "armadura_acoplada": True,
        "pericias_escolha": 2,
        "descricao": (
            "Golens especiais criados com técnicas tamuranianas (Ameaças de Arton, p. 160). "
            "+1 em dois atributos a sua escolha, sempre Médio. Você se torna treinado em duas perícias "
            "a sua escolha e pode substituir uma dessas perícias por uma Maravilha Mecânica."
        ),
    },
}

FONTES_ENERGIA_GOLEM: Dict[str, Dict[str, Any]] = {
    "alquimica": {
        "nome": "Alquímica",
        "requer_elemento": False,
        "imunidades": [],
        "descricao": (
            "Uma mistura alquímica gera a energia necessária à sua vida. Você pode gastar uma ação padrão "
            "para ingerir um item alquímico qualquer; se fizer isso, recupera 1 PM."
        ),
    },
    "elemental": {
        "nome": "Elemental",
        "requer_elemento": True,
        "elementos": ELEMENTOS_GOLEM,
        "imunidades": [],
        "descricao": (
            "Você possui um espírito elemental preso em seu corpo. Escolha entre água (frio), ar "
            "(eletricidade), fogo (fogo) e terra (ácido). Você é imune a dano desse tipo. Se fosse sofrer "
            "dano mágico desse tipo, em vez disso cura PV em quantidade igual à metade do dano."
        ),
    },
    "sagrada": {
        "nome": "Sagrada",
        "requer_elemento": False,
        "magia_divina_1_circulo": True,
        "imunidades": [],
        "descricao": (
            "Você foi animado por um texto ou símbolo sagrado depositado em seu corpo. Você pode lançar "
            "uma magia divina de 1º círculo a sua escolha (atributo-chave Sabedoria). Caso aprenda "
            "novamente essa magia, seu custo diminui em –1 PM."
        ),
    },
    "vapor": {
        "nome": "Vapor",
        "requer_elemento": False,
        "imunidades": ["fogo"],
        "descricao": (
            "Seu corpo é movido por vapor e engrenagens. Você é imune a dano de fogo; se fosse sofrer dano "
            "desse tipo, em vez disso seu deslocamento aumenta em 4,5m por 1 rodada. Entretanto, dano de "
            "frio deixa-o lento por 1 rodada. Você pode gastar uma ação padrão e PM para soprar um jato "
            "de vapor escaldante em um cone de 4,5m (1d6 fogo/PM e em chamas, Ref CD Con reduz à metade)."
        ),
    },
}

TAMANHOS_GOLEM_DESPERTO: Dict[str, Dict[str, Any]] = {
    "pequeno": {
        "nome": "Pequeno",
        "tamanho_enum": "Pequeno",
        "attrs": {"des": 1},
        "descricao": "Tamanho Pequeno. Destreza +1.",
    },
    "medio": {
        "nome": "Médio",
        "tamanho_enum": "Médio",
        "attrs": {},
        "descricao": "Tamanho Médio. Sem ajustes de atributo.",
    },
    "grande": {
        "nome": "Grande",
        "tamanho_enum": "Grande",
        "attrs": {"des": -1},
        "descricao": "Tamanho Grande. Destreza –1.",
    },
}

MARAVILHAS_MECANICAS_DADOS: Dict[str, Dict[str, Any]] = {
    "Adaptação Elemental": {
        "custo_pm": 2,
        "descricao": (
            "Quando sofre dano de ácido, eletricidade, fogo, frio, luz ou trevas, você pode gastar "
            "2 PM para receber redução 10 contra esse tipo de dano até o fim da cena."
        ),
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Reação",
                "duracao": "Cena",
                "efeito": "Redução de dano 10 contra ácido, eletricidade, fogo, frio, luz ou trevas.",
            },
        },
    },
    "Arma Acoplada": {
        "custo_pm": 0,
        "descricao": (
            "Você possui uma arma acoplada ao seu corpo. Ela fica recolhida em um compartimento e "
            "não pode ser desarmada, e você conta como se tivesse Saque Rápido para usá-la. "
            "Um personagem treinado em Ofício (artesão) pode substituir essa arma com 1 hora e T$ 100."
        ),
        "efeitos": {"arma_acoplada": True},
    },
    "Arma Elemental": {
        "custo_pm": 2,
        "descricao": (
            "Você pode gastar uma ação de movimento e 2 PM para fazer uma arma que esteja empunhando "
            "causar +1d6 pontos de dano do tipo de sua fonte elemental até o fim da cena. "
            "Pré-requisito: Fonte de Energia (elemental)."
        ),
        "efeitos": {
            "pre_requisito": "Fonte de Energia (elemental)",
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Movimento",
                "duracao": "Cena",
                "efeito": "Arma empunhada causa +1d6 de dano do elemento da sua fonte elemental.",
            },
        },
    },
    "Auxílio de Mira": {
        "custo_pm": 1,
        "descricao": (
            "Quando faz um ataque à distância, você pode pagar 1 PM para aumentar em +2 a margem "
            "de ameaça desse ataque."
        ),
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Livre",
                "duracao": "1 ataque",
                "efeito": "+2 na margem de ameaça em ataque à distância.",
            },
        },
    },
    "Caminho da Perfeição": {
        "custo_pm": 0,
        "descricao": "Escolha uma de suas perícias treinadas. Você recebe +2 nessa perícia.",
        "efeitos": {"bonus_pericia_treinada_escolha": 2},
    },
    "Canalizar Reparos": {
        "custo_pm": 1,
        "descricao": (
            "Como uma ação completa, você pode gastar pontos de mana para recuperar pontos de vida, "
            "à taxa de 5 PV por PM."
        ),
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Completa",
                "duracao": "Instantânea",
                "efeito": "Recupera 5 PV por PM gasto.",
            },
        },
    },
    "Canhão Energético": {
        "custo_pm": 1,
        "descricao": (
            "Se sua arma acoplada for uma arma de fogo, você pode gastar uma ação de movimento e 1 PM "
            "para energizá-la. Até o fim da cena, seu próximo ataque com ela causa +1 dado de dano do "
            "mesmo tipo. Múltiplos usos são cumulativos (limitado por sua Constituição). "
            "Pré-requisito: Arma Acoplada."
        ),
        "efeitos": {
            "pre_requisito": "Arma Acoplada",
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Movimento",
                "duracao": "Cena",
                "efeito": "Próximo ataque com arma de fogo acoplada causa +1 dado de dano.",
            },
        },
    },
    "Dínamo de Mana": {
        "custo_pm": 0,
        "descricao": (
            "Escolha uma de suas habilidades com custo em PM. Você pode gastar uma ação de movimento "
            "para canalizar seu mana: até o fim do seu turno, o custo do próximo uso da habilidade "
            "escolhida é reduzido em –1 PM. Pode ser substituída com 1 hora e T$ 100 (Ofício artesão)."
        ),
        "efeitos": {"dinamo_mana_reducao_pm": 1},
    },
    "Pernas Aprimoradas": {
        "custo_pm": 2,
        "descricao": (
            "Você pode gastar 2 PM para receber +6m em seu deslocamento e +5 em Atletismo até o fim da cena."
        ),
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Livre",
                "duracao": "Cena",
                "efeito": "+6m de deslocamento e +5 em Atletismo.",
            },
        },
    },
    "Reservatório Alquímico": {
        "custo_pm": 0,
        "descricao": (
            "Você possui um reservatório em seu corpo que armazena até duas doses de preparados "
            "alquímicos. Uma vez por rodada, pode usar um desses preparados ou consumi-lo para sua "
            "fonte de energia (carregar exige ação completa e os itens). "
            "Pré-requisito: Fonte de Energia (alquímica)."
        ),
        "efeitos": {"pre_requisito": "Fonte de Energia (alquímica)"},
    },
}


def normalizar_golem_config(cfg: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Normaliza e valida uma configuração de Golem Desperto garantindo combinações permitidas."""
    raw = dict(cfg or {})
    chassi = str(raw.get("chassi") or "ferro").strip().lower()
    if chassi not in CHASSIS_GOLEM_DESPERTO:
        chassi = "ferro"
    chassi_info = CHASSIS_GOLEM_DESPERTO[chassi]

    tamanho = str(raw.get("tamanho") or "medio").strip().lower()
    if tamanho not in TAMANHOS_GOLEM_DESPERTO:
        tamanho = "medio"
    if chassi_info.get("tamanho_fixo"):
        tamanho = str(chassi_info["tamanho_fixo"])

    fonte = str(raw.get("fonte_energia") or "elemental").strip().lower()
    if fonte not in FONTES_ENERGIA_GOLEM:
        fonte = "elemental"

    elemento = str(raw.get("elemento") or "fogo").strip().lower()
    if elemento not in ELEMENTOS_GOLEM:
        elemento = "fogo"

    bloqueadas: List[str] = list(chassi_info.get("fontes_bloqueadas") or [])
    if fonte in bloqueadas:
        fonte = "alquimica"
    elif fonte == "elemental" and f"elemental:{elemento}" in bloqueadas:
        permitidos = [e for e in ELEMENTOS_GOLEM if f"elemental:{e}" not in bloqueadas]
        elemento = permitidos[0] if permitidos else "ar"

    return {
        "chassi": chassi,
        "fonte_energia": fonte,
        "elemento": elemento if fonte == "elemental" else None,
        "tamanho": tamanho,
    }


def obter_catalogo_golem_desperto() -> Dict[str, Any]:
    """Retorna o catálogo completo de opções do Golem Desperto para o frontend."""
    return {
        "fonte": FONTE_GOLEM_DESPERTO,
        "base_attrs": BASE_ATTRS_GOLEM_DESPERTO,
        "chassis": CHASSIS_GOLEM_DESPERTO,
        "fontes_energia": FONTES_ENERGIA_GOLEM,
        "tamanhos": TAMANHOS_GOLEM_DESPERTO,
    }
