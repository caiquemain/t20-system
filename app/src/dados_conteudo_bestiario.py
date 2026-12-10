# -*- coding: utf-8 -*-
"""Conteúdo de jogador do suplemento Bestiário de Arton:
- Poderes (Controlar Licantropia, Alma da Fornalha)
- Magias (Megalon, Conjurar Noggs)
- Equipamentos (Machado de Lenha, Veneno Ósseo)
- 26 Parceiros e Familiares da Tabela A-2
"""

FONTE_BESTIARIO = "Bestiário de Arton"

# ------------------------------------------------------------------
# 1. PODERES
# ------------------------------------------------------------------
DADOS_PODERES_BESTIARIO = {
    "Controlar Licantropia": {
        "nome": "Controlar Licantropia",
        "tipo": "Poder Geral (Destino)",
        "requisitos": ["Saber que contraiu licantropia"],
        "descricao": (
            "Você aprendeu uma forma de controlar sua licantropia. Você ainda é afetado quando "
            "presencia algum tipo de violência, mas, quando faz um teste de Vontade para impedir a "
            "transformação, rola dois dados e usa o melhor resultado. Se não estiver transformado pela "
            "maldição, você pode gastar uma ação completa e 3 PM para assumir sua forma híbrida ou "
            "de animal, mantendo o controle sobre suas ações. Cada transformação dura pelo tempo que "
            "você quiser, mas você reverte à forma normal se ficar inconsciente ou morrer. Por fim, "
            "habilidades e efeitos que afetam a Forma Selvagem de um druida se aplicam às suas formas "
            "de licantropo."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 3,
                "acao": "Completa",
                "duracao": "Até reverter",
                "efeito": (
                    "Assume a forma híbrida ou de animal mantendo o controle; efeitos de Forma Selvagem "
                    "aplicam-se às suas formas de licantropo."
                ),
            },
        },
    },
    "Alma da Fornalha": {
        "nome": "Alma da Fornalha",
        "tipo": "Poder Geral (Raça)",
        "racas": ["Salamandra"],
        "requisitos": ["Raça: Salamandra", "7º nível de personagem"],
        "descricao": (
            "Sua redução de fogo se torna imunidade a fogo e, quando usa Calor Natural, você pode "
            "pagar +2 PM para aumentar o dano de fogo dos ataques para +2d6."
        ),
        "fonte": FONTE_BESTIARIO,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Padrão",
                "duracao": "Cena",
                "efeito": "Imunidade a fogo; pagar +2 PM em Calor Natural eleva o bônus de fogo para +2d6.",
            },
        },
    },
}

# ------------------------------------------------------------------
# 2. MAGIAS
# ------------------------------------------------------------------
DADOS_MAGIAS_BESTIARIO = {
    "Megalon": {
        "nome": "Megalon",
        "fonte": FONTE_BESTIARIO,
        "circulo": 3,
        "escola": "Encantamento",
        "tipo": "Universal",
        "custo_pm": 6,
        "execucao": "Padrão",
        "alcance": "Toque",
        "alvo": "1 animal ou monstro",
        "duracao": "Cena",
        "resistencia": "Vontade evita",
        "descricao": (
            "Esta magia afeta apenas criaturas irracionais (Int –5 ou –4). Ela aumenta o tamanho do "
            "alvo em uma categoria e fornece Força +4 e redução de dano 5. Se o alvo for um "
            "parceiro, ele passa a fornecer +2 na Defesa e, uma vez por rodada, +1d12 em uma "
            "rolagem de dano corpo a corpo. Estes benefícios se acumulam com quaisquer outros "
            "fornecidos pelo parceiro."
        ),
        "efeitos": {},
        "aprimoramentos": [
            {
                "custo": "+2 PM",
                "descricao": "Muda o bônus de dano fornecido pelo parceiro para +2d8.",
                "efeitos": {},
            },
            {
                "custo": "+2 PM",
                "descricao": "Muda o bônus na Defesa fornecido pelo parceiro para +5.",
                "efeitos": {},
            },
            {
                "custo": "+4 PM",
                "descricao": "Além do normal, o parceiro fornece redução de dano 5.",
                "efeitos": {},
            },
            {
                "custo": "+4 PM",
                "descricao": (
                    "Muda o aumento de tamanho para duas categorias e o bônus em Força para +6. "
                    "Requer 4º círculo."
                ),
                "efeitos": {},
            },
        ],
    },
    "Conjurar Noggs": {
        "nome": "Conjurar Noggs",
        "fonte": FONTE_BESTIARIO,
        "circulo": 2,
        "escola": "Convocação",
        "tipo": "Arcana",
        "custo_pm": 3,
        "execucao": "Completa",
        "alcance": "Curto",
        "alvo": "4 noggs conjurados",
        "duracao": "Sustentada",
        "resistencia": "",
        "descricao": (
            "Você conjura quatro noggs capangas de tamanho Médio em espaços desocupados dentro do "
            "alcance. Você pode gastar uma ação de movimento para fazer os noggs andarem (eles têm "
            "deslocamento 9m) ou uma ação padrão para fazê-los causar dano a criaturas adjacentes "
            "(2d6 pontos de dano de corte cada). Os noggs são construtos com For 3, Des 1, Def 15 e "
            "todos os outros atributos nulos; eles têm 11 PV e falham automaticamente em qualquer "
            "teste de resistência ou oposto, mas são imunes a ácido e têm redução de corte e "
            "perfuração 5. Eles desaparecem quando são reduzidos a 0 PV ou no fim da cena. Os noggs "
            "não agem sem receber uma ordem. Usos criativos para capangas fora de combate ficam a "
            "critério do mestre."
        ),
        "rolagem": {"formula": "2d6", "tipo": "dano", "tipo_dano": "corte"},
        "efeitos": {},
        "aprimoramentos": [
            {
                "custo": "+2 PM",
                "descricao": "Aumenta o número de noggs conjurados em +1.",
                "efeitos": {},
            },
            {
                "custo": "+2 PM",
                "descricao": (
                    "Os noggs ganham a capacidade de atacar em equipe. Quando mais de um nogg ataca "
                    "a mesma criatura no mesmo turno, seu dano total é somado e aplicado ao alvo "
                    "como se fosse uma única fonte de dano. Requer 3º círculo."
                ),
                "efeitos": {},
            },
        ],
    },
}

# ------------------------------------------------------------------
# 3. EQUIPAMENTOS
# ------------------------------------------------------------------
DADOS_ARMAS_BESTIARIO = {
    "Machado de Lenha": {
        "categoria": "Simples",
        "proposito": "Corpo a Corpo",
        "empunhadura": "Uma Mão",
        "preco": 15,
        "dano": "1d6",
        "critico": "x3",
        "alcance": None,
        "tipo": "Corte",
        "espacos": 1,
        "espaco": 1,
        "habilidades": ["Ignora 5 RD de objetos e construtos"],
        "ignora_rd_objetos_construtos": 5,
        "fonte": FONTE_BESTIARIO,
        "descricao": (
            "Uma ferramenta comum. Sua lâmina projetada para cortar madeira rígida é capaz de "
            "ignorar 5 pontos de RD de objetos e construtos."
        ),
    },
}

DADOS_GERAIS_BESTIARIO = {
    "Veneno Ósseo": {
        "subcategoria": "Venenos",
        "preco": 20,
        "espacos": 0.5,
        "espaco": 0.5,
        "notas": "Inalação: perde 4d4 PV e fica sangrando (perde 2d4 PV). Exclusivo dos driggs.",
        "descricao": (
            "Este veneno de pó ósseo é fabricado a partir de uma combinação de técnicas e habilidades "
            "inatas dos driggs, por isso não pode ser produzido por outros alquimistas. A poeira fina "
            "de ossos tratados corrói as fossas nasais e causa sangramentos terríveis. "
            "Inalação, perde 4d4 PV e fica sangrando (perde 2d4 PV)."
        ),
        "fonte": FONTE_BESTIARIO,
    },
}

# ------------------------------------------------------------------
# 4. FAMILIARES & PARCEIROS DA TABELA A-2 (p. 183)
# ------------------------------------------------------------------
FAMILIARES_BESTIARIO_NOMES = [
    "Canifado",
    "Grifilho",
    "Lagarto-elétrico",
    "Vestígio da Encruzilhada",
    "Vestígio da Transformação",
    "Vestígio do Limiar",
]

DADOS_PARCEIROS_BESTIARIO = [
    {
        "nome": "Abelha-grifo",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 19,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "Seu deslocamento muda para 15m e você recebe deslocamento de escalada 15m.",
        "veterano": "Como iniciante, mais +2 em testes de agarrar e deslocamento de voo 15m.",
        "mestre": (
            "Como veterano, mas aumenta os deslocamentos fornecidos para 18m e você recebe uma "
            "ação de movimento extra por turno (apenas para se deslocar)."
        ),
        "familiar": None,
        "efeito": (
            "Montaria (Grande) voadora e escaladora; em estágios avançados melhora agarrar, voo e "
            "concede ação de movimento extra para deslocamento."
        ),
        "restricoes": "Larvas precisam ser alimentadas com mel de abelha-grifo durante a criação.",
    },
    {
        "nome": "Alce",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 21,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "Seu deslocamento muda para 12m e você recebe +2 em testes de ataque quando faz investidas.",
        "veterano": (
            "Uma vez por rodada, você recebe +1d6 em uma rolagem de dano corpo a corpo "
            "(ou +2d6 se for de uma investida)."
        ),
        "mestre": (
            "Quando faz uma investida, você pode usar Ataque Pesado. Caso possua esse poder, "
            "recebe +2 no teste de manobra."
        ),
        "familiar": None,
        "efeito": "Montaria (Grande) focada em investidas, dano adicional em investidas e manobras.",
        "restricoes": None,
    },
    {
        "nome": "Aranha engenhoca",
        "categoria": "Engenhômato",
        "tipo": "Engenhômato (—)",
        "pagina": 67,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": None,
        "efeito": (
            "Parceiro engenhômato que conta como uma engenhoca de Teia e aumenta em +1 a CD dos "
            "testes de Reflexos para resistir às suas engenhocas. Evolui pelos níveis do poder "
            "Autômato (iniciante no 7º nível, veterano no 15º)."
        ),
        "restricoes": "Apenas personagens com o poder Autômato podem fabricar e manter engenhômatos.",
    },
    {
        "nome": "Aspecto de Azgher",
        "categoria": "Aspecto",
        "tipo": "Aspecto (Veterano)",
        "pagina": 27,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": (
            "Fornece redução de dano de luz, fogo, frio e trevas 5 e permite usar o poder Espada "
            "Solar (se já possuir, o dano de fogo dele aumenta em mais um dado do mesmo tipo)."
        ),
        "mestre": None,
        "familiar": None,
        "efeito": "Parceiro veterano que concede RD elemental 5 e Espada Solar.",
        "restricoes": (
            "Apoia apenas devotos de Azgher de nível maior que o dele (ND 5); deixa de apoiar se "
            "violar Obrigações & Restrições."
        ),
    },
    {
        "nome": "Aspecto de Hyninn",
        "categoria": "Aspecto",
        "tipo": "Aspecto (Veterano)",
        "pagina": 27,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": (
            "Fornece +2 em Jogatina e Ladinagem e permite usar um poder de Armadilha do caçador "
            "(mágica, sem necessidade de materiais propícios e oculta). Se já possuir Armadilha, "
            "+2 na CD de todas as suas armadilhas."
        ),
        "mestre": None,
        "familiar": None,
        "efeito": "Parceiro veterano que auxilia Jogatina/Ladinagem e concede poder de Armadilha.",
        "restricoes": "Deixa de apoiar se você violar as Obrigações & Restrições de Hyninn.",
    },
    {
        "nome": "Aspecto de Megalokk",
        "categoria": "Aspecto",
        "tipo": "Aspecto (Veterano)",
        "pagina": 28,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": (
            "Fornece benefícios de 4 parceiros iniciantes diferentes (exceto montaria), podendo "
            "ativar 2 por vez e trocar como ação livre no início do turno; também permite rolar "
            "um dado adicional em Percepção e usar o melhor."
        ),
        "mestre": None,
        "familiar": None,
        "efeito": "Parceiro veterano versátil (4 tipos iniciantes, 2 ativos) com vantagem em Percepção.",
        "restricoes": "Deixa de apoiar se você violar as Obrigações & Restrições de Megalokk.",
    },
    {
        "nome": "Aspecto de Sszzaas",
        "categoria": "Aspecto",
        "tipo": "Aspecto / Falso Amigo (Veterano)",
        "pagina": 32,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": (
            "Com Mudar Forma recebe +10 em Enganação; alternativamente, com o suplemento Ameaças "
            "de Arton, age como um falso amigo veterano de qualquer tipo (p. 327)."
        ),
        "mestre": None,
        "familiar": None,
        "efeito": "Age como um falso amigo veterano de qualquer tipo.",
        "restricoes": "Natureza traiçoeira ligada a Sszzaas.",
    },
    {
        "nome": "Aspecto de Tenebra",
        "categoria": "Aspecto",
        "tipo": "Aspecto / Familiar (Veterano)",
        "pagina": 33,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": (
            "Atua como um familiar gato (T20, p. 38) e permite lançar Escuridão e Toque Vampírico "
            "(se já conhecer, –1 PM no custo, cumulativo com poderes concedidos de Tenebra)."
        ),
        "mestre": None,
        "familiar": "Atua como familiar gato e concede/reduz Escuridão e Toque Vampírico.",
        "efeito": "Parceiro veterano com benefícios de familiar gato e magias sombrias.",
        "restricoes": "Deixa de apoiar se você violar as Obrigações & Restrições de Tenebra.",
    },
    {
        "nome": "Aspecto de Thwor",
        "categoria": "Aspecto",
        "tipo": "Aspecto (Veterano)",
        "pagina": 33,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": (
            "Fornece +2 na Defesa e em testes para empurrar; ao atacar corpo a corpo, pode gastar "
            "1 PM para causar +1d12 de impacto e fazer manobra empurrar como ação livre se acertar."
        ),
        "mestre": None,
        "familiar": None,
        "efeito": "Parceiro veterano defensivo e de impacto/empurrão.",
        "restricoes": "Deixa de apoiar se você violar as Obrigações & Restrições de Thwor.",
    },
    {
        "nome": "Canifado",
        "categoria": "Especial / Familiar",
        "tipo": "Especial (vigilante) ou familiar",
        "pagina": 39,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "+2 em Percepção e Sobrevivência.",
        "veterano": "Você pode lançar a magia Leque Cromático (atributo-chave Carisma).",
        "mestre": (
            "Uma vez por rodada, pode aumentar para curto o alcance de uma de suas habilidades "
            "com alcance de toque que tenha como alvo um aliado."
        ),
        "familiar": "Permite lançar Leque Cromático (–1 PM se aprender novamente essa magia).",
        "efeito": "Parceiro especial (vigilante) ou familiar feérico.",
        "restricoes": None,
    },
    {
        "nome": "Cão engenhoca",
        "categoria": "Engenhômato",
        "tipo": "Engenhômato (—)",
        "pagina": 67,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": None,
        "efeito": (
            "Parceiro engenhômato que conta como uma engenhoca de Arma Espiritual e fornece +1 "
            "em testes de ataque corpo a corpo."
        ),
        "restricoes": "Apenas personagens com o poder Autômato podem fabricar e manter engenhômatos.",
    },
    {
        "nome": "Chacal",
        "categoria": "Especial",
        "tipo": "Especial (perseguidor)",
        "pagina": 47,
        "fonte": FONTE_BESTIARIO,
        "iniciante": (
            "Seu deslocamento muda para 12m e você recebe uma ação de movimento extra por turno "
            "(apenas para se deslocar)."
        ),
        "veterano": (
            "Como iniciante, mais +2 em Furtividade e, uma vez por rodada, +1d6 em uma rolagem "
            "de dano corpo a corpo."
        ),
        "mestre": (
            "Como veterano; além disso, uma vez por rodada, ao acertar um ataque corpo a corpo, "
            "pode fazer a manobra derrubar como ação livre."
        ),
        "familiar": None,
        "efeito": (
            "Especial (perseguidor) conforme Tabela A-2; também atua como montaria (Pequeno) para "
            "raças muito pequenas conforme p. 47."
        ),
        "restricoes": "Como montaria, adequado apenas para criaturas Pequenas ou menores.",
    },
    {
        "nome": "Corcel das trevas",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 50,
        "fonte": FONTE_BESTIARIO,
        "iniciante": (
            "Seu deslocamento muda para 12m e você recebe uma ação de movimento extra por turno "
            "(apenas para se deslocar)."
        ),
        "veterano": (
            "Como iniciante, mas seu deslocamento muda para voo 15m e, uma vez por rodada, quando "
            "causa dano, causa +1d6 pontos de dano de frio."
        ),
        "mestre": (
            "Como veterano, mais redução de frio 10 e dano de frio adicional aumentado para +1d8."
        ),
        "familiar": None,
        "efeito": "Montaria (Grande) sombria e voadora com bônus de frio e ação de movimento extra.",
        "restricoes": "Só segue devotos de Tenebra.",
    },
    {
        "nome": "Coruja engenhoca",
        "categoria": "Engenhômato",
        "tipo": "Engenhômato (—)",
        "pagina": 67,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": None,
        "efeito": (
            "Parceiro engenhômato que conta como uma engenhoca de Orientação e fornece +2 em "
            "testes de uma perícia originalmente baseada em Sabedoria (definida na fabricação)."
        ),
        "restricoes": "Apenas personagens com o poder Autômato podem fabricar e manter engenhômatos.",
    },
    {
        "nome": "Coruja-gigante",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 51,
        "fonte": FONTE_BESTIARIO,
        "iniciante": (
            "Recebe resistência a magia +2 e +2 em Intuição (iniciante é muito jovem para servir "
            "como montaria)."
        ),
        "veterano": "Pode ser usada como montaria, mudando seu deslocamento para 9m (voo 12m).",
        "mestre": (
            "Deslocamento de voo muda para 15m, resistência a magia para +5 e bônus em Intuição "
            "para +5."
        ),
        "familiar": None,
        "efeito": "Montaria (Grande) alada que concede bônus em resistência a magia e Intuição.",
        "restricoes": "No estágio iniciante não pode ser montada.",
    },
    {
        "nome": "Golfinho",
        "categoria": "Especial",
        "tipo": "Especial (combatente)",
        "pagina": 86,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "Uma vez por rodada, você recebe +1d8 em uma rolagem de dano corpo a corpo.",
        "veterano": (
            "Você pode usar o poder Ímpeto (se já possuir, o bônus em deslocamento dele aumenta para 9m)."
        ),
        "mestre": (
            "Uma vez por rodada, gaste 1 PM para emitir raio sônico em alcance curto: alvo fica "
            "atordoado por 1 rodada (1x/cena) e sofre 4d6 mental (Fort CD Car reduz à metade e "
            "evita). Requer que você e o alvo estejam no mesmo corpo d'água."
        ),
        "familiar": None,
        "efeito": "Parceiro especial (combatente) aquático com dano extra, Ímpeto e raio sônico.",
        "restricoes": "Raio sônico (Mestre) exige estar no mesmo corpo d'água que o alvo.",
    },
    {
        "nome": "Grifilho",
        "categoria": "Especial / Familiar",
        "tipo": "Especial (perseguidor) ou familiar",
        "pagina": 87,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "Você recebe +2 em Furtividade e Percepção.",
        "veterano": "Você pode usar Esquiva (se já possuir, o bônus fornecido aumenta em +1).",
        "mestre": "Quando faz uma investida, você causa +3d4 pontos de dano.",
        "familiar": "Permite gastar 1 PM ao lançar uma magia com alcance de toque para receber +2 na CD.",
        "efeito": "Parceiro especial (perseguidor) ou familiar.",
        "restricoes": None,
    },
    {
        "nome": "Grifo celestial",
        "categoria": "Montaria",
        "tipo": "Montaria (Enorme)",
        "pagina": 88,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "Seu deslocamento muda para 12m (normal e de voo).",
        "veterano": (
            "Você recebe uma ação de movimento extra por turno (apenas para se deslocar) e, uma "
            "vez por rodada, +1d6 em uma rolagem de dano corpo a corpo."
        ),
        "mestre": (
            "Seu deslocamento (normal e de voo) muda para 18m e o bônus na rolagem de dano aumenta "
            "para +2d6."
        ),
        "familiar": None,
        "efeito": "Montaria (Enorme) celestial de alta velocidade e dano adicional.",
        "restricoes": "Só segue devotos de Allihanna.",
    },
    {
        "nome": "Hipogrifo",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 94,
        "fonte": FONTE_BESTIARIO,
        "iniciante": (
            "Recebe +1 em Iniciativa, Reflexos e Defesa (filhote; ainda não pode ser usado como montaria)."
        ),
        "veterano": "Como iniciante, mas pode ser usado como montaria, mudando seu deslocamento para voo 18m.",
        "mestre": "Como veterano, mais uma ação de movimento extra por turno (apenas para se deslocar).",
        "familiar": None,
        "efeito": "Montaria (Grande) alada veloz com bônus em Iniciativa, Reflexos e Defesa.",
        "restricoes": "No estágio iniciante é filhote e não pode ser montado.",
    },
    {
        "nome": "Hipogrifo de Nimb",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 95,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": (
            "Seu deslocamento muda para 18m (voo 36m), recebe uma ação de movimento extra por turno "
            "(apenas para se deslocar) e permite lançar Sussurros Insanos (–1 PM se já aprender)."
        ),
        "familiar": None,
        "efeito": (
            "Montaria (Grande) especial única de Nimb (desl. 18m, voo 36m, movimento extra e Sussurros Insanos)."
        ),
        "restricoes": "Aceita ser montado apenas por quem ele quiser.",
    },
    {
        "nome": "Lagarto-elétrico",
        "categoria": "Especial / Familiar",
        "tipo": "Especial (destruidor) ou familiar",
        "pagina": 100,
        "fonte": FONTE_BESTIARIO,
        "iniciante": (
            "Uma vez por rodada, você pode gastar 1 PM para causar 2d6 pontos de dano de "
            "eletricidade em uma criatura em alcance curto."
        ),
        "veterano": "Você pode lançar Toque Chocante (se já conhece, seu custo diminui em –1 PM).",
        "mestre": "Você recebe redução de eletricidade 20.",
        "familiar": "Fornece +1 PM para gastar em aprimoramentos ao lançar magias de eletricidade.",
        "efeito": "Parceiro especial (destruidor) elétrico ou familiar.",
        "restricoes": None,
    },
    {
        "nome": "Texugo",
        "categoria": "Especial",
        "tipo": "Especial (combatente)",
        "pagina": 155,
        "fonte": FONTE_BESTIARIO,
        "iniciante": "Uma vez por rodada você recebe +1d4 em um teste de ataque corpo a corpo.",
        "veterano": "Sua margem de ameaça com armas corpo a corpo aumenta em +1.",
        "mestre": (
            "Quando sofre dano, você recebe +2 em testes de ataque e rolagens de dano até o fim "
            "de seu próximo turno."
        ),
        "familiar": None,
        "efeito": "Parceiro especial (combatente) agressivo com bônus de ataque, crítico e retaliação.",
        "restricoes": None,
    },
    {
        "nome": "Urso engenhoca",
        "categoria": "Engenhômato",
        "tipo": "Engenhômato / Montaria (Grande)",
        "pagina": 67,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": None,
        "efeito": (
            "Parceiro engenhômato que conta como uma engenhoca de Salto Dimensional e como uma "
            "montaria (Grande) que muda seu deslocamento para 12m."
        ),
        "restricoes": "Apenas personagens com o poder Autômato podem fabricar e manter engenhômatos.",
    },
    {
        "nome": "Vestígio da encruzilhada",
        "categoria": "Familiar",
        "tipo": "Familiar",
        "pagina": 167,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": (
            "Reduz em –1 PM o custo de habilidades que permitem rolar dois dados ao fazer um teste "
            "e usar o melhor resultado (como a magia Orientação)."
        ),
        "efeito": "Familiar feérico ligado às escolhas e probabilidades.",
        "restricoes": None,
    },
    {
        "nome": "Vestígio da transformação",
        "categoria": "Familiar",
        "tipo": "Familiar",
        "pagina": 167,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": (
            "Reduz em –1 PM o custo de habilidades com efeitos de metamorfose (como Forma Selvagem "
            "ou a magia Metamorfose)."
        ),
        "efeito": "Familiar feérico ligado às metamorfoses.",
        "restricoes": None,
    },
    {
        "nome": "Vestígio do limiar",
        "categoria": "Familiar",
        "tipo": "Familiar",
        "pagina": 167,
        "fonte": FONTE_BESTIARIO,
        "iniciante": None,
        "veterano": None,
        "mestre": None,
        "familiar": (
            "Se uma de suas habilidades causar ao menos dois tipos de dano (como Bola de Fogo com "
            "catalisador líquen lilás), aumenta o dano de dois desses tipos em +2 pontos cada."
        ),
        "efeito": "Familiar feérico ligado a efeitos de dano múltiplo.",
        "restricoes": None,
    },
]
