# -*- coding: utf-8 -*-
"""Habilidades raciais e Bênçãos Vampíricas do suplemento Bestiário de Arton."""

FONTE_BESTIARIO = "Bestiário de Arton"

BENCAOS_VAMPIRICAS_KEYS = [
    "Bencao_Cura_Acelerada_Vampiro",
    "Bencao_Dominacao_Vampirica_Vampiro",
    "Bencao_Drenar_Sangue_Vampiro",
    "Bencao_Forma_Lobo_Vampiro",
    "Bencao_Forma_Morcego_Vampiro",
    "Bencao_Garras_Vampiro",
    "Bencao_Manto_Sombras_Vampiro",
    "Bencao_Passo_Vampirico_Vampiro",
    "Bencao_Predador_Sorrateiro_Vampiro",
    "Bencao_Presenca_Majestosa_Vampiro",
    "Bencao_Resiliencia_Sombria_Vampiro",
]

DADOS_HABILIDADES_RACIAIS_BESTIARIO = {
    # ------------------------------------------------------------------
    # ELFO-DO-GELO (p. 61)
    # ------------------------------------------------------------------
    "Graca_Beluhga_ElfoGelo": {
        "nome": "Graça de Beluhga",
        "tipo": "Racial",
        "descricao": (
            "Seu deslocamento é 12m (em vez de 9m) e não é reduzido por terreno difícil natural."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "deslocamento": 12,
            "ignora_terreno_dificil_natural": True,
        },
    },
    "Heranca_Gelida_ElfoGelo": {
        "nome": "Herança Gélida",
        "tipo": "Racial",
        "descricao": (
            "Você recebe redução de frio 10 e, quando causa dano, causa +1d4 pontos de dano de frio."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "resistencia_rd": {"frio": 10},
            "dano_extra_frio": "1d4",
        },
    },
    "Sentidos_Glaciais_ElfoGelo": {
        "nome": "Sentidos Glaciais",
        "tipo": "Racial",
        "descricao": "Você recebe visão na penumbra e +2 em Percepção e Sobrevivência.",
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "visao_penumbra": True,
            "bonus_pericia": {"Percepção": 2, "Sobrevivência": 2},
        },
    },

    # ------------------------------------------------------------------
    # LÂMIA (p. 101)
    # ------------------------------------------------------------------
    "Corpo_Felino_Lamia": {
        "nome": "Corpo Felino",
        "tipo": "Racial",
        "descricao": (
            "Seu tamanho é Grande e seu deslocamento é 12m. Entretanto, devido ao porte de sua "
            "metade humanoide, você conta como Média para fins das armas que usa."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "tamanho": "Grande",
            "deslocamento": 12,
            "conta_como_medio_armas": True,
        },
    },
    "Magia_Lamias_Lamia": {
        "nome": "Magia das Lâmias",
        "tipo": "Racial",
        "descricao": (
            "Você pode lançar duas das magias a seguir (atributo-chave Carisma): Criar Ilusão, "
            "Comprensão, Disfarce Ilusório ou Visão Mística. Caso aprenda novamente essa magia, "
            "seu custo diminui em –1 PM."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "magia_adicional_escolha": {
                "quantidade": 2,
                "lista": ["Criar Ilusão", "Comprensão", "Disfarce Ilusório", "Visão Mística"],
                "atributo": "Car",
            },
            "reducao_custo_se_conhecida": 1,
        },
    },
    "Natureza_Predadora_Lamia": {
        "nome": "Natureza Predadora",
        "tipo": "Racial",
        "descricao": (
            "Você é uma criatura do tipo monstro e recebe visão no escuro e +2 em Enganação e Furtividade."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "tipo_criatura": "Monstro",
            "visao_escuro": True,
            "bonus_pericia": {"Enganação": 2, "Furtividade": 2},
        },
    },
    "Toque_Psiquico_Lamia": {
        "nome": "Toque Psíquico",
        "tipo": "Racial",
        "descricao": (
            "Você possui uma arma natural de toque psíquico (dano 1d6, crítico x2, psíquico). "
            "Uma vez por rodada, quando usa a ação agredir para atacar com outra arma, pode gastar "
            "1 PM para fazer um ataque corpo a corpo extra com o toque psíquico, desde que tenha uma "
            "mão livre e ela não tenha sido usada para atacar neste turno."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "arma_natural": {
                "nome": "Toque Psíquico",
                "dano": "1d6",
                "critico": "x2",
                "tipo": "Psíquico",
            },
            "ataque_extra_pm": 1,
        },
    },

    # ------------------------------------------------------------------
    # MANOTAURO (p. 112-113)
    # ------------------------------------------------------------------
    "Cascos_Manotauro": {
        "nome": "Cascos",
        "tipo": "Racial",
        "descricao": (
            "Você possui uma arma natural de cascos (dano 1d8, crítico x2, impacto). Uma vez por "
            "rodada, quando usa a ação agredir para atacar com outra arma, pode gastar 1 PM para "
            "fazer um ataque corpo a corpo extra com os cascos."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "arma_natural": {
                "nome": "Cascos",
                "dano": "1d8",
                "critico": "x2",
                "tipo": "Impacto",
            },
            "ataque_extra_pm": 1,
        },
    },
    "Chifres_Manotauro": {
        "nome": "Chifres",
        "tipo": "Racial",
        "descricao": (
            "Você possui uma arma natural de chifres (dano 1d8, crítico x2, perfuração). Uma vez "
            "por rodada, quando usa a ação agredir para atacar com outra arma, pode gastar 1 PM para "
            "fazer um ataque corpo a corpo extra com os chifres."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "arma_natural": {
                "nome": "Chifres",
                "dano": "1d8",
                "critico": "x2",
                "tipo": "Perfuração",
            },
            "ataque_extra_pm": 1,
        },
    },
    "Corpulento_Manotauro": {
        "nome": "Corpulento",
        "tipo": "Racial",
        "descricao": (
            "Seu tamanho é Grande e seu deslocamento é 12m. Entretanto, você não pode se beneficiar "
            "de uma montaria e, se estiver carregando um cavaleiro, sofre −2 em testes (além das "
            "penalidades de sobrecarga, se houver) e é considerado em condição ruim para lançar magias."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "tamanho": "Grande",
            "deslocamento": 12,
        },
    },
    "Medo_Altura_Manotauro": {
        "nome": "Medo de Altura",
        "tipo": "Racial",
        "descricao": (
            "Se estiver adjacente a uma queda de 3m ou mais (como um buraco ou penhasco), você fica abalado."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {},
    },

    # ------------------------------------------------------------------
    # SALAMANDRA (p. 151)
    # ------------------------------------------------------------------
    "Calor_Natural_Salamandra": {
        "nome": "Calor Natural",
        "tipo": "Racial",
        "descricao": (
            "Você recebe +2 em Ofício (ferreiro) e pode gastar 2 PM para causar +1d6 pontos de "
            "dano de fogo com seus ataques até o fim da cena."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "bonus_pericia": {"Ofício (Ferreiro)": 2},
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Padrão",
                "duracao": "Cena",
                "efeito": "Seus ataques causam +1d6 pontos de dano de fogo até o fim da cena.",
            },
        },
    },
    "Cauda_Salamandra": {
        "nome": "Cauda",
        "tipo": "Racial",
        "descricao": (
            "Você possui uma arma natural de cauda (dano 1d6, crítico x2, perfuração). Uma vez "
            "por rodada, quando usa a ação agredir para atacar com outra arma, pode gastar 1 PM "
            "para fazer um ataque corpo a corpo extra com a cauda."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "arma_natural": {
                "nome": "Cauda",
                "dano": "1d6",
                "critico": "x2",
                "tipo": "Perfuração",
            },
            "ataque_extra_pm": 1,
        },
    },
    "Cria_Chamas_Salamandra": {
        "nome": "Cria das Chamas",
        "tipo": "Racial",
        "descricao": (
            "Você é uma criatura do tipo espírito e recebe redução de fogo 10 e visão no escuro."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "tipo_criatura": "Espírito",
            "resistencia_rd": {"fogo": 10},
            "visao_escuro": True,
        },
    },
    "Fraqueza_Glacial_Salamandra": {
        "nome": "Fraqueza Glacial",
        "tipo": "Racial",
        "descricao": (
            "Você sofre -5 em testes contra efeitos de frio e sofre 1 ponto de dano adicional "
            "por dado de dano de frio."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "vulnerabilidade_dado": {"tipo": "frio", "valor": 1},
        },
    },

    # ------------------------------------------------------------------
    # VAMPIRO (p. 161-163)
    # ------------------------------------------------------------------
    "Bencaos_Vampiricas_Vampiro": {
        "nome": "Bênçãos Vampíricas",
        "tipo": "Racial",
        "descricao": (
            "Escolha um dos poderes a seguir: Cura Acelerada, Dominação Vampírica, Drenar Sangue, "
            "Forma de Lobo, Forma de Morcego, Garras, Manto das Sombras, Passo Vampírico, "
            "Predador Sorrateiro, Presença Majestosa ou Resiliência Sombria. Você pode escolher "
            "outros desses poderes no lugar de poderes de classe."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "bencao_vampirica_escolha": 1,
        },
    },
    "Resquicios_Outra_Vida_Vampiro": {
        "nome": "Resquícios da Outra Vida",
        "tipo": "Racial",
        "descricao": (
            "Você se torna treinado em uma perícia (não precisa ser da sua classe) ou recebe um "
            "poder geral à sua escolha. Como alternativa, você pode ser um vampiro de outra raça "
            "humanoide ou monstro que não humano; neste caso, ganha uma habilidade dessa raça à "
            "sua escolha (e o tamanho dela, se diferente de Médio)."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "pericia_ou_poder_ou_raca_escolha": 1,
        },
    },
    "Natureza_Nao_Viva_Vampiro": {
        "nome": "Natureza Não Viva",
        "tipo": "Racial",
        "descricao": (
            "Você é uma criatura do tipo morto-vivo. Recebe visão no escuro e imunidade a efeitos "
            "de cansaço, metabólicos, de trevas e de veneno. Além disso, não precisa respirar, "
            "alimenta-se apenas de sangue e prefere dormir de dia (fazer isso à noite não recupera "
            "PV e PM). Efeitos mágicos de cura de luz causam dano a você e você não se beneficia de "
            "itens da categoria alimentação, mas dano de trevas recupera seus PV."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "tipo_criatura": "Morto-Vivo",
            "visao_escuro": True,
            "imunidade": ["cansaço", "metabólico", "trevas", "veneno"],
        },
    },
    "Perda_Humanidade_Vampiro": {
        "nome": "Perda da Humanidade",
        "tipo": "Racial",
        "descricao": (
            "Suas fraquezas vampíricas agravam-se conforme suas bênçãos: Chamado das Trevas "
            "(precisa repousar 8h dentro da terra para recuperar PV e PM; caso contrário sofre –1 "
            "em perícias por bênção vampírica), Sede de Sangue (precisa de 1 dose de sangue por "
            "semana, reduzindo 1 dia por bênção extra até mínimo de 1/dia, ou sofre fome) e "
            "Sensibilidade ao Sol (sob luz solar direta fica ofuscado e perde 1d6 PV por bênção "
            "vampírica a cada rodada)."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {},
    },
    "Dieta_Sangue_Vampiro": {
        "nome": "Dieta de Sangue",
        "tipo": "Racial",
        "descricao": (
            "O sangue consumido define sua dieta por 24 horas: Humanoide (sem benefícios ou "
            "penalidades), Espírito (+2 PM por patamar e +2 na CD de habilidades mágicas), "
            "Monstro (+1 em Força e –2 em perícias baseadas em Carisma, exceto Intimidação) "
            "ou Animal (fica fraco até consumir sangue de outro tipo de criatura)."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {},
    },

    # ------------------------------------------------------------------
    # AS 11 BÊNÇÃOS VAMPÍRICAS (escolhidas em Bênçãos Vampíricas ou como Poder de Raça)
    # ------------------------------------------------------------------
    "Bencao_Cura_Acelerada_Vampiro": {
        "nome": "Cura Acelerada",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "No início de cada um dos seus turnos, você pode gastar 1 PM para recuperar 5 PV. "
            "A partir do 11º nível a cura aumenta para 10 PV por PM gasto."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Livre",
                "efeito": "Recupera 5 PV no início do turno (10 PV a partir do 11º nível).",
            },
        },
    },
    "Bencao_Dominacao_Vampirica_Vampiro": {
        "nome": "Dominação Vampírica",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro", "Presença Majestosa"],
        "descricao": (
            "Você pode gastar uma ação completa e 3 PM para sussurrar palavras de controle para um "
            "humanoide em alcance curto. O alvo fica confuso, enfeitiçado ou fascinado até o final "
            "da cena ou perde suas memórias da última hora, à sua escolha (Vontade CD Car evita). "
            "Uma criatura só pode ser alvo desta habilidade uma vez por cena."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 3,
                "acao": "Completa",
                "alcance": "Curto",
                "resistencia": "Vontade (CD Car)",
                "efeito": "Alvo fica confuso, enfeitiçado, fascinado na cena ou perde memórias da última hora.",
                "limite": "1 vez por cena por alvo",
            },
        },
    },
    "Bencao_Drenar_Sangue_Vampiro": {
        "nome": "Drenar Sangue",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Você pode gastar uma ação padrão para drenar sangue de uma criatura viva que esteja "
            "agarrando. Você causa 2d6 pontos de dano de perfuração por patamar e recupera a mesma "
            "quantidade de PV. Drenar sangue dessa forma não conta como se alimentar."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 0,
                "acao": "Padrão",
                "efeito": "Causa 2d6 de perfuração por patamar em alvo agarrado e recupera PV igual ao dano.",
            },
        },
    },
    "Bencao_Forma_Lobo_Vampiro": {
        "nome": "Forma de Lobo",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Você pode gastar uma ação padrão e 3 PM para se transformar em um lobo (como o efeito "
            "básico da Forma Selvagem Feroz), exceto que se torna Médio (se já não for), recebe "
            "+3m em seu deslocamento e a arma natural é uma mordida de 1d6 pontos de dano (ou +1 "
            "passo se já tiver mordida)."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 3,
                "acao": "Padrão",
                "duracao": "Cena",
                "efeito": "Transforma-se em lobo (Médio, +3m deslocamento, mordida 1d6 ou +1 passo).",
            },
        },
    },
    "Bencao_Forma_Morcego_Vampiro": {
        "nome": "Forma de Morcego",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Você pode gastar uma ação padrão e 3 PM para se transformar em um morcego (como o efeito "
            "básico da Forma Selvagem Veloz), exceto que se torna Minúsculo, seu deslocamento se "
            "torna 3m, recebe deslocamento de voo 12m e não recebe arma natural. Termina se você "
            "fizer um ataque, lançar uma magia ou sofrer dano."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 3,
                "acao": "Padrão",
                "duracao": "Cena",
                "efeito": "Transforma-se em morcego (Minúsculo, desl. 3m, voo 12m, sem arma natural).",
            },
        },
    },
    "Bencao_Garras_Vampiro": {
        "nome": "Garras",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Suas mãos são duas armas naturais de garras (dano 1d6 cada, crítico x2, corte). Uma vez "
            "por rodada, quando usa a ação agredir para atacar com uma arma, pode gastar 1 PM para "
            "fazer um ataque corpo a corpo extra com uma das garras, desde que ela esteja livre e "
            "não tenha sido usada para atacar neste turno."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "arma_natural": {
                "nome": "Garras",
                "dano": "1d6",
                "critico": "x2",
                "tipo": "Corte",
            },
            "ataque_extra_pm": 1,
        },
    },
    "Bencao_Manto_Sombras_Vampiro": {
        "nome": "Manto das Sombras",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro", "5º nível de personagem"],
        "descricao": (
            "Você pode lançar Invisibilidade, mas apenas em você. Caso aprenda novamente essa "
            "magia, seu custo diminui em –1 PM."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "magia_adicional": {"nome": "Invisibilidade", "atributo": "Car"},
            "reducao_custo_magia": {"nomes": ["Invisibilidade"], "valor": 1},
        },
    },
    "Bencao_Passo_Vampirico_Vampiro": {
        "nome": "Passo Vampírico",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Você recebe +3m em seu deslocamento e deslocamento de escalada igual ao seu "
            "deslocamento padrão."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "deslocamento_bonus": 3,
            "deslocamento_escalada_igual": True,
        },
    },
    "Bencao_Predador_Sorrateiro_Vampiro": {
        "nome": "Predador Sorrateiro",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Você recebe +5 em testes de Furtividade e não sofre penalidade de armadura nesta perícia."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "bonus_pericia": {"Furtividade": 5},
            "ignora_penalidade_armadura_pericias": ["Furtividade"],
        },
    },
    "Bencao_Presenca_Majestosa_Vampiro": {
        "nome": "Presença Majestosa",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro"],
        "descricao": (
            "Você recebe a habilidade Presença Aristocrática. Se já possuir essa habilidade, "
            "seu custo diminui em –1 PM e a CD para resistir a ela aumenta em +2."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "concede_presenca_aristocratica": True,
            "situacional": [
                {
                    "id": "presenca_majestosa_vampiro",
                    "rotulo": "Presença Majestosa (Vampiro: –1 PM e +2 na CD se já possuir)",
                    "mods": {
                        "texto": "Concede Presença Aristocrática (ou –1 PM e +2 na CD se já possuir)",
                    },
                    "vinculado_motor": True,
                }
            ],
        },
    },
    "Bencao_Resiliencia_Sombria_Vampiro": {
        "nome": "Resiliência Sombria",
        "tipo": "Bênção Vampírica",
        "racas": ["Vampiro"],
        "requisitos": ["Raça: Vampiro", "Presença Majestosa", "5º nível de personagem"],
        "descricao": "Você recebe Redução de Dano 5/luz.",
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "resistencia_rd": {"geral": 5},
        },
    },
}
