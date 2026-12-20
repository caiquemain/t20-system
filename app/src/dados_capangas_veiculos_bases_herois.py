# -*- coding: utf-8 -*-
"""Catálogo oficial de Capangas, Veículos e Bases — Heróis de Arton v1.1 (Capítulo 3, pp. 240–244).

Módulo de consulta e referência estruturada (sem alterar fichas de personagem comuns).
"""
from typing import Any, Dict, List

from .dados_suplementos import FONTE_HEROIS

# =====================================================================
# 1. CAPANGAS (pp. 240–241)
# =====================================================================

REGRAS_CAPANGAS: Dict[str, Any] = {
    "titulo": "Capangas",
    "fonte": FONTE_HEROIS,
    "regras": [
        "Posicionar um grupo de capangas exige uma ação completa (cada capanga surge em um espaço desocupado em alcance curto).",
        "Ação de movimento faz quaisquer capangas posicionados andarem até seu deslocamento; ação padrão faz causarem dano automático a criaturas adjacentes (1x/rodada).",
        "Capangas têm 1 PV (salvo indicação contrária), falham automaticamente em testes opostos e não agem sem receber ordens.",
        "Um capanga reduzido a 0 PV não pode ser usado pelo restante da cena. Tamanho padrão: Médio.",
        "Cada grupo de capangas conta como um parceiro no limite de parceiros do personagem e não se beneficia de bônus em testes de ataque (pois causam dano automático).",
    ],
    "convocados": (
        "Criaturas convocadas por Conjurar Mortos-Vivos, Servos do Dragão, Tropas Duyshidakk, "
        "o aprimoramento de kobolds de Conjurar Monstro e Legião Tapistana são capangas. "
        "Capangas convocados não contam no limite de parceiros."
    ),
}

DADOS_CAPANGAS: List[Dict[str, Any]] = [
    {
        "nome": "Bando Duyshidakk",
        "fonte": FONTE_HEROIS,
        "descricao": "Um grupo de combatentes duyshidakk.",
        "iniciante": "5 duyshidakk (deslocamento 9m, Defesa 15, dano 1d6+1 de corte cada).",
        "veterano": "O grupo aumenta para 6 duyshidakk infantes.",
        "mestre": "O grupo aumenta para 7 duyshidakk e o dano se torna 2d4+2 de corte cada.",
    },
    {
        "nome": "Esqueletos Animados",
        "fonte": FONTE_HEROIS,
        "descricao": "Um punhado de esqueletos de várias criaturas, reanimados como mortos-vivos sem mente.",
        "iniciante": "4 esqueletos (deslocamento 9m, Defesa 18, dano 1d6+1 de corte cada).",
        "veterano": "O grupo aumenta para 5 esqueletos e recebem RD 5 contra corte, frio e perfuração.",
        "mestre": "O grupo aumenta para 6 esqueletos e o dano se torna 1d8+2 de corte cada.",
    },
    {
        "nome": "Pelotão de Infantaria",
        "fonte": FONTE_HEROIS,
        "descricao": "Um grupo de soldados com treinamento e equipamento básicos.",
        "iniciante": "4 infantes (deslocamento 9m, Defesa 16, dano 2d4+1 de corte cada).",
        "veterano": "O grupo aumenta para 5 infantes.",
        "mestre": "O grupo aumenta para 6 infantes e a Defesa aumenta para 18.",
    },
    {
        "nome": "Tripulação",
        "fonte": FONTE_HEROIS,
        "descricao": "Uma equipe acostumada a operar embarcações e lutar em sua defesa.",
        "iniciante": "4 tripulantes (deslocamento 9m, Defesa 14, dano 1d6 de corte cada; +1 em Pilotagem).",
        "veterano": "A equipe aumenta para 5 tripulantes e o bônus em Pilotagem aumenta para +2.",
        "mestre": "A equipe aumenta para 6 tripulantes, o dano se torna 1d8 e o bônus em Pilotagem aumenta para +5.",
    },
    {
        "nome": "Turba de Camponeses",
        "fonte": FONTE_HEROIS,
        "descricao": "Um grupo de camponeses numeroso, porém sem treinamento ou equipamento.",
        "iniciante": "6 camponeses (deslocamento 9m, Defesa 10, dano 1d6 de perfuração cada).",
        "veterano": "O grupo aumenta para 8 camponeses.",
        "mestre": "O grupo aumenta para 10 camponeses e o dano se torna 1d6+1 de perfuração cada.",
    },
    {
        "nome": "Unidade de Arqueiros",
        "fonte": FONTE_HEROIS,
        "descricao": "Grupamento de arqueiros que pode causar dano a inimigos em alcance curto sem cobertura.",
        "iniciante": "4 arqueiros (deslocamento 9m, Defesa 14, dano 1d6 de perfuração cada).",
        "veterano": "O grupo aumenta para 5 arqueiros.",
        "mestre": "O grupo aumenta para 6 arqueiros e o dano se torna 1d8 de perfuração cada.",
    },
]

# =====================================================================
# 2. VEÍCULOS (pp. 241–242)
# =====================================================================

REGRAS_VEICULOS: Dict[str, Any] = {
    "titulo": "Jogando com Veículos",
    "fonte": FONTE_HEROIS,
    "regras": [
        "Embarcar geralmente exige uma ação de movimento. Um passageiro Pequeno ou Médio não sobrecarregado equivale a 20 espaços de carga.",
        "Conduzir em situações ruins exige ação de movimento e Pilotagem CD 15 (situações muito ruins: CD 25). Falha avança metade do deslocamento; falha por 5+ gera contratempo (2d6 dano para Médios ou menores, +2d6 por categoria acima).",
        "Pilotagem Cuidadosa: no início da rodada, reduz o deslocamento à metade em troca de +2 em Pilotagem.",
        "Colisões causam 1d6 de dano de impacto para cada 3m de deslocamento (mínimo 1d6); ocupantes fazem Reflexos (CD 20 + dados de dano) para reduzir à metade.",
        "Atacar à distância de um veículo em movimento sofre –2 em ataques e conta como condição ruim para lançar magias.",
        "Atropelamento (ação completa + teste de Pilotagem): percorre até o dobro do deslocamento em linha reta e causa 1d6 (d8 Enorme, d12 Colossal) por 1,5m de deslocamento e deixa caído (Ref CD = teste de Pilotagem reduz à metade e evita queda).",
        "Rodas/partes desabilitadas ou falta de animais de tração impõem –2 em Pilotagem (ou –5 e metade do deslocamento se menos da metade restar).",
    ],
}

DADOS_VEICULOS: List[Dict[str, Any]] = [
    {
        "nome": "Barcaça",
        "fonte": FONTE_HEROIS,
        "tamanho": "Enorme",
        "deslocamento": "Natação 6m",
        "defesa": "10 (+ Des do piloto)",
        "pv": 120,
        "rd": 5,
        "carga": "15 criaturas Médias ou 300 espaços",
        "tripulacao": "Piloto + 10 tripulantes",
        "cobertura": "Nenhuma especificada",
        "descricao": "Pequeno navio de único mastro com vela quadrangular e remos, apto para rios e mar aberto.",
    },
    {
        "nome": "Biga de Guerra",
        "fonte": FONTE_HEROIS,
        "tamanho": "Grande",
        "deslocamento": "12m",
        "defesa": "12 (+ Des do piloto)",
        "pv": 75,
        "rd": 5,
        "carga": "2 criaturas Médias ou 40 espaços",
        "tripulacao": "Piloto (2 cavalos de tração)",
        "cobertura": "Cobertura leve",
        "descricao": "Pequena carroça de duas rodas blindada e ágil. Permite investidas como se estivesse montado e tripulantes não sofrem penalidade com armas de arremesso em movimento.",
    },
    {
        "nome": "Dirigível Goblin",
        "fonte": FONTE_HEROIS,
        "tamanho": "Enorme",
        "deslocamento": "Voo 12m",
        "defesa": "5 (+ Des do piloto)",
        "pv": 180,
        "rd": 0,
        "carga": "16 criaturas Médias ou 320 espaços",
        "tripulacao": "Piloto (tripulação opcional para armas)",
        "cobertura": "Nenhuma especificada",
        "descricao": "Versão maior do balão goblin, com bolsas de ar quente amarradas a uma gôndola alongada capaz de receber balestras ou canhão. Segue as regras de queda e reparos do balão goblin.",
    },
    {
        "nome": "Jangada",
        "fonte": FONTE_HEROIS,
        "tamanho": "Grande",
        "deslocamento": "Natação 9m",
        "defesa": "6 (+ Des do piloto)",
        "pv": 50,
        "rd": 5,
        "carga": "4 criaturas Médias ou 80 espaços",
        "tripulacao": "Piloto + 1 tripulante",
        "cobertura": "Nenhuma especificada",
        "descricao": "Barco típico de pescadores: plataforma flutuante com mastro simples e leme.",
    },
    {
        "nome": "Veleiro",
        "fonte": FONTE_HEROIS,
        "tamanho": "Colossal",
        "deslocamento": "Natação 12m",
        "defesa": "Variável (sem bônus fixo listado)",
        "pv": 220,
        "rd": 5,
        "carga": "60 criaturas Médias ou 1.200 espaços",
        "tripulacao": "Piloto, navegador, capitão + 30 tripulantes",
        "cobertura": "Nenhuma especificada",
        "descricao": "Típico navio de viagem de três mastros, popular entre mercadores e exploradores.",
    },
]

# =====================================================================
# 3. BASES (pp. 242–244 — Tabelas 3-6, 3-7 e 3-8)
# =====================================================================

DADOS_BASES: Dict[str, Any] = {
    "fonte": FONTE_HEROIS,
    "regras": {
        "aquisicao": (
            "Construir uma base exige uma ação entre aventuras, T$ 1.000 e teste de Nobreza "
            "(ou perícia aprovada pelo mestre) CD 20. Comprar uma base pronta custa 3x o valor da tabela."
        ),
        "porte": (
            "Aumentar o porte exige uma ação entre aventuras, pagar a diferença de custo para o "
            "próximo porte e passar em teste com CD 20 + número de cômodos do novo porte."
        ),
        "comodos": (
            "Construir um cômodo exige uma ação entre aventuras, T$ 1.000 e teste com "
            "CD 20 + número máximo de cômodos que a base pode ter."
        ),
        "seguranca": (
            "Valor de 0 a 20 (inicial 0). Invasores com ND menor sofrem penalidade igual à diferença "
            "em perícias e dano; criaturas com ND 5+ abaixo não conseguem invadir."
        ),
        "manutencao": (
            "Paga no início de cada aventura; sem pagamento, um cômodo fica danificado até ser "
            "reparado (ação entre aventuras e metade do custo do cômodo)."
        ),
        "reforma": (
            "Permite alterar o tipo da base gastando metade do custo de construção e passando em "
            "teste com CD 20 + número de cômodos (cômodos com o tipo anterior como pré-requisito são destruídos)."
        ),
        "mobilias": (
            "Cada cômodo comporta 1 mobília (Sala de Estar comporta até 3). Seus efeitos se acumulam "
            "com os do cômodo e podem ser movidas entre aventuras."
        ),
    },
    "portes": [
        {"nome": "Mínima", "custo": 1000, "manutencao": 100, "comodos": 0, "exemplos": "Quarto em estalagem, tenda reforçada, carroça coberta"},
        {"nome": "Modesta", "custo": 3000, "manutencao": 300, "comodos": 3, "exemplos": "Casebre, gruta, barcaça"},
        {"nome": "Básica", "custo": 6000, "manutencao": 600, "comodos": 6, "exemplos": "Casa, torre pequena, caverna, veleiro"},
        {"nome": "Formidável", "custo": 10000, "manutencao": 1000, "comodos": 9, "exemplos": "Casarão, torre média, complexo de cavernas, nau"},
        {"nome": "Grandiosa", "custo": 15000, "manutencao": 1500, "comodos": 12, "exemplos": "Forte, torre grande, galeão"},
        {"nome": "Suprema", "custo": 21000, "manutencao": 2100, "comodos": 15, "exemplos": "Castelo, cidadela"},
    ],
    "tipos": [
        {
            "nome": "Centro de Poder",
            "beneficio": "+1 PM para os residentes.",
            "descricao": "Construída sobre um ponto de energias mágicas (bosque feérico, solo sagrado, linhas arcanas).",
        },
        {
            "nome": "Empreendimento",
            "beneficio": "Rende T$ em ouro igual a 1 teste de Inteligência (+nº de cômodos) entre aventuras (dobrado se administrar).",
            "descricao": "A base faz parte de um negócio ativo.",
        },
        {
            "nome": "Esconderijo",
            "beneficio": "+1 em testes de resistência para os residentes.",
            "descricao": "Local oculto ou disfarçado, longe de olhos indiscretos.",
        },
        {
            "nome": "Fortificação",
            "beneficio": "+5 em segurança e +1 na Defesa dos residentes.",
            "descricao": "Estrutura fortificada (torre, forte) ou em ponto de difícil acesso.",
        },
        {
            "nome": "Móvel",
            "beneficio": "Deslocamento 12m (terrestre ou natação) e +1,5m de deslocamento para os residentes.",
            "descricao": "Carroça reforçada, navio ou estrutura itinerante (submersível apenas com Domo Protetor).",
        },
        {
            "nome": "Residência",
            "beneficio": "+3 PV para cada residente e 1 prato especial gratuito por aventura (T20, p. 162).",
            "descricao": "Local confortável e aconchegante para descanso e recuperação.",
        },
    ],
    "comodos": [
        {"nome": "Adega", "beneficio": "Preparados e poções ingeridos pelos residentes aumentam efeito em +1 por dado.", "prerequisito": None},
        {"nome": "Ala dos Criados", "beneficio": "Cada residente recebe 1d4 PM temporários por patamar no início de cada aventura.", "prerequisito": "Base formidável ou melhor"},
        {"nome": "Armorial", "beneficio": "Proficiência com um item à escolha (trocável no início de cada aventura).", "prerequisito": None},
        {"nome": "Biblioteca", "beneficio": "+1 em Conhecimento.", "prerequisito": None},
        {"nome": "Calabouço", "beneficio": "+1 em Intimidação e na CD de efeitos de medo.", "prerequisito": None},
        {"nome": "Câmara de Meditação", "beneficio": "+1 em Vontade.", "prerequisito": None},
        {"nome": "Casa da Guarda", "beneficio": "Aumenta o bônus de segurança da guarita em +4; guardas atuam como pelotão de infantaria veterano (capanga).", "prerequisito": "Base formidável, guarita"},
        {"nome": "Chapelaria", "beneficio": "Permite se beneficiar de 1 item vestido adicional.", "prerequisito": "Base formidável ou melhor"},
        {"nome": "Cozinha", "beneficio": "Fornece 2 pratos especiais embalados para viagem (0,5 espaço cada) por aventura.", "prerequisito": None},
        {"nome": "Despensa", "beneficio": "Aumenta a capacidade de carga dos residentes em +2 espaços.", "prerequisito": None},
        {"nome": "Domo Protetor", "beneficio": "+2 em segurança; se móvel, permite entrar em ambientes inóspitos (ex.: debaixo d'água).", "prerequisito": "Gabinete místico"},
        {"nome": "Enfermaria", "beneficio": "+1 em Cura e em testes para estancar sangramentos ou testes de morte.", "prerequisito": None},
        {"nome": "Estábulo", "beneficio": "Cada parceiro animal/monstro aumenta um bônus em +1 (ou montaria fornece +3m deslocamento).", "prerequisito": None},
        {"nome": "Estufa", "beneficio": "+1 na CD de preparados e poções.", "prerequisito": None},
        {"nome": "Forjaria", "beneficio": "+1 nas rolagens de dano com uma arma escolhida (trocável no início de cada aventura).", "prerequisito": "Oficina de trabalho"},
        {"nome": "Gabinete Místico", "beneficio": "+1 em Misticismo.", "prerequisito": None},
        {"nome": "Ginásio", "beneficio": "+1 em Atletismo e no dano com ataques desarmados e armas naturais.", "prerequisito": None},
        {"nome": "Guarita", "beneficio": "+4 em segurança.", "prerequisito": None},
        {"nome": "Jardim Ornamental", "beneficio": "+1 em Enganação.", "prerequisito": None},
        {"nome": "Laboratório Arcano", "beneficio": "Reduz em –1 PM o custo de uma magia arcana escolhida por aventura.", "prerequisito": "Gabinete místico"},
        {"nome": "Lavanderia", "beneficio": "Aumenta em +1 o bônus de perícia de um item de vestuário escolhido (cumulativo com melhorias).", "prerequisito": None},
        {"nome": "Memorial", "beneficio": "Se um residente morrer, o próximo personagem do mesmo jogador recebe +1 em um atributo.", "prerequisito": None},
        {"nome": "Observatório", "beneficio": "Se treinado em Misticismo, rola 2 dados e usa o melhor em 1 teste de perícia por aventura.", "prerequisito": None},
        {"nome": "Oficina de Trabalho", "beneficio": "+1 em um Ofício à escolha (trocável no início de cada aventura).", "prerequisito": None},
        {"nome": "Oratório", "beneficio": "+1 em Religião.", "prerequisito": None},
        {"nome": "Pátio de Treinamento", "beneficio": "+1 em testes de ataque com uma arma escolhida (trocável no início de cada aventura).", "prerequisito": None},
        {"nome": "Quarto do Capitão", "beneficio": "+2 na segurança da guarita (total +10); capitão atua como parceiro veterano (atirador, combatente, fortão ou guardião).", "prerequisito": "Casa da guarda"},
        {"nome": "Sacada", "beneficio": "+1 em Diplomacia.", "prerequisito": None},
        {"nome": "Sala de Estar", "beneficio": "Pode abrigar e receber benefícios de até 3 mobílias diferentes.", "prerequisito": None},
        {"nome": "Sala de Guerra", "beneficio": "+1 em Guerra e Iniciativa.", "prerequisito": None},
        {"nome": "Sala de Jogos", "beneficio": "+1 em Jogatina; recupera 1 PM ao rolar 1 natural em teste relevante.", "prerequisito": None},
        {"nome": "Sala de Mapas", "beneficio": "+2 em buscas e em perigos complexos de viagem (ex.: Jornada pelos Ermos).", "prerequisito": None},
        {"nome": "Sala de Perigo", "beneficio": "+2 em testes da ação treinamento.", "prerequisito": "Sistema de segurança"},
        {"nome": "Sala do Tesouro", "beneficio": "+5% em rolagens de d% para tesouros aleatórios.", "prerequisito": None},
        {"nome": "Salão de Baile", "beneficio": "+1 em Nobreza.", "prerequisito": None},
        {"nome": "Sauna", "beneficio": "1x/aventura, cada residente rola 2 dados e usa o melhor em um teste de resistência.", "prerequisito": "Base formidável ou melhor"},
        {"nome": "Sistema de Segurança", "beneficio": "+4 em segurança e +2 em testes de resistência contra armadilhas.", "prerequisito": None},
        {"nome": "Suíte", "beneficio": "Até 2 residentes recebem +3 PV e descanso confortável (pode ser construída várias vezes).", "prerequisito": "Base básica ou melhor"},
        {"nome": "Tabernáculo", "beneficio": "Reduz em –1 PM o custo de uma magia divina escolhida por aventura.", "prerequisito": "Oratório"},
        {"nome": "Tablado", "beneficio": "+1 em Atuação.", "prerequisito": None},
        {"nome": "Vergel", "beneficio": "+1 em Sobrevivência.", "prerequisito": None},
    ],
    "mobilias": [
        {"nome": "Armadura Decorativa", "preco": 2000, "beneficio": "+1 na Defesa dos residentes."},
        {"nome": "Armário de Remédios", "preco": 2000, "beneficio": "Enfermaria/estufa: preparados e poções de cura recuperam +1 PV por dado."},
        {"nome": "Banheira", "preco": 300, "beneficio": "Suíte: 1x/aventura rola 2 dados e usa o melhor em Fortitude."},
        {"nome": "Bar", "preco": 1000, "beneficio": "Sala de estar/salão de baile/sala de jogos: +1 PM para os residentes."},
        {"nome": "Baú Reforçado", "preco": 300, "beneficio": "Despensa: aumenta o bônus no limite de carga para 3 espaços."},
        {"nome": "Bigorna", "preco": 500, "beneficio": "Oficina de trabalho (+3 em Ofício) ou forjaria (+2 no dano)."},
        {"nome": "Colchão de Penas Exóticas", "preco": 500, "beneficio": "Suíte: aumenta os PV extras em +3."},
        {"nome": "Colmeia de Pergaminhos", "preco": 2500, "beneficio": "Biblioteca/gabinete místico: conjuradores arcanos aprendem 1 magia de qualquer círculo que possam lançar."},
        {"nome": "Criatura Empalhada", "preco": 1000, "beneficio": "Bônus em dano contra criaturas do mesmo tipo igual ao patamar da criatura empalhada (exige carcaça)."},
        {"nome": "Engenho Automatizado", "preco": 3000, "beneficio": "Oficina de trabalho: reduz à metade o tempo de fabricação de itens não consumíveis não mágicos."},
        {"nome": "Espelho de Corpo", "preco": 2000, "beneficio": "Chapelaria (+1 item vestido adicional) ou suíte (+1 em perícias de Carisma)."},
        {"nome": "Gárgula Animada", "preco": 10000, "beneficio": "Exterior (1/porte acima de básico): +2 segurança cumulativo e atua como parceiro fortão e guardião veterano."},
        {"nome": "Ídolo Dourado", "preco": 1200, "beneficio": "Aumenta em +1 um bônus de perícia fornecido pelo cômodo."},
        {"nome": "Lareira", "preco": 2500, "beneficio": "Sala de estar/cozinha/suíte: +1 na CD de efeitos de fogo e redução de fogo 2."},
        {"nome": "Lustre de Cristal", "preco": 2500, "beneficio": "Sala de estar/salão de baile: 1x/aventura aumenta um efeito de luz em +1 por dado."},
        {"nome": "Mapa-Múndi", "preco": 1500, "beneficio": "Sala de guerra/sala de mapas: aumenta os bônus do cômodo em +1."},
        {"nome": "Mesa de Reuniões", "preco": 2000, "beneficio": "Sala de guerra/sala de estar: no início do combate, aliados podem trocar valores de iniciativa rolados."},
        {"nome": "Obra de Arte", "preco": 2000, "beneficio": "1x/aventura, cada residente cura PM igual a seu patamar × quantidade de obras de arte na base."},
        {"nome": "Planetário", "preco": 1500, "beneficio": "Observatório: permite usar o bônus do cômodo uma vez adicional por aventura."},
        {"nome": "Prataria", "preco": 2000, "beneficio": "Cozinha: permite preparar uma refeição para viagem adicional."},
        {"nome": "Prateleiras Reforçadas", "preco": 2000, "beneficio": "Biblioteca: fornece uma perícia treinada."},
        {"nome": "Quadro de Diagramas", "preco": 3000, "beneficio": "Oficina de trabalho: reduz custo de fabricação mundana para 1/4 e conserto para 1/8 do preço."},
        {"nome": "Relíquia Abençoada", "preco": 2500, "beneficio": "Oratório (aprende 1 magia divina) ou sala de estar (+1 em testes de resistência)."},
        {"nome": "Retratos", "preco": 1750, "beneficio": "Cômodo comum: +5 em testes de perícia para ajudar outros residentes."},
        {"nome": "Roleta Ahleniense", "preco": 2000, "beneficio": "Sala de jogos: permite rolar novamente um teste de perícia por aventura."},
    ],
}


def obter_catalogo_capangas_veiculos_bases() -> Dict[str, Any]:
    """Retorna o catálogo estruturado completo de Capangas, Veículos e Bases (Heróis de Arton v1.1, pp. 240–244)."""
    return {
        "fonte": FONTE_HEROIS,
        "capangas": {
            "regras": REGRAS_CAPANGAS,
            "grupos": DADOS_CAPANGAS,
        },
        "veiculos": {
            "regras": REGRAS_VEICULOS,
            "itens": DADOS_VEICULOS,
        },
        "bases": DADOS_BASES,
    }
