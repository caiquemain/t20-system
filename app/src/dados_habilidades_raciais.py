# src/dados_habilidades_raciais.py
# Habilidades de Raça - Tormenta 20 (Jogo do Ano)
# Estrutura atualizada com 'modificadores' matemáticos para Buffs

DADOS_HABILIDADES_RACIAIS = {
    # --- HUMANO ---
    "Versatil_Humano": {
        "nome": "Versátil",
        "tipo": "Racial",
        "descricao": "Você se torna treinado em duas perícias à sua escolha (não precisam ser da sua classe). Você pode trocar uma dessas perícias por um poder geral à sua escolha.",
        "fonte": "T20 JdA",
        "efeitos": {
            "pericia_escolha": 1,
            "pericia_ou_poder_escolha": 1
        }
    },

    # --- ANÃO ---
    "Conhecimento_Rochas_Anao": {
        "nome": "Conhecimento das Rochas",
        "tipo": "Racial",
        "descricao": "Você recebe visão no escuro e +2 em testes de Percepção e Sobrevivência realizados no subterrâneo.",
        "fonte": "T20 JdA",
        "efeitos": {"visao_escuro": True, "bonus_pericia_condicional": {"Percepção": 2, "Sobrevivência": 2}}
    },
    "Devagar_Sempre_Anao": {
        "nome": "Devagar e Sempre",
        "tipo": "Racial",
        "descricao": "Seu deslocamento é 6m (em vez de 9m). Porém, seu deslocamento não é reduzido por uso de armadura ou excesso de carga.",
        "fonte": "T20 JdA",
        "efeitos": {"deslocamento": 6, "imunidade_penalidade_mov": ["armadura", "carga"]}
    },
    "Duro_Pedra_Anao": {
        "nome": "Duro como Pedra",
        "tipo": "Racial",
        "descricao": "Você recebe +3 pontos de vida no 1º nível e +1 por nível seguinte.",
        "fonte": "T20 JdA",
        "efeitos": {"pv_max_ini": 2, "pv_max_nivel": 1}
    },
    "Tradicao_Heredrimm_Anao": {
        "nome": "Tradição de Heredrimm",
        "tipo": "Racial",
        "descricao": "Você é perito nas armas tradicionais anãs. Para você, todos os machados, martelos, marretas e picaretas são armas simples. Você recebe +2 em ataques com essas armas.",
        "fonte": "T20 JdA",
        "efeitos": {
            "proficiencia_simples": [
                "machadinha", "machado de batalha", "machado de guerra",
                "machado anão", "machado táurico", "machado de haste", "machado de lenha",
                "martelo de guerra", "martelo leve", "martelo longo",
                "marreta", "picareta"
            ],
            "bonus_ataque_arma": {
                "machadinha": 2, "machado de batalha": 2, "machado de guerra": 2,
                "machado anão": 2, "machado táurico": 2, "machado de haste": 2, "machado de lenha": 2,
                "martelo de guerra": 2, "martelo leve": 2, "martelo longo": 2,
                "marreta": 2, "picareta": 2
            }
        }
    },

    # --- DAHLLAN ---
    "Amiga_Plantas_Dahllan": {
        "nome": "Amiga das Plantas",
        "tipo": "Racial",
        "descricao": "Você pode lançar a magia Controlar Plantas (atributo-chave Sabedoria). Caso aprenda novamente essa magia, seu custo diminui em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "magia_adicional": {"nome": "Controlar Plantas", "atributo": "Sab"},
            "reducao_custo_magia": {"nomes": ["Controlar Plantas"], "valor": 1}
        }
    },
    "Armadura_Allihanna_Dahllan": {
        "nome": "Armadura de Allihanna",
        "tipo": "Racial",
        "descricao": "Você pode gastar uma ação de movimento e 1 PM para transformar sua pele em casca de árvore, recebendo +2 na Defesa até o fim da cena.",
        "fonte": "T20 JdA",
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Movimento",
                "alcance": "Pessoal",
                "duracao": "Cena",
                "efeito": "Defesa +2",
                "modificadores": [
                    {
                        "atributo": "defesa",
                        "valor": 2,
                        "tipo_bonus": "melhoria"
                    }
                ]
            }
        }
    },
    "Empatia_Selvagem_Dahllan": {
        "nome": "Empatia Selvagem",
        "tipo": "Racial",
        "descricao": "Você pode se comunicar com animais por meio de linguagem corporal e vocalizações. Você pode usar Adestramento para mudar atitude e persuasão com animais. Caso receba esta habilidade novamente, recebe +2 em Adestramento.",
        "fonte": "T20 JdA",
        "efeitos": {
            "pericia_adestramento_persuasao": True,
            "bonus_pericia_se_duplicada": {"Adestramento": 2},
        }
    },

    # --- ELFO ---
    "Graca_Glorienn_Elfo": {
        "nome": "Graça de Glórienn",
        "tipo": "Racial",
        "descricao": "Seu deslocamento é 12m (em vez de 9m).",
        "fonte": "T20 JdA",
        "efeitos": {"deslocamento": 12}
    },
    "Sangue_Magico_Elfo": {
        "nome": "Sangue Mágico",
        "tipo": "Racial",
        "descricao": "Você recebe +1 ponto de mana por nível.",
        "fonte": "T20 JdA",
        "efeitos": {"pm_max_nivel": 1}
    },
    "Sentidos_Elficos_Elfo": {
        "nome": "Sentidos Élficos",
        "tipo": "Racial",
        "descricao": "Você recebe visão na penumbra e +2 em Misticismo e Percepção.",
        "fonte": "T20 JdA",
        "efeitos": {"visao_penumbra": True, "bonus_pericia": {"Misticismo": 2, "Percepção": 2}}
    },

    # --- GOBLIN ---
    "Engenhoso_Goblin": {
        "nome": "Engenhoso",
        "tipo": "Racial",
        "descricao": "Você não sofre penalidades em testes de perícia por não usar ferramentas. Se usar a ferramenta necessária, recebe +2 no teste de perícia.",
        "fonte": "T20 JdA",
        "efeitos": {"bonus_ferramenta": 2}
    },
    "Espelunqueiro_Goblin": {
        "nome": "Espelunqueiro",
        "tipo": "Racial",
        "descricao": "Você recebe visão no escuro e deslocamento de escalada igual ao seu deslocamento terrestre.",
        "fonte": "T20 JdA",
        "efeitos": {"visao_escuro": True, "deslocamento_escalada_igual": True}
    },
    "Peste_Esguia_Goblin": {
        "nome": "Peste Esguia",
        "tipo": "Racial",
        "descricao": "Seu tamanho é Pequeno (veja a página 106), mas seu deslocamento se mantém 9m.",
        "fonte": "T20 JdA",
        "efeitos": {"tamanho": "Pequeno", "deslocamento": 9}
    },
    "Rato_Ruas_Goblin": {
        "nome": "Rato das Ruas",
        "tipo": "Racial",
        "descricao": "Você recebe +2 em Fortitude e sua recuperação de PV e PM nunca é inferior ao seu nível.",
        "fonte": "T20 JdA",
        "efeitos": {"bonus_pericia": {"Fortitude": 2}, "recuperacao_minima": True}
    },

    # --- LEFOU ---
    "Cria_Tormenta_Lefou": {
        "nome": "Cria da Tormenta",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo monstro e recebe +5 em testes de resistência contra efeitos causados por lefeu e pela Tormenta.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Monstro", "resistencia_tormenta": 5}
    },
    "Deformidade_Lefou": {
        "nome": "Deformidade",
        "tipo": "Racial",
        "descricao": "Você recebe +2 em duas perícias a sua escolha. Cada um desses bônus conta como um poder da Tormenta (exceto para perda de Carisma). Você pode trocar um desses bônus por um poder da Tormenta a sua escolha (ele também não conta para perda de Carisma).",
        "fonte": "T20 JdA",
        "efeitos": {
            "pericia_bonus_escolha": 2,
            "troca_poder_tormenta": True
        }
    },

    # --- MINOTAURO ---
    "Chifres_Minotauro": {
        "nome": "Chifres",
        "tipo": "Racial",
        "descricao": "Você possui uma arma natural de chifres (dano 1d6, crítico x2, perfuração). Uma vez por rodada, quando usa a ação agredir para atacar com outra arma, pode gastar 1 PM para fazer um ataque corpo a corpo extra com os chifres.",
        "fonte": "T20 JdA",
        "efeitos": {"arma_natural": "Chifres 1d6", "ataque_extra_pm": 1}
    },
    "Couro_Rigido_Minotauro": {
        "nome": "Couro Rígido",
        "tipo": "Racial",
        "descricao": "Sua pele é dura como a de um touro. Você recebe +1 na Defesa.",
        "fonte": "T20 JdA",
        "efeitos": {"defesa_bonus": 1}
    },
    "Faro_Minotauro": {
        "nome": "Faro",
        "tipo": "Racial",
        "descricao": "Você tem olfato apurado. Contra inimigos em alcance curto que não possa perceber, você não fica desprevenido e camuflagem total lhe causa apenas 20% de chance de falha.",
        "fonte": "T20 JdA",
        "efeitos": {
            "visao_faro_desprevenido": True,
         "faro": True,
            "info_extra": {"alcance": "Curto", "detalhe": "Ignora camuflagem/desprevenido"}
        }
    },
    "Medo_Altura_Minotauro": {
        "nome": "Medo de Altura",
        "tipo": "Racial",
        "descricao": "Se estiver adjacente a uma queda de 3m ou mais de altura (como um buraco ou penhasco), você fica abalado.",
        "fonte": "T20 JdA",
        "efeitos": {"condicao_situacional": "Abalado (Altura > 3m)"}
    },

    # --- QAREEN ---
    "Desejos_Qareen": {
        "nome": "Desejos",
        "tipo": "Racial",
        "descricao": "Se lançar uma magia que alguém tenha pedido desde seu último turno, o custo da magia diminui em –1 PM. Fazer um desejo ao qareen é uma ação livre.",
        "fonte": "T20 JdA",
        "efeitos": {"reducao_pm_condicional": 1}
    },
    "Resistencia_Elemental_Qareen": {
        "nome": "Resistência Elemental",
        "tipo": "Racial",
        "descricao": "Você recebe redução 10 a um tipo de dano. Escolha uma: frio (qareen da água), eletricidade (do ar), fogo (do fogo), ácido (da terra), luz (da luz) ou trevas (qareen das trevas).",
        "fonte": "T20 JdA",
        "efeitos": {"resistencia_rd_escolha": 10}
    },
    "Tatuagem_Mist_Qareen": {
        "nome": "Tatuagem Mística",
        "tipo": "Racial",
        "descricao": "Você pode lançar uma magia de 1º círculo a sua escolha. Caso aprenda novamente essa magia, seu custo diminui em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "magia_adicional_escolha": {"circulo": 1, "atributo": "Car"},
            "reducao_custo_se_conhecida": 1,
            "tag_adicional": "Racial: Qareen"
        }
    },

    # --- GOLEM ---
    "Chassi_Golem": {
        "nome": "Chassi",
        "tipo": "Racial",
        "descricao": "Seu corpo artificial é resistente, mas rígido. Seu deslocamento é 6m, mas não é reduzido por uso de armadura ou excesso de carga. Você recebe +2 na Defesa, mas possui penalidade de armadura –2. Você leva um dia para vestir ou remover uma armadura.",
        "fonte": "T20 JdA",
        "efeitos": {"deslocamento": 6, "imunidade_penalidade_mov": ["armadura", "carga"], "defesa_bonus": 2, "penalidade_armadura": -2}
    },
    "Criatura_Artificial_Golem": {
        "nome": "Criatura Artificial",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo construto. Recebe visão no escuro e imunidade a efeitos de cansaço, metabólicos e de veneno. Além disso, não precisa respirar, alimentar-se ou dormir, mas não se beneficia de cura mundana e de itens da categoria alimentação. Você precisa ficar inerte por oito horas por dia para recarregar sua fonte de energia. A perícia Cura não funciona em você, mas Ofício (artesão) pode ser usada no lugar dela.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Construto", "visao_escuro": True, "imunidade": ["cansaço", "metabólico", "veneno"]}
    },
    "Fonte_Elemental_Golem": {
        "nome": "Fonte Elemental",
        "tipo": "Racial",
        "descricao": "Você possui um espírito elemental preso em seu corpo. Escolha entre água (frio), ar (eletricidade), fogo (fogo) e terra (ácido). Você é imune a dano desse tipo. Se fosse sofrer dano mágico desse tipo, em vez disso cura PV em quantidade igual à metade do dano.",
        "fonte": "T20 JdA",
        "efeitos": {"imunidade_dano_escolha": True}
    },
    "Proposito_Criacao_Golem": {
        "nome": "Propósito de Criação",
        "tipo": "Racial",
        "descricao": "Você foi construído “pronto” para um propósito específico e não teve uma infância. Você não tem direito a escolher uma origem, mas recebe um poder geral a sua escolha.",
        "fonte": "T20 JdA",
        "efeitos": {
            "poder_escolha": 1,
            "sem_origem": True
        }
    },

    # --- HYNNE ---
    "Arremessador_Hynne": {
        "nome": "Arremessador",
        "tipo": "Racial",
        "descricao": "Quando faz um ataque à distância com uma funda ou uma arma de arremesso, seu dano aumenta em um passo.",
        "fonte": "T20 JdA",
        "efeitos": {"dano_arma_base": {"tipo": "arremesso_funda", "passos": 1}}
    },
    "Pequeno_Rechonchudo_Hynne": {
        "nome": "Pequeno e Rechonchudo",
        "tipo": "Racial",
        "descricao": "Seu tamanho é Pequeno (veja a página 106) e seu deslocamento é 6m. Você recebe +2 em Enganação e pode usar Destreza como atributo-chave de Atletismo (em vez de Força).",
        "fonte": "T20 JdA",
        "efeitos": {"deslocamento": 6, "bonus_pericia": {"Enganação": 2}, "pericia_atributo_opcao": {"Atletismo": "des"}}
    },
    "Sorte_Salvadora_Hynne": {
        "nome": "Sorte Salvadora",
        "tipo": "Racial",
        "descricao": "Quando faz um teste de resistência, você pode gastar 1 PM para rolar este teste novamente.",
        "fonte": "T20 JdA",
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Reação",
                "efeito": "Rerolar teste de resistência",
                "duracao": "Instantâneo"
            }
        }
    },

    # --- KLIREN ---
    "Hibrido_Kliren": {
        "nome": "Híbrido",
        "tipo": "Racial",
        "descricao": "Sua natureza multifacetada fez com que você aprendesse conhecimentos variados. Você se torna treinado em uma perícia a sua escolha (não precisa ser da sua classe).",
        "fonte": "T20 JdA",
        "efeitos": {"pericia_escolha": 1}
    },
    "Engenhosidade_Kliren": {
        "nome": "Engenhosidade",
        "tipo": "Racial",
        "descricao": "Quando faz um teste de perícia, você pode gastar 2 PM para somar sua Inteligência no teste. Você não pode usar esta habilidade em testes de ataque. Caso receba esta habilidade novamente, seu custo é reduzido em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Livre",
                "gatilho": "Teste de Perícia",
                "efeito": "Soma Inteligência no teste atual.",
                "duracao": "Instantâneo",
                "nome_acumulo": "Engenhosidade",
                "reducao_se_acumular": 1,
                # Nota: Modificadores de perícia 'ao vivo' ainda não são somados automaticamente pelo regras.py
                # mas deixamos estruturado para futuro
                "modificadores": [
                    {
                        "atributo": "teste_pericia",
                        "valor_dinamico": "inteligencia",
                        "tipo_bonus": "engenhosidade"
                    }
                ]
            }
        }
    },
    "Ossos_Frageis_Kliren": {
        "nome": "Ossos Frágeis",
        "tipo": "Racial",
        "descricao": "Você sofre 1 ponto de dano adicional por dado de dano de impacto. Por exemplo, se for atingido por uma clava (dano 1d6), sofre 1d6+1 pontos de dano.",
        "fonte": "T20 JdA",
        "efeitos": {"vulnerabilidade_dado": {"tipo": "impacto", "valor": 1}}
    },
    "Vanguardista_Kliren": {
        "nome": "Vanguardista",
        "tipo": "Racial",
        "descricao": "Você recebe proficiência em armas de fogo e +2 em Ofício (um qualquer, a sua escolha).",
        "fonte": "T20 JdA",
        "efeitos": {"proficiencia_adicional": ["Armas de Fogo"], "pericia_bonus_escolha": {"Ofício": 2}}
    },

    # --- MEDUSA ---
    "Cria_Megalokk_Medusa": {
        "nome": "Cria de Megalokk",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo monstro e recebe visão no escuro.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Monstro", "visao_escuro": True}
    },
    "Natureza_Venenosa_Medusa": {
        "nome": "Natureza Venenosa",
        "tipo": "Racial",
        "descricao": "Você recebe resistência a veneno +5 e pode gastar uma ação de movimento e 1 PM para envenenar uma arma que esteja usando. A arma causa perda de 1d12 pontos de vida.",
        "fonte": "T20 JdA",
        "efeitos": {
            "resistencia_veneno": 5,
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Movimento",
                "alcance": "Pessoal (Arma)",
                "efeito": "Arma causa perda de 1d12 PV ao acertar.",
                "duracao": "Cena",
                "modificadores": [
                    {
                        "atributo": "dano_arma_extra",
                        "valor_dado": "1d12",
                        "tipo": "veneno"
                    }
                ]
            }
        }
    },
    "Olhar_Atordoante_Medusa": {
        "nome": "Olhar Atordoante",
        "tipo": "Racial",
        "descricao": "Você pode gastar uma ação de movimento e 1 PM para forçar uma criatura em alcance curto a fazer um teste de Fortitude (CD Car). Se a criatura falhar, fica atordoada por uma rodada (apenas uma vez por cena).",
        "fonte": "T20 JdA",
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Movimento",
                "alcance": "Curto",
                "resistencia": "Fortitude (CD Car)",
                "efeito": "Deixa o alvo Atordoado por 1 rodada.",
                "limite": "1 vez por cena"
            }
        }
    },

    # --- OSTEON ---
    "Armadura_Ossea_Osteon": {
        "nome": "Armadura Óssea",
        "tipo": "Racial",
        "descricao": "Você recebe redução de corte, frio e perfuração 5.",
        "fonte": "T20 JdA",
        "efeitos": {"resistencia_rd": {"corte": 5, "frio": 5, "perfuração": 5}}
    },
    "Memoria_Postuma_Osteon": {
        "nome": "Memória Póstuma",
        "tipo": "Racial",
        "descricao": "Você se torna treinado em uma perícia ou recebe um poder geral ou ganha uma habilidade de outra raça.",
        "fonte": "T20 JdA",
        "efeitos": {
            "pericia_ou_poder_ou_raca_escolha": 1
        }
    },
    "Natureza_Esqueletica_Osteon": {
        "nome": "Natureza Esquelética",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo morto-vivo. Recebe visão no escuro e imunidade a efeitos de cansaço, metabólicos, de trevas e de veneno. Além disso, não precisa respirar, alimentar-se ou dormir. Por fim, efeitos mágicos de cura de luz causam dano a você e você não se beneficia de itens da categoria alimentação, mas dano de trevas recupera seus PV.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Morto-Vivo", "visao_escuro": True, "imunidade": ["cansaço", "metabólico", "trevas", "veneno"]}
    },
    "Preco_Nao_Vida_Osteon": {
        "nome": "Preço da Não Vida",
        "tipo": "Racial",
        "descricao": "Você precisa passar oito horas sob a luz de estrelas ou no subterrâneo. Se fizer isso, recupera PV e PM por descanso em condições normais. Caso contrário, sofre os efeitos de fome.",
        "fonte": "T20 JdA",
        "efeitos": {}
    },

    # --- SEREIA/TRITÃO ---
    "Cancao_Mares_Sereia": {
        "nome": "Canção dos Mares",
        "tipo": "Racial",
        "descricao": "Você pode lançar duas das magias a seguir: Amedrontar, Comando, Despedaçar, Enfeitiçar, Hipnotismo ou Sono (atributo-chave Carisma). Caso aprenda novamente uma dessas magias, seu custo diminui em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "magia_adicional_escolha": {"quantidade": 2, "lista": ["Amedrontar", "Comando", "Despedaçar", "Enfeitiçar", "Hipnotismo", "Sono"], "atributo": "Car"},
            "reducao_custo_se_conhecida": 1
        }
    },
    "Mestre_Tridente_Sereia": {
        "nome": "Mestre do Tridente",
        "tipo": "Racial",
        "descricao": "Para você, o tridente é uma arma simples. Além disso, você recebe +2 em rolagens de dano com azagaias, lanças e tridentes.",
        "fonte": "T20 JdA",
        "efeitos": {
            "proficiencia_simples": ["tridente"],
            "bonus_dano_arma": {
                "azagaia": 2, "lança": 2, "lança montada": 2,
                "lança de justa": 2, "lança de falange": 2, "tridente": 2
            }
        }
    },
    "Transf_Anfibia_Sereia": {
        "nome": "Transformação Anfíbia",
        "tipo": "Racial",
        "descricao": "Você pode respirar debaixo d’água e possui uma cauda que fornece deslocamento de natação 12m. Quando fora d’água, sua cauda desaparece e dá lugar a pernas (deslocamento 9m).",
        "fonte": "T20 JdA",
        "efeitos": {
            # Passivos
            "respirar_agua": True,
            "deslocamento": 9,
            "deslocamento_natacao": 12,

            # Ativável
            "habilidade_ativavel": {
                "custo": 0,
                "acao": "Livre",
                "efeito": "Alterna entre Pernas (9m) e Cauda (12m Natação).",
                "info_extra": "Altera seu tipo de deslocamento principal."
            }
        }
    },
    # --- SÍLFIDE ---
    "Asas_Borboleta_Silfide": {
        "nome": "Asas de Borboleta",
        "tipo": "Racial",
        "descricao": "Seu tamanho é Minúsculo. Você pode pairar a 1,5m do chão com deslocamento 9m. Isso permite que você ignore terreno difícil e o torna imune a dano por queda. Você pode gastar 1 PM por rodada para voar com deslocamento de 12m.",
        "fonte": "T20 JdA",
        "efeitos": {
            # --- PARTE PASSIVA ---
            "tamanho": "Minúsculo",
            "deslocamento": 9,
            "deslocamento_voo_base": 1.5,
            "imune_queda": True,
            "ignora_terreno_dificil": True,

            # --- PARTE ATIVÁVEL (BUFF) ---
            # Voo aumenta o deslocamento para 12m. Se o base é 9m, o buff é +3m.
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Livre",
                "duracao": "1 Rodada (Sustentada)",
                "efeito": "Voo com deslocamento 12m.",
                "modificadores": [
                    {
                        "atributo": "deslocamento",
                        "valor": 3,
                        "tipo_bonus": "voo"
                    }
                ]
            }
        }
    },
    "Esp_Natureza_Silfide": {
        "nome": "Espírito da Natureza",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo espírito, recebe visão na penumbra e pode falar com animais livremente.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Espírito", "visao_penumbra": True, "fala_animais": True}
    },
    "Magia_Fadas_Silfide": {
        "nome": "Magia das Fadas",
        "tipo": "Racial",
        "descricao": "Você pode lançar duas das magias a seguir (atributo-chave Carisma): Criar Ilusão, Enfeitiçar, Luz (como uma magia arcana) e Sono. Caso aprenda novamente uma dessas magias, seu custo diminui em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "magia_adicional_escolha": {"quantidade": 2, "lista": ["Criar Ilusão", "Enfeitiçar", "Luz", "Sono"], "atributo": "Car"},
            "reducao_custo_se_conhecida": 1
        }
    },

    # --- SURAGGEL ---
    "Heranca_Divina_Suraggel": {
        "nome": "Herança Divina",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo espírito e recebe visão no escuro.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Espírito", "visao_escuro": True}
    },
    "Luz_Sagrada_Aggelus": {
        "nome": "Luz Sagrada",
        "tipo": "Racial",
        "descricao": "Você recebe +2 em Diplomacia e Intuição. Além disso, pode lançar Luz (como uma magia divina; atributo-chave Carisma). Caso aprenda novamente essa magia, seu custo diminui em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "bonus_pericia": {"Diplomacia": 2, "Intuição": 2},
            "magia_adicional": {"nome": "Luz", "atributo": "Car"},
            "reducao_custo_magia": {"nomes": ["Luz"], "valor": 1}
        }
    },
    "Sombras_Prof_Sulfure": {
        "nome": "Sombras Profanas",
        "tipo": "Racial",
        "descricao": "Você recebe +2 em Enganação e Furtividade. Além disso, pode lançar Escuridão (como uma magia divina; atributo-chave Inteligência). Caso aprenda novamente essa magia, seu custo diminui em –1 PM.",
        "fonte": "T20 JdA",
        "efeitos": {
            "bonus_pericia": {"Enganação": 2, "Furtividade": 2},
            "magia_adicional": {"nome": "Escuridão", "atributo": "Int"},
            "reducao_custo_magia": {"nomes": ["Escuridão"], "valor": 1}
        }
    },

    # --- TROG ---
    "Mau_Cheiro_Trog": {
        "nome": "Mau Cheiro",
        "tipo": "Racial",
        "descricao": "Você pode gastar uma ação padrão e 2 PM para expelir um gás fétido. Todas as criaturas (exceto trogs) em alcance curto devem passar em um teste de Fortitude contra veneno (CD Con) ou ficarão enjoadas durante 1d6 rodadas. Uma criatura que passe no teste de resistência fica imune a esta habilidade por um dia.",
        "fonte": "T20 JdA",
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Padrão",
                "alcance": "Curto",
                "resistencia": "Fortitude (CD Con)",
                "efeito": "Deixa criaturas em alcance curto Enjoadas (1d6 rodadas).",
                "imunidade_pos_teste": True
            }
        }
    },
    "Mordida_Trog": {
        "nome": "Mordida",
        "tipo": "Racial",
        "descricao": "Você possui uma arma natural de mordida (dano 1d6, crítico x2, perfuração). Uma vez por rodada, quando usa a ação agredir para atacar com outra arma, pode gastar 1 PM para fazer um ataque corpo a corpo extra com a mordida.",
        "fonte": "T20 JdA",
        "efeitos": {"arma_natural": "Mordida 1d6", "ataque_extra_pm": 1}
    },
    "Reptiliano_Trog": {
        "nome": "Reptiliano",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo monstro e recebe visão no escuro, +1 na Defesa e, se estiver sem armadura ou roupas pesadas, +5 em Furtividade.",
        "fonte": "T20 JdA",
        "efeitos": {"tipo_criatura": "Monstro", "visao_escuro": True, "defesa_bonus": 1, "bonus_pericia_condicional": {"Furtividade": 5}}
    },
    "Sangue_Frio_Trog": {
        "nome": "Sangue Frio",
        "tipo": "Racial",
        "descricao": "Você sofre 1 ponto de dano adicional por dado de dano de frio.",
        "fonte": "T20 JdA",
        "efeitos": {"vulnerabilidade_dado": {"tipo": "frio", "valor": 1}}
    },

    # --- MEIO-ELFO (Versão Herós de Arton) ---
    "Ambicao_Herdada_MeioElfo": {
        "nome": "Ambição Herdada",
        "tipo": "Racial",
        "descricao": "Você recebe um poder geral ou poder único de origem a sua escolha.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            # Abre o seletor de Poderes Gerais (o frontend já trata isso)
            "poder_geral_ou_origem": 1
        }
    },
    "Entre_Dois_Mundos_MeioElfo": {
        "nome": "Entre Dois Mundos",
        "tipo": "Racial",
        "descricao": "Você recebe +1 em perícias baseadas em Carisma.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            # Nova mecânica: Aplica em qualquer perícia cujo atributo chave seja 'car'
            "bonus_pericia_atributo": {"car": 1}
        }
    },
    "Sangue_Elfico_MeioElfo": {
        "nome": "Sangue Élfico",
        "tipo": "Racial",
        "descricao": "Você recebe visão na penumbra e +1 ponto de mana a cada nível ímpar (incluindo o 1º). Além disso, é considerado um elfo para efeitos relacionados a raça.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "visao_penumbra": True,
            # Nova chave mecânica que vamos ensinar o regras.py a ler
            "pm_por_nivel_impar": 1,
            "tags_raciais": ["Elfo", "Humano"]
        }
    },
    # --- GALOKK ---
    "Forca_Titas_Galokk": {
        "nome": "Força dos Titãs",
        "tipo": "Racial",
        "descricao": "Quando acerta um ataque corpo a corpo ou de arremesso, você pode gastar 1 PM. Se fizer isso, sempre que rolar o resultado máximo em um dado de dano da arma, role um dado extra, até um limite de dados extras igual à sua Força.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "dano_explosao": {
                "custo_pm": 1,
                "limite_atributo": "for",
                "tipo_ataque": ["corpo_a_corpo", "arremesso"],
                "gatilho": "maximo_dado"
            }
        }
    },
    "Meio_Gigante_Galokk": {
        "nome": "Meio-Gigante",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo humanoide (gigante). Seu tamanho é Grande e você pode usar Força como atributo-chave de Intimidação.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tamanho": "Grande",
            "pericia_atributo_opcao": {"Intimidação": "for"},
            "tags_raciais": ["Humanoide", "Gigante"]
        }
    },
    "Infancia_Pequenos_Galokk": {
        "nome": "Infância entre os Pequenos",
        "tipo": "Racial",
        "descricao": "Você se torna treinado em uma perícia a sua escolha.",
        "fonte": "Heróis de Arton",
        "efeitos": {"pericia_escolha": 1}
    },
    # --- EIRADAAN ---
    "Essencia_Feerica_Eiradaan": {
        "nome": "Essência Feérica",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo espírito, recebe visão na penumbra e pode falar com animais livremente.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tipo_criatura": "Espírito",
            "visao_penumbra": True,
            "falar_com_animais": True
        }
    },
    "Magia_Instintiva_Eiradaan": {
        "nome": "Magia Instintiva",
        "tipo": "Racial",
        "descricao": "Você pode usar Sabedoria no lugar de seu atributo-chave de magias arcanas e Misticismo. Além disso, quando lança uma magia, você recebe +1 PM para gastar em seus aprimoramentos (não cumulativo com bolsa de pó).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            # O sistema do Galokk já lê isso e vai permitir trocar INT/CAR por SAB no Misticismo
            "pericia_atributo_opcao": {"Misticismo": "sab"},

            # Marcadores para o futuro sistema de Magias
            "atributo_magia_arcana_opcao": "sab",
            "pm_aprimoramento_bonus": 1
        }
    },
    "Sentidos_Misticos_Eiradaan": {
        "nome": "Sentidos Místicos",
        "tipo": "Racial",
        "descricao": "Você está sempre sob o efeito básico da magia Visão Mística.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_duradouras": ["Visão Mística"]
        }
    },
    "Cancao_Melancolia_Eiradaan": {
        "nome": "Canção da Melancolia",
        "tipo": "Racial",
        "descricao": "Quando faz um teste de Vontade contra efeitos mentais, você rola dois dados e usa o pior resultado.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "desvantagem_testes": {"resistencia": "Vontade", "tipo": "mental"}
        }
    },
    # --- SÁTIRO ---
    "Festeiro_Feerico_Satiro": {
        "nome": "Festeiro Feérico",
        "tipo": "Racial",
        "descricao": "Você é uma criatura do tipo espírito, recebe visão na penumbra e +2 em Atuação e Fortitude.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tipo_criatura": "Espírito",
            "visao_penumbra": True,
            "bonus_pericia": {"Atuação": 2, "Fortitude": 2}
        }
    },
    "Instrumentista_Magico_Satiro": {
        "nome": "Instrumentista Mágico",
        "tipo": "Racial",
        "descricao": "Se estiver empunhando um instrumento musical, você pode lançar as magias Amedrontar, Enfeitiçar, Hipnotismo e Sono (atributo-chave Carisma). Caso aprenda novamente uma dessas magias, seu custo diminui em –1 PM.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_conhecidas": ["Amedrontar", "Enfeitiçar", "Hipnotismo", "Sono"],
            "requisito_magia": "Instrumento Musical",
            "atributo_magia_fixo": "car",  # Sempre usa Carisma para essas
            "reducao_custo_reaprendizado": 1
        }
    },
    "Marrada_Satiro": {
        "nome": "Marrada",
        "tipo": "Racial",
        "descricao": "Você possui uma arma natural de marrada (dano 1d6, crítico x2, impacto). Uma vez por rodada, quando usa a ação agredir com outra arma, pode gastar 1 PM para fazer um ataque extra com a marrada.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "arma_natural": {
                "nome": "Marrada",
                "dano": "1d6",
                "critico": "x2",
                "tipo": "Impacto",
                "alcance": "Curto"
            },
            "ataque_extra": {"custo_pm": 1, "gatilho": "agredir_outra_arma"}
        }
    },
    "Pernas_Caprinas_Satiro": {
        "nome": "Pernas Caprinas",
        "tipo": "Racial",
        "descricao": "Seu deslocamento é 12m e você pode usar Destreza como atributo-chave de Atletismo (em vez de Força).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "deslocamento": 12,
            # Usa o sistema flexível que criamos para o Galokk
            "pericia_atributo_opcao": {"Atletismo": "des"}
        }
    },
    # --- DUENDE ---
    "Natureza_Duende": {
        "nome": "Natureza",
        "tipo": "Racial",
        "descricao": "Escolha sua natureza (Animal, Vegetal ou Mineral).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "poder_escolha": [
                "Natureza_Animal_Duende",
                "Natureza_Vegetal_Duende",
                "Natureza_Mineral_Duende"
            ],
            "qtd_escolhas": 1,
            "tipo_criatura": "Espírito"
        }
    },
    "Natureza_Animal_Duende": {
        "nome": "Natureza Animal",
        "tipo": "Racial",
        "descricao": "Feito de carne e osso. Recebe +1 em um atributo a sua escolha.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "atributo_bonus_escolha": 1  # A regra permite acumular com o passo 3
        }
    },
    "Natureza_Vegetal_Duende": {
        "nome": "Natureza Vegetal",
        "tipo": "Racial",
        "descricao": "Feito de plantas. Imune a atordoamento e metamorfose (mas vulnerável a efeitos contra plantas). Florescer Feérico: cura PV gastando PM.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "imunidade": ["Atordoamento", "Metamorfose"],
            "habilidade_ativavel": {
                "nome": "Florescer Feérico",
                "custo": 0,  # Custo variável
                "descricao": "Gaste PM (limitado pela Con) para curar 2d8 PV por PM no início do próximo turno."
            }
        }
    },
    "Natureza_Mineral_Duende": {
        "nome": "Natureza Mineral",
        "tipo": "Racial",
        "descricao": "Você é feito de material inorgânico (argila, rocha, cristal ou vidro). Recebe imunidade a efeitos de metabolismo e redução de corte, fogo e perfuração 5, mas não se beneficia de itens da categoria alimentação.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "imunidade": ["Metabolismo"],
            "sem_beneficio_alimentacao": True,
            "resistencia_rd": {"Corte": 5, "Fogo": 5, "Perfuração": 5}
        }
    },

    "Tamanho_Duende": {
        "nome": "Tamanho",
        "tipo": "Racial",
        "descricao": "Escolha seu tamanho entre Minúsculo, Pequeno, Médio ou Grande.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "poder_escolha": [
                "Tamanho_Minusculo_Duende", "Tamanho_Pequeno_Duende",
                "Tamanho_Medio_Duende", "Tamanho_Grande_Duende"
            ],
            "qtd_escolhas": 1
        }
    },
    "Tamanho_Minusculo_Duende": {
        "nome": "Minúsculo",
        "tipo": "Racial",
        "descricao": "Você é Minúsculo (+5 em Furtividade, -5 em manobras de combate, usa armas reduzidas), possui deslocamento base 6m e sofre -1 em Força.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tamanho": "Minúsculo",
            "deslocamento": 6,
            "atributo_bonus": {"for": -1},
            "penalidade_manobras": -5,
            "armas_reduzidas": True
        }
    },
    "Tamanho_Pequeno_Duende": {
        "nome": "Pequeno",
        "tipo": "Racial",
        "descricao": "Você é Pequeno (+2 em Furtividade, -2 em manobras de combate) e possui deslocamento base 6m.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tamanho": "Pequeno",
            "deslocamento": 6,
            "penalidade_manobras": -2
        }
    },
    "Tamanho_Medio_Duende": {
        "nome": "Médio",
        "tipo": "Racial",
        "descricao": "Você é Médio (sem modificadores por tamanho) e possui deslocamento base 9m.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tamanho": "Médio",
            "deslocamento": 9
        }
    },
    "Tamanho_Grande_Duende": {
        "nome": "Grande",
        "tipo": "Racial",
        "descricao": "Você é Grande (-2 em Furtividade, +2 em manobras de combate, usa armas aumentadas), possui deslocamento base 9m e sofre -1 em Destreza.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "tamanho": "Grande",
            "deslocamento": 9,
            "atributo_bonus": {"des": -1},
            "bonus_manobras": 2,
            "armas_aumentadas": True
        }
    },

    "Dons_Duende": {
        "nome": "Dons",
        "tipo": "Racial",
        "descricao": "Escolha dois atributos diferentes. Você recebe +1 em cada atributo escolhido (não pode colocar +2 no mesmo atributo; se for Natureza Animal, pode acumular com o +1 da natureza).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "atributos_diferentes_escolha": 2
        }
    },

    "Presentes_Duende": {
        "nome": "Presentes de Magia e Caos",
        "tipo": "Racial",
        "descricao": "Escolha três poderes mágicos da lista de presentes (CD Car, salvo indicação). Uma vez por patamar, você pode escolher um presente no lugar de um poder de classe.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "poder_escolha": [
                "Afinidade_Agua_Duende", "Afinidade_Fogo_Duende", "Afinidade_Veg_Duende",
                "Encantar_Objetos_Duende", "Enfeiticar_Duende", "Invisibilidade_Duende",
                "Lingua_Natureza_Duende", "Maldicao_Duende", "Mais_La_Duende",
                "Metamorfose_Duende", "Sonhos_Profeticos_Duende", "Velocidade_Duende",
                "Visao_Feerica_Duende", "Voo_Duende"
            ],
            "qtd_escolhas": 3
        }
    },
    # --- LISTA DE PRESENTES ---
    "Afinidade_Agua_Duende": {
        "nome": "Afinidade Elemental (Água)",
        "tipo": "Racial",
        "descricao": "Deslocamento de natação igual ao seu deslocamento base. Pode lançar Criar Elementos (apenas água) e Névoa (atributo-chave Car; -1 PM se aprender novamente).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_conhecidas": ["Criar Elementos", "Névoa"],
            "atributo_magia_fixo": "car",
            "reducao_custo_reaprendizado": 1,
            "deslocamento_natacao_igual_base": True
        }
    },
    "Afinidade_Fogo_Duende": {
        "nome": "Afinidade Elemental (Fogo)",
        "tipo": "Racial",
        "descricao": "Redução de fogo 5. Pode lançar Criar Elementos (apenas fogo) e Explosão de Chamas (atributo-chave Car; -1 PM se aprender novamente).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_conhecidas": ["Criar Elementos", "Explosão de Chamas"],
            "atributo_magia_fixo": "car",
            "resistencia_rd": {"Fogo": 5},
            "reducao_custo_reaprendizado": 1
        }
    },
    "Afinidade_Veg_Duende": {
        "nome": "Afinidade Elemental (Vegetação)",
        "tipo": "Racial",
        "descricao": "Atravessa terrenos difíceis naturais sem redução de deslocamento. Pode lançar Armamento da Natureza e Controlar Plantas (atributo-chave Car; -1 PM se aprender novamente).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_conhecidas": ["Armamento da Natureza", "Controlar Plantas"],
            "atributo_magia_fixo": "car",
            "imunidade": ["Terreno Difícil (Natural)"],
            "reducao_custo_reaprendizado": 1
        }
    },
    "Encantar_Objetos_Duende": {
        "nome": "Encantar Objetos",
        "tipo": "Racial",
        "descricao": "Gaste uma ação de movimento e 3 PM para tocar um item e colocar nele um encanto pertinente sem pré-requisitos até o fim da cena (ou até usar novamente).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "habilidade_ativavel": {"custo": 3, "descricao": "Encantar item temporariamente (ação de movimento)."}
        }
    },
    "Enfeiticar_Duende": {
        "nome": "Enfeitiçar (Poder)",
        "tipo": "Racial",
        "descricao": "Você pode lançar Enfeitiçar e usar seus aprimoramentos como se tivesse acesso aos mesmos círculos de magia que um arcanista de seu nível (CD Car).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_conhecidas": ["Enfeitiçar"],
            "atributo_magia_fixo": "car",
            "circulos_como_arcanista": True
        }
    },
    "Invisibilidade_Duende": {
        "nome": "Invisibilidade (Poder)",
        "tipo": "Racial",
        "descricao": "Você pode lançar Invisibilidade e usar seus aprimoramentos como se tivesse acesso aos mesmos círculos de magia que um arcanista de seu nível (CD Car).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "magias_conhecidas": ["Invisibilidade"],
            "atributo_magia_fixo": "car",
            "circulos_como_arcanista": True
        }
    },
    "Lingua_Natureza_Duende": {
        "nome": "Língua da Natureza",
        "tipo": "Racial",
        "descricao": "Recebe +2 em Adestramento e Sobrevivência e pode falar com animais e plantas (como Voz Divina).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "bonus_pericia": {"Adestramento": 2, "Sobrevivência": 2},
            "magias_duradouras": ["Voz Divina"]
        }
    },
    "Maldicao_Duende": {
        "nome": "Maldição",
        "tipo": "Racial",
        "descricao": "Ação padrão e 3 PM: amaldiçoa 1 criatura em alcance curto (CD Car; Fortitude ou Vontade escolhida na aquisição). Permanente até cancelar (livre) ou Purificação +7 PM; máx. 1 ativa. Efeitos: Apatia Profunda, Coração de Geleia, Envelhecimento Súbito, Loucura do Verão, Mil Verrugas ou Ruína do Corpo.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "habilidade_ativavel": {"custo": 3, "descricao": "Amaldiçoar criatura em alcance curto (permanente até cancelada)."}
        }
    },
    "Mais_La_Duende": {
        "nome": "Mais Lá do que Aqui",
        "tipo": "Racial",
        "descricao": "Ação padrão e 2 PM: faz seu corpo (exceto uma parte) desaparecer pela cena, recebendo camuflagem leve e +5 em Furtividade.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "descricao": "Camuflagem leve e +5 Furtividade pela cena.",
                "modificadores": [{"atributo": "Furtividade", "valor": 5}]
            }
        }
    },
    "Metamorfose_Duende": {
        "nome": "Metamorfose Animal",
        "tipo": "Racial",
        "descricao": "Escolha uma forma selvagem básica do druida. Gaste ação completa e 3 PM para assumir essa forma, mantendo capacidade de falar e lançar magias.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "habilidade_ativavel": {"custo": 3, "descricao": "Assumir Forma Selvagem básica (mantém fala e magias)."}
        }
    },
    "Sonhos_Profeticos_Duende": {
        "nome": "Sonhos Proféticos",
        "tipo": "Racial",
        "descricao": "Uma vez por cena, gaste 3 PM e role 1d20; até o fim da cena, pode substituir o d20 de um teste de qualquer criatura em alcance curto pelo resultado rolado.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "habilidade_ativavel": {"custo": 3, "descricao": "Substituir d20 de teste em alcance curto."}
        }
    },
    "Velocidade_Duende": {
        "nome": "Velocidade do Pensamento",
        "tipo": "Racial",
        "descricao": "No seu primeiro turno em cada cena, gaste 2 PM para realizar uma ação padrão adicional (você pula seu turno na segunda rodada).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "habilidade_ativavel": {"custo": 2, "descricao": "Ação padrão adicional na 1ª rodada (pula 2ª rodada)."}
        }
    },
    "Visao_Feerica_Duende": {
        "nome": "Visão Feérica",
        "tipo": "Racial",
        "descricao": "Recebe visão na penumbra e está permanentemente sob efeito de Visão Mística com o aprimoramento de enxergar criaturas e objetos invisíveis.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "visao_penumbra": True,
            "enxergar_invisivel": True,
            "magias_duradouras": ["Visão Mística"]
        }
    },
    "Voo_Duende": {
        "nome": "Voo",
        "tipo": "Racial",
        "descricao": "Flutua 1,5m acima do chão com deslocamento igual ao deslocamento base +3m (ignora terreno difícil e imune a dano por queda enquanto consciente). Pode gastar 1 PM/rodada para voar com deslocamento base +6m.",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "imunidade": ["Dano de Queda", "Terreno Difícil"],
            "deslocamento_bonus": 3,
            "habilidade_ativavel": {
                "custo": 1,
                "nome_ativacao": "Voar Alto",
                "duracao": "Rodada",
                "modificadores": [
                    {"atributo": "deslocamento", "valor": 3},
                    {"atributo": "Voo", "valor": 1}
                ]
            }
        }
    },

    # --- LIMITAÇÕES E TABU ---
    "Limitacoes_Duende": {
        "nome": "Limitações de Duende",
        "tipo": "Racial",
        "descricao": "Aversão a Ferro (+1 dano/dado de ferro ou aço; 1d6/rodada ao empunhar ou vestir ferro/aço), Aversão a Sinos (alquebrado e esmorecido até o fim da cena; 1 em 1d6 em cidades/aldeias) e Tabu (-5 em Diplomacia, Iniciativa, Luta ou Percepção; desrespeitar: dia 1 fatigado incurável, dia 2 exausto, dia 3 morte).",
        "fonte": "Heróis de Arton",
        "efeitos": {
            "poder_escolha": [
                "Tabu_Diplomacia", "Tabu_Iniciativa",
                "Tabu_Luta", "Tabu_Percepcao"
            ],
            "qtd_escolhas": 1,
            "aversao_ferro": True,
            "aversao_sinos": True,
            "descricao_extra": "⚠️ Aversão a Ferro: +1 dano/dado de armas de ferro/aço; 1d6 dano/rodada se usar item de ferro/aço.\n🔔 Aversão a Sinos: Alquebrado e esmorecido até o fim da cena (1 em 1d6 em cidades/aldeias)."
        }
    },
    "Tabu_Diplomacia": {
        "nome": "Tabu (Diplomacia)",
        "tipo": "Racial",
        "descricao": "Você possui um tabu social complexo. Penalidade de -5 em Diplomacia.",
        "fonte": "Heróis de Arton",
        "efeitos": {"bonus_pericia": {"Diplomacia": -5}}
    },
    "Tabu_Iniciativa": {
        "nome": "Tabu (Iniciativa)",
        "tipo": "Racial",
        "descricao": "Seu tabu o torna hesitante. Penalidade de -5 em Iniciativa.",
        "fonte": "Heróis de Arton",
        "efeitos": {"bonus_pericia": {"Iniciativa": -5}}
    },
    "Tabu_Luta": {
        "nome": "Tabu (Luta)",
        "tipo": "Racial",
        "descricao": "Seu tabu restringe sua violência. Penalidade de -5 em Luta.",
        "fonte": "Heróis de Arton",
        "efeitos": {"bonus_pericia": {"Luta": -5}}
    },
    "Tabu_Percepcao": {
        "nome": "Tabu (Percepção)",
        "tipo": "Racial",
        "descricao": "Seu tabu exige cobrir os olhos ou ignorar fatos. Penalidade de -5 em Percepção.",
        "fonte": "Heróis de Arton",
        "efeitos": {"bonus_pericia": {"Percepção": -5}}
    }
}

from .dados_habilidades_raciais_ameacas import DADOS_HABILIDADES_RACIAIS_AMEACAS

DADOS_HABILIDADES_RACIAIS.update(DADOS_HABILIDADES_RACIAIS_AMEACAS)

from .dados_habilidades_raciais_bestiario import DADOS_HABILIDADES_RACIAIS_BESTIARIO

DADOS_HABILIDADES_RACIAIS.update(DADOS_HABILIDADES_RACIAIS_BESTIARIO)

from .dados_suraggel_variantes import gerar_habilidades_raciais_suraggel

DADOS_HABILIDADES_RACIAIS.update(gerar_habilidades_raciais_suraggel())
