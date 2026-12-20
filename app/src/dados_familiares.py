# -*- coding: utf-8 -*-
"""Familiares Arcanos (T20 JdA: 10 + Ameaças de Arton: 10 + Bestiário de Arton: 6 = 26) — benefícios estruturados para o motor de regras."""

FAMILIARES_ARCANOS = {
    # ── T20 JdA (10) ──
    "Borboleta": {
        "fonte": "T20 JdA",
        "cd_resistencia": {"Vontade": 1},
        "descricao": "A CD dos testes de Vontade para resistir a suas magias aumenta em +1.",
    },
    "Cobra": {
        "fonte": "T20 JdA",
        "cd_resistencia": {"Fortitude": 1},
        "descricao": "A CD dos testes de Fortitude para resistir a suas magias aumenta em +1.",
    },
    "Coruja": {
        "fonte": "T20 JdA",
        "habilidade_ativavel": {
            "custo": 1, "acao": "Livre", "alcance": "Pessoal",
            "duracao": "Cena", "modificadores": [{"atributo": "alcance_magia_toque", "valor": 1}],
        },
        "descricao": "Pague 1 PM para mudar alcance de toque para curto.",
    },
    "Corvo": {
        "fonte": "T20 JdA",
        "habilidade_ativavel": {
            "custo": 1, "acao": "Livre", "alcance": "Pessoal",
            "duracao": "Cena", "modificadores": [{"atributo": "vantagem_misticismo_vontade", "valor": 1}],
        },
        "descricao": "Pague 1 PM para rolar dois dados em Misticismo/Vontade e usar o melhor.",
    },
    "Falcão": {
        "fonte": "T20 JdA",
        "imunidades": ["Não pode ser surpreendido", "Não fica desprevenido"],
        "descricao": "Você não pode ser surpreendido e nunca fica desprevenido.",
    },
    "Gato": {
        "fonte": "T20 JdA",
        "sentidos": ["Visão no Escuro"], "pericia_bonus": {"Furtividade": 2},
        "descricao": "Visão no escuro e +2 em Furtividade.",
    },
    "Lagarto": {
        "fonte": "T20 JdA",
        "cd_resistencia": {"Reflexos": 1},
        "descricao": "A CD dos testes de Reflexos para resistir a suas magias aumenta em +1.",
    },
    "Morcego": {
        "fonte": "T20 JdA",
        "sentidos": ["Percepção às cegas (curto)"],
        "descricao": "Percepção às cegas em alcance curto.",
    },
    "Rato": {
        "fonte": "T20 JdA",
        "pericia_atributo_opcao": {"Fortitude": "attr_chave"},
        "nota": "Atributo-chave em Fortitude no lugar de Constituição",
        "descricao": "Você pode usar seu atributo-chave em Fortitude.",
    },
    "Sapo": {
        "fonte": "T20 JdA",
        "pv_atributo_chave": True,
        "descricao": "Soma seu atributo-chave ao total de pontos de vida (cumulativo).",
    },
    # ── Ameaças de Arton v1.0 (10) ──
    "Dragão Filhote": {
        "fonte": "Ameaças de Arton",
        "descricao": (
            "Exige obter um ovo de dragão. Suas magias que causam dano do mesmo tipo que o sopro "
            "do dragão têm a CD aumentada em +2 e custam –1 PM (cumulativo com outras reduções)."
        ),
    },
    "Aquin'ne": {
        "fonte": "Ameaças de Arton",
        "deslocamento_natacao": 9,
        "descricao": "Concede deslocamento de natação 9m e permite lançar magias e respirar debaixo d'água.",
    },
    "T'peel": {
        "fonte": "Ameaças de Arton",
        "carga_bonus": 2,
        "magia_concedida": "Queda Suave",
        "descricao": "Pode carregar 2 espaços de itens e permite que você lance Queda Suave.",
    },
    "Pakk": {
        "fonte": "Ameaças de Arton",
        "magia_concedida": "Explosão de Chamas",
        "descricao": "Permite que você lance Explosão de Chamas (se aprender novamente essa magia, seu custo diminui em –1 PM).",
    },
    "Estirge": {
        "fonte": "Ameaças de Arton",
        "descricao": (
            "Requer uma ova de estirge. Você recebe 1 PV temporário cumulativo (até o limite de seu nível) "
            "sempre que causa dano a uma criatura viva com uma magia."
        ),
    },
    "Chibi-Kabuto": {
        "fonte": "Ameaças de Arton",
        "descricao": "Aumenta em +1 o bônus na Defesa que você recebe por suas magias.",
    },
    "Homúnculo": {
        "fonte": "Ameaças de Arton",
        "descricao": "Fornece +1 PM para gastar em aprimoramentos sempre que você lança uma magia de transmutação ou veneno.",
    },
    "Tentacute": {
        "fonte": "Ameaças de Arton",
        "descricao": (
            "Uma vez por rodada, pode ser usado para sacar ou guardar um item, ou para pegar um item "
            "solto Pequeno ou menor (1 espaço ou menos) em alcance curto que consiga alcançar."
        ),
    },
    "Asa-Assassina": {
        "fonte": "Ameaças de Arton",
        "habilidade_ativavel": {
            "custo": 1, "acao": "Livre", "alcance": "Pessoal",
            "descricao": "Quando causa dano de corte ou perfuração a uma criatura, deixa-a sangrando.",
        },
        "descricao": "Permite gastar 1 PM quando causa dano de corte ou perfuração a uma criatura para deixá-la sangrando.",
    },
    "Stagh": {
        "fonte": "Ameaças de Arton",
        "descricao": "Concede +1 na CD de suas magias de frio.",
    },
    # ── Bestiário de Arton (6) ──
    "Canifado": {
        "fonte": "Bestiário de Arton",
        "magia_concedida": "Leque Cromático",
        "descricao": "Permite lançar Leque Cromático (–1 PM se aprender novamente essa magia).",
    },
    "Grifilho": {
        "fonte": "Bestiário de Arton",
        "habilidade_ativavel": {
            "custo": 1, "acao": "Livre", "alcance": "Pessoal",
            "descricao": "Ao lançar uma magia com alcance de toque, recebe +2 na CD.",
        },
        "descricao": "Permite gastar 1 PM ao lançar uma magia com alcance de toque para receber +2 na CD.",
    },
    "Lagarto-elétrico": {
        "fonte": "Bestiário de Arton",
        "descricao": "Fornece +1 PM para gastar em aprimoramentos ao lançar magias de eletricidade.",
    },
    "Vestígio da Encruzilhada": {
        "fonte": "Bestiário de Arton",
        "descricao": "Reduz em –1 PM o custo de habilidades que permitem rolar dois dados ao fazer um teste e usar o melhor resultado (como Orientação).",
    },
    "Vestígio da Transformação": {
        "fonte": "Bestiário de Arton",
        "descricao": "Reduz em –1 PM o custo de habilidades com efeitos de metamorfose (como Forma Selvagem ou Metamorfose).",
    },
    "Vestígio do Limiar": {
        "fonte": "Bestiário de Arton",
        "descricao": "Se uma de suas habilidades causar ao menos dois tipos de dano, aumenta o dano de dois desses tipos em +2 pontos cada.",
    },
}
