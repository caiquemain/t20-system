# -*- coding: utf-8 -*-
"""Manual de Criação de Ameaças — Ameaças de Arton (Cap. 2, p. 378–390).

Tabelas oficiais 2-3 A (Solos), 2-3 B (Lacaios) e 2-3 C (Especiais),
além de gerador de ficha balanceada por Papel × ND.
"""
from typing import Any, Dict, List, Optional
from .models import (
    Ameaca,
    AtaqueAmeaca,
    Atributos,
    DefesasEspeciaisAmeaca,
    HabilidadeAmeaca,
    PapelAmeacaEnum,
    TamanhoEnum,
    TipoAcaoEnum,
)

NDS_ORDENADOS: List[str] = [
    "1/4", "1/2",
    "1", "2", "3", "4",
    "5", "6", "7", "8", "9", "10",
    "11", "12", "13", "14", "15", "16",
    "17", "18", "19", "20",
    "S", "S+",
]

TIPOS_AMEACA: List[str] = [
    "Animal",
    "Construto",
    "Espírito",
    "Humanoide",
    "Monstro",
    "Morto-vivo",
]

TAMANHOS_AMEACA: List[str] = [
    "Minúsculo",
    "Pequeno",
    "Médio",
    "Grande",
    "Enorme",
    "Colossal",
]

TESOUROS_AMEACA: List[str] = [
    "Nenhum",
    "Metade",
    "Padrão",
    "Dobro",
]

DESLOCAMENTO_POR_TAMANHO: Dict[str, str] = {
    "Minúsculo": "6m (4q)",
    "Pequeno": "6m (4q)",
    "Médio": "9m (6q)",
    "Grande": "12m (8q)",
    "Enorme": "15m (10q)",
    "Colossal": "18m (12q)",
}


def _row(patamar: str, atq: int, dano: int, defesa: int, rf: int, rm: int, rfr: int, pv: int, cd: int) -> Dict[str, Any]:
    return {
        "patamar": patamar,
        "ataque": atq,
        "dano_medio": dano,
        "defesa": defesa,
        "res_forte": rf,
        "res_media": rm,
        "res_fraca": rfr,
        "pv": pv,
        "cd": cd,
    }


# Tabela 2-3 A: Parâmetros de Criaturas Solos (Ameaças de Arton, p. 383)
TABELA_SOLO: Dict[str, Dict[str, Any]] = {
    "1/4": _row("Iniciante", 6, 8, 11, 3, 0, -2, 7, 12),
    "1/2": _row("Iniciante", 7, 10, 14, 6, 3, -1, 15, 13),
    "1":   _row("Iniciante", 9, 15, 16, 11, 5, 0, 35, 14),
    "2":   _row("Iniciante", 12, 18, 19, 13, 7, 2, 70, 16),
    "3":   _row("Iniciante", 14, 21, 21, 15, 9, 3, 105, 17),
    "4":   _row("Iniciante", 16, 24, 23, 16, 10, 4, 140, 18),
    "5":   _row("Veterano", 17, 40, 24, 17, 11, 5, 200, 20),
    "6":   _row("Veterano", 20, 56, 27, 18, 12, 6, 240, 22),
    "7":   _row("Veterano", 24, 62, 31, 20, 14, 7, 280, 24),
    "8":   _row("Veterano", 26, 68, 33, 21, 15, 8, 320, 26),
    "9":   _row("Veterano", 27, 74, 34, 21, 15, 9, 360, 28),
    "10":  _row("Veterano", 29, 80, 36, 22, 16, 10, 400, 30),
    "11":  _row("Campeão", 34, 130, 41, 24, 18, 11, 550, 31),
    "12":  _row("Campeão", 36, 144, 43, 26, 20, 12, 600, 33),
    "13":  _row("Campeão", 37, 158, 44, 26, 20, 13, 650, 35),
    "14":  _row("Campeão", 39, 172, 46, 28, 22, 14, 700, 38),
    "15":  _row("Campeão", 43, 186, 50, 28, 22, 15, 750, 40),
    "16":  _row("Campeão", 46, 200, 53, 30, 24, 16, 800, 42),
    "17":  _row("Lenda", 47, 270, 54, 30, 24, 17, 1020, 44),
    "18":  _row("Lenda", 49, 288, 56, 32, 26, 18, 1080, 47),
    "19":  _row("Lenda", 52, 306, 59, 32, 26, 19, 1140, 47),
    "20":  _row("Lenda", 54, 324, 61, 34, 28, 20, 1200, 49),
    "S":   _row("L+", 58, 360, 65, 36, 30, 22, 2500, 51),
    "S+":  _row("L+", 65, 500, 70, 38, 33, 25, 4000, 55),
}

# Tabela 2-3 B: Parâmetros de Criaturas Lacaios (Ameaças de Arton, p. 384)
TABELA_LACAIO: Dict[str, Dict[str, Any]] = {
    "1/4": _row("Iniciante", 7, 9, 10, 2, 0, -1, 4, 12),
    "1/2": _row("Iniciante", 9, 11, 13, 5, 3, 0, 6, 13),
    "1":   _row("Iniciante", 11, 17, 15, 10, 5, 1, 9, 14),
    "2":   _row("Iniciante", 14, 21, 18, 12, 7, 3, 14, 16),
    "3":   _row("Iniciante", 16, 24, 20, 14, 9, 4, 21, 17),
    "4":   _row("Iniciante", 17, 32, 22, 15, 10, 5, 28, 18),
    "5":   _row("Veterano", 20, 56, 23, 16, 11, 6, 40, 20),
    "6":   _row("Veterano", 24, 62, 26, 17, 12, 7, 48, 22),
    "7":   _row("Veterano", 26, 68, 30, 19, 14, 8, 56, 24),
    "8":   _row("Veterano", 27, 74, 32, 20, 15, 9, 64, 26),
    "9":   _row("Veterano", 29, 80, 33, 20, 15, 10, 72, 28),
    "10":  _row("Veterano", 34, 105, 35, 21, 16, 11, 80, 30),
    "11":  _row("Campeão", 36, 144, 40, 23, 18, 12, 110, 31),
    "12":  _row("Campeão", 37, 158, 42, 25, 20, 13, 120, 33),
    "13":  _row("Campeão", 39, 172, 43, 25, 20, 14, 130, 35),
    "14":  _row("Campeão", 43, 186, 45, 27, 22, 15, 140, 38),
    "15":  _row("Campeão", 46, 200, 49, 27, 22, 16, 150, 40),
    "16":  _row("Campeão", 47, 235, 52, 29, 24, 17, 160, 42),
    "17":  _row("Lenda", 49, 288, 53, 29, 24, 18, 204, 44),
    "18":  _row("Lenda", 52, 306, 55, 31, 26, 19, 216, 47),
    "19":  _row("Lenda", 54, 324, 58, 31, 26, 20, 228, 47),
    "20":  _row("Lenda", 56, 344, 60, 33, 28, 21, 240, 49),
    "S":   _row("L+", 60, 385, 64, 35, 30, 23, 500, 51),
    "S+":  _row("L+", 67, 540, 69, 37, 33, 26, 800, 55),
}

# Tabela 2-3 C: Parâmetros de Criaturas Especiais (Ameaças de Arton, p. 385)
TABELA_ESPECIAL: Dict[str, Dict[str, Any]] = {
    "1/4": _row("Iniciante", 4, 8, 11, 3, 0, -2, 5, 14),
    "1/2": _row("Iniciante", 5, 10, 12, 6, 3, -1, 11, 15),
    "1":   _row("Iniciante", 7, 15, 14, 11, 5, 0, 25, 16),
    "2":   _row("Iniciante", 10, 18, 17, 13, 7, 2, 49, 18),
    "3":   _row("Iniciante", 12, 21, 19, 15, 9, 3, 74, 19),
    "4":   _row("Iniciante", 14, 24, 21, 16, 10, 4, 98, 20),
    "5":   _row("Veterano", 15, 40, 22, 17, 11, 5, 140, 22),
    "6":   _row("Veterano", 18, 56, 25, 18, 12, 6, 168, 24),
    "7":   _row("Veterano", 22, 62, 29, 20, 14, 7, 196, 26),
    "8":   _row("Veterano", 24, 68, 31, 21, 15, 8, 224, 28),
    "9":   _row("Veterano", 25, 74, 32, 21, 15, 9, 252, 30),
    "10":  _row("Veterano", 27, 80, 34, 22, 16, 10, 280, 32),
    "11":  _row("Campeão", 32, 130, 39, 24, 18, 11, 385, 33),
    "12":  _row("Campeão", 34, 144, 41, 26, 20, 12, 420, 35),
    "13":  _row("Campeão", 35, 158, 42, 26, 20, 13, 455, 37),
    "14":  _row("Campeão", 37, 172, 44, 28, 22, 14, 490, 40),
    "15":  _row("Campeão", 41, 186, 48, 28, 22, 15, 525, 42),
    "16":  _row("Campeão", 44, 200, 51, 30, 24, 16, 560, 44),
    "17":  _row("Lenda", 45, 270, 52, 30, 24, 17, 714, 46),
    "18":  _row("Lenda", 47, 288, 54, 32, 26, 18, 756, 49),
    "19":  _row("Lenda", 50, 306, 57, 32, 26, 19, 798, 49),
    "20":  _row("Lenda", 52, 324, 59, 34, 28, 20, 840, 51),
    "S":   _row("L+", 55, 360, 63, 36, 30, 22, 1750, 55),
    "S+":  _row("L+", 60, 500, 67, 38, 33, 25, 2800, 60),
}

TABELAS_POR_PAPEL: Dict[str, Dict[str, Dict[str, Any]]] = {
    "solo": TABELA_SOLO,
    "lacaio": TABELA_LACAIO,
    "especial": TABELA_ESPECIAL,
}

# =====================================================================
# CHEFES FINAIS — Bestiário de Arton (Cap. Chefes Finais, p. 175–182)
# =====================================================================

DESCRICAO_MAIOR_QUE_A_MORTE = (
    "Enquanto tiver pelo menos metade de seus PV, a criatura é imune a habilidades de "
    "\"morte instantânea\" (efeitos que reduzem seus PV a 0 ou menos instantaneamente, ou "
    "aprisionam/destroem alma ou corpo, como Assassino Fantasmagórico, Roubar a Alma e Buraco Negro)."
)

CD_CHEFE_POR_PATAMAR: Dict[str, int] = {
    "Iniciante": 15,
    "Veterano": 25,
    "Campeão": 30,
    "Lenda": 35,
    "L+": 35,
}

RD_CHEFE_POR_PATAMAR: Dict[str, int] = {
    "Iniciante": 0,
    "Veterano": 5,
    "Campeão": 10,
    "Lenda": 20,
    "L+": 20,
}

MODELOS_CHEFE_FINAL: Dict[str, Dict[str, Any]] = {
    "mestre_da_fonte": {
        "id": "mestre_da_fonte",
        "nome": "Mestre da Fonte",
        "fonte": "Bestiário de Arton (p. 175–178)",
        "resumo": (
            "Chefe conectado a uma Fonte de Poder e a uma Emanação em 3 estágios antes do confronto final. "
            "Dobra PV, +2 PM/ND, Maior que a Morte, RD 5/10/20 (Vet/Cam/Len) e +2 ND (XP/tesouro)."
        ),
        "descricao": (
            "O mestre da fonte domina a origem de um fenômeno sobrenatural que assola toda a região em três estágios "
            "de cena antes do confronto final (personagens começam em alcance médio). Desabilitar a Fonte de Poder "
            "cancela a Emanação e todos os seus benefícios. CD dos testes contra fonte e emanação por patamar: "
            "15 (Iniciante), 25 (Veterano), 30 (Campeão), 35 (Lenda)."
        ),
        "dobra_pv": True,
        "pm_por_nd": 2,
        "bonus_nd_recompensa": 2,
    },
    "vilao_modular": {
        "id": "vilao_modular",
        "nome": "Vilão Modular",
        "fonte": "Bestiário de Arton (p. 179–182)",
        "resumo": (
            "Chefe com 3 a 5 Partes Modulares (cada parte tem 40% dos PV do chefe e gera um turno extra "
            "em iniciativa –5). NÃO dobra PV; imune a efeitos até desabilitarem todas as partes."
        ),
        "descricao": (
            "O vilão modular é protegido por partes adicionais (recomendado 3 a 5). Ao contrário de outros chefes "
            "finais, NÃO dobra o total de PV; em vez disso, os personagens não podem afetar o chefe de nenhuma forma "
            "(nem em área) até desabilitarem todas as suas partes. Cada parte tem 40% dos PV do chefe (dobro para "
            "Blindagem Reforçada), mesmas Defesas/resistências/RD/imunidades e concede um turno extra (iniciativa –5, –10...). "
            "+2 PM/ND, Maior que a Morte, RD 5/10/20 (Vet/Cam/Len) e +2 ND (XP/tesouro, +1 por parte além da 3ª)."
        ),
        "dobra_pv": False,
        "pm_por_nd": 2,
        "bonus_nd_recompensa": 2,
        "partes_recomendadas": [3, 5],
    },
}

FONTES_PODER: Dict[str, Dict[str, Any]] = {
    "engenhoca_alimentadora": {
        "id": "engenhoca_alimentadora",
        "nome": "Engenhoca Alimentadora",
        "pericias": ["Ladinagem", "Ofício (engenhoqueiro)"],
        "resumo": "Aparato mecânico (Defesa e resistências do chefe –10, PV 25/100/250/400, RD 0/5/10/20) sabotável via Ladinagem/Ofício.",
        "descricao": (
            "Um aparato mecânico que não pode ser movido, mas pode ser danificado ou sabotado. A engenhoca é um objeto "
            "com Defesa e valores de resistência iguais aos do chefe –10, 25/100/250/400 PV, RD 0/5/10/20, imunidade a "
            "dano psíquico e veneno, e é desabilitada quando seus PV chegam a 0. É possível gastar uma ação completa "
            "para fazer um teste de Ladinagem ou Ofício (engenhoqueiro) contra a CD da fonte para sabotar a engenhoca; "
            "um sucesso faz com que ela perca PV iguais ao resultado do teste."
        ),
    },
    "fluxo_divino": {
        "id": "fluxo_divino",
        "nome": "Fluxo Divino",
        "pericias": ["Religião", "Vontade"],
        "resumo": "3 sucessos em Religião ou Vontade (ação completa); Canalizar Energia Positiva/Negativa (1/2/4/5 PM) dá 1 sucesso automático (1x/cena).",
        "descricao": (
            "Uma concentração de poder dos deuses. Para desabilitá-la, o grupo deve acumular 3 sucessos em testes de "
            "Religião ou Vontade, cada um feito como uma ação completa. Devotos da divindade em questão recebem +5 ou –5 "
            "se desabilitar o fluxo beneficiar ou contrariar a divindade. Um personagem com Canalizar Energia "
            "Positiva/Negativa pode gastar 1/2/4/5 PM para obter um sucesso automático em um dos testes (1x/cena)."
        ),
    },
    "furia_dos_ermos": {
        "id": "furia_dos_ermos",
        "nome": "Fúria dos Ermos",
        "pericias": ["Adestramento", "Sobrevivência"],
        "resumo": "3 sucessos em Adestramento ou Sobrevivência (ação completa); Empatia Selvagem concede +5 no teste.",
        "descricao": (
            "O poder da manifestação vem de inúmeras criaturas do mundo natural. Para convencê-las a abandonar o chefe e "
            "desabilitar seu poder, o grupo precisa acumular 3 sucessos em testes de Adestramento ou Sobrevivência, cada "
            "um feito como uma ação completa. Personagens com Empatia Selvagem recebem +5 nesse teste."
        ),
    },
    "labirinto_da_mente": {
        "id": "labirinto_da_mente",
        "nome": "Labirinto da Mente",
        "pericias": ["Diplomacia", "Intuição"],
        "resumo": "3 sucessos em Diplomacia ou Intuição (ação completa) ou habilidades que causem condições mentais/medo diferentes.",
        "descricao": (
            "O efeito é de natureza psíquica (na mente de cada criatura ou em ondas mentais). Para desabilitá-lo, o grupo "
            "precisa acumular 3 sucessos em testes de Diplomacia ou Intuição, cada um como ação completa. "
            "Alternativamente, usar uma habilidade que cause condição mental ou de medo obtém falha automática do labirinto "
            "(cada condição diferente causada conta como 1 sucesso)."
        ),
    },
    "ruptura_planar": {
        "id": "ruptura_planar",
        "nome": "Ruptura Planar",
        "pericias": ["Conhecimento", "Misticismo"],
        "resumo": "3 sucessos em Conhecimento ou Misticismo (ação completa); magias planares/dissipação somam seu custo básico em PM como bônus.",
        "descricao": (
            "A fonte está em outro plano e é acessada por uma ruptura na realidade. Para fechá-la, o grupo deve acumular "
            "3 sucessos em testes de Conhecimento ou Misticismo (ação completa cada). Como parte do teste, pode-se lançar "
            "Tranca Arcana, Dissipar Magia, Selo de Mana, Campo Antimagia ou Buraco Negro para receber bônus igual ao "
            "custo básico em PM da magia (sem gerar seus efeitos normais)."
        ),
    },
    "vitimas_inconscientes": {
        "id": "vitimas_inconscientes",
        "nome": "Vítimas Inconscientes",
        "pericias": ["Cura", "Investigação"],
        "resumo": "3 sucessos em Cura ou Investigação (ação completa), curar 10/30/60/100 PV ou causar 5/15/30/50 de dano às vítimas.",
        "descricao": (
            "A manifestação extrai poder de criaturas inconscientes. Para reanimá-las, o grupo deve acumular 3 sucessos "
            "em testes de Cura ou Investigação (ação completa cada). Também é possível obter 1 sucesso com um efeito que "
            "cure 10/30/60/100 PV ou causando 5/15/30/50 pontos de dano (o que mata algumas das vítimas)."
        ),
    },
}

EMANACOES: Dict[str, Dict[str, Any]] = {
    "campo_repulsor": {
        "id": "campo_repulsor",
        "nome": "Campo Repulsor",
        "resumo": "+5 Defesa, Campo de Força grátis 1x/rodada, –5 e metade do dano à distância, movimento reduzido ao avançar.",
        "beneficios": (
            "O chefe recebe +5 na Defesa e, uma vez por rodada, pode lançar Campo de Força sem gastar PM (limite de PM igual "
            "ao seu ND). Ataques à distância contra o chefe sofrem –5 e causam metade do dano, e personagens que tentam "
            "avançar na direção do chefe se deslocam à metade do movimento."
        ),
        "estagios": [
            "Estágio 1: Cada personagem sofre 1d6/2d6/3d6/5d6 de dano e fica lento até o fim da cena ou desabilitar a fonte (Fortitude reduz à metade e evita lento).",
            "Estágio 2: Teste estendido em grupo de Atletismo ou Fortitude (3 sucessos; lento sofre –2). Falha: 1d4/2d4/3d4/5d4 de dano; falha total: –2 em todos os testes. Salto Dimensional ou Teletransporte dá 1 sucesso automático (1x no estágio).",
            "Estágio 3: Cada personagem faz dois testes de perícias diferentes (Acrobacia, Atletismo, Fortitude ou Reflexos). Por falha: sofre 1d6/2d6/3d6/5d6 de dano e perde um item empunhado ou vestido (recuperado ao fim da cena).",
        ],
        "descricao": (
            "Pulsos de energia golpeiam e empurram quem tenta avançar. "
            "Benefícios: +5 Defesa; 1x/rodada lança Campo de Força sem gastar PM (limite = ND); ataques à distância têm –5 "
            "e metade do dano; avançar em direção ao chefe custa metade do deslocamento. "
            "Estágio 1: 1d6/2d6/3d6/5d6 de dano e lento (Fort metade e evita). "
            "Estágio 2: Teste estendido Atletismo/Fortitude (3 sucessos; lento –2; falha 1d4/2d4/3d4/5d4; falha total –2 em "
            "testes; teletransporte = 1 sucesso automático 1x). "
            "Estágio 3: 2 testes diferentes (Acrobacia, Atletismo, Fortitude ou Reflexos); por falha sofre 1d6/2d6/3d6/5d6 "
            "e perde 1 item até o fim da cena."
        ),
    },
    "profanacao_mefitica": {
        "id": "profanacao_mefitica",
        "nome": "Profanação Mefítica",
        "resumo": "Imunidade a trevas e veneno; dano ou falha em resistência contra o chefe impõe –1 cumulativo em todos os testes.",
        "beneficios": (
            "O chefe recebe imunidade a trevas e veneno. Além disso, sempre que uma criatura sofre dano do chefe ou falha "
            "em um teste de resistência dele, sofre uma penalidade cumulativa de –1 em todos os testes."
        ),
        "estagios": [
            "Estágio 1: Cada personagem perde 1d4/2d4/3d4/5d4 PV e fica enjoado (Fortitude reduz a perda à metade e evita enjoado).",
            "Estágio 2: Teste estendido em grupo de Religião ou Vontade (3 sucessos; enjoado sofre –2). Falha: reduz PV máximos em 1/2/5/10; falha total: curas têm metade do efeito. Consagrar e Purificação contam como 1 sucesso cada (1x). Efeito de maldição.",
            "Estágio 3: Cada personagem faz três testes entre Fortitude e Religião. Conforme falhas (1/2/3): fraco / debilitado / debilitado e vulnerável. Efeito de doença.",
        ],
        "descricao": (
            "A área está impregnada de energia profana nociva. "
            "Benefícios: Imunidade a trevas e veneno; sofrer dano do chefe ou falhar em resistência dele impõe –1 "
            "cumulativo em todos os testes. "
            "Estágio 1: Perde 1d4/2d4/3d4/5d4 PV e fica enjoado (Fort metade e evita). "
            "Estágio 2: Teste estendido Religião/Vontade (3 sucessos; enjoado –2; falha –1/2/5/10 PV máx; falha total "
            "metade de cura; Consagrar/Purificação = 1 sucesso cada; maldição). "
            "Estágio 3: 3 testes de Fortitude/Religião; 1/2/3 falhas: fraco / debilitado / debilitado e vulnerável (doença)."
        ),
    },
    "tempestade_energetica": {
        "id": "tempestade_energetica",
        "nome": "Tempestade Energética",
        "resumo": "Inimigos têm –5 Percepção, concentração e ataques à distância; chefe dispara raio livre 3d6/6d6/9d6/12d6 (Ref metade).",
        "beneficios": (
            "Inimigos do chefe na área sofrem –5 em Percepção, concentração para magias e ataques à distância. Além disso, "
            "1x/rodada (ação livre), o chefe dispara um raio de energia em alcance médio causando 3d6/6d6/9d6/12d6 pontos "
            "de dano (Reflexos reduz à metade). Resistência a Energia concede +5 nos testes dos estágios."
        ),
        "estagios": [
            "Estágio 1: Teste de resistência escolhido; falha torna vulnerável ao tipo de dano da tempestade (ou remove imunidade a esse tipo).",
            "Estágio 2: Teste estendido em grupo de Acrobacia, Atletismo ou a resistência do estágio 1 (5 sucessos); falha causa 1d6/2d6/3d6/5d6 de dano.",
            "Estágio 3: Três testes da resistência do estágio 1; se falhar em pelo menos 2, fica enredado e sofre –5 em resistências contra esse tipo de dano.",
        ],
        "descricao": (
            "Manifestações climáticas castigam a região (Resistência a Energia dá +5 nos testes de cada estágio). "
            "Benefícios: Inimigos sofrem –5 em Percepção, concentração e ataques à distância; 1x/rodada (Livre), dispara "
            "raio em alcance médio causando 3d6/6d6/9d6/12d6 (Ref metade). "
            "Estágio 1: Teste de resistência escolhido; falha gera vulnerabilidade (ou remove imunidade) ao elemento. "
            "Estágio 2: Teste estendido (5 sucessos; Acrobacia, Atletismo ou resistência do estágio 1); falha: 1d6/2d6/3d6/5d6. "
            "Estágio 3: 3 testes da resistência; 2+ falhas deixam enredado e –5 contra o elemento."
        ),
    },
    "vortice_de_mana": {
        "id": "vortice_de_mana",
        "nome": "Vórtice de Mana",
        "resumo": "–1 PM no custo das habilidades do chefe; início do turno do chefe drena 1d4/1d4/2d4/2d4 PM de cada inimigo e cura 10 PV por 4.",
        "beneficios": (
            "O custo em PM das habilidades do chefe diminui em –1. Além disso, no início de cada turno do chefe durante o "
            "confronto final, cada personagem perde 1d4/1d4/2d4/2d4 PM; para cada resultado 4 nesses dados, o chefe "
            "recupera 10 PV."
        ),
        "estagios": [
            "Estágio 1: Teste estendido em grupo de Misticismo ou Vontade (3 sucessos); cada falha faz cada personagem perder 1/2/3/5 PM.",
            "Estágio 2: Teste de Misticismo ou Vontade; falha deixa alquebrado.",
            "Estágio 3: Três testes de Misticismo ou Vontade; 2+ falhas emaranham mana e corpo (sempre que gastar ou perder PM, perde a mesma quantidade de PV).",
        ],
        "descricao": (
            "Campo intangível que drena energia mística. "
            "Benefícios: Habilidades do chefe custam –1 PM; no início de cada turno do chefe, cada personagem perde "
            "1d4/1d4/2d4/2d4 PM e o chefe recupera 10 PV para cada resultado 4. "
            "Estágio 1: Teste estendido Misticismo/Vontade (3 sucessos); falha perde 1/2/3/5 PM. "
            "Estágio 2: Teste de Misticismo/Vontade; falha deixa alquebrado. "
            "Estágio 3: 3 testes de Misticismo/Vontade; 2+ falhas fazem todo gasto/perda de PM causar igual perda de PV."
        ),
    },
}

PARTES_VILAO_MODULAR: Dict[str, Dict[str, Any]] = {
    "aparato_sensorial": {
        "id": "aparato_sensorial",
        "nome": "Aparato Sensorial",
        "tipo_acao": "Passiva / Movimento / Padrão",
        "resumo": "+5 Percepção e Percepção às Cegas (médio); Antecipar Ameaça (+5 Def/Res); Travar Mira (vantagem em ataques/desvantagem em resistências).",
        "descricao": (
            "Sentidos Amplificados: +5 em Percepção e Percepção às Cegas (médio). "
            "Antecipar Ameaça (Movimento): escolhe uma criatura em alcance médio; até o próximo turno da parte, recebe +5 "
            "na Defesa e em testes de resistência contra o alvo. "
            "Travar Mira (Padrão): escolhe criatura em alcance médio; até o próximo turno da parte, ataques contra o alvo "
            "rolam 2 dados e usam o melhor, e o alvo rola 2 dados e usa o pior em resistências contra o chefe."
        ),
    },
    "asas": {
        "id": "asas",
        "nome": "Asas",
        "tipo_acao": "Passiva / Movimento / Padrão / Completa",
        "resumo": "Voo (dobro do deslocamento ou 15m); Bater Asas (Sopro das Uivantes grátis); Investida Alada (+1d8/+2d6/+2d8/+2d12).",
        "descricao": (
            "Voo: deslocamento de voo igual ao dobro do normal ou 15m (o que for maior; se já voava, dobra ou 15m). "
            "Bater Asas (Padrão): cone de 9m como Sopro das Uivantes sem gastar PM (limite = ND original), empurra "
            "criaturas menores; Recarga (padrão). "
            "Investida Alada (Completa): investida voando causando +1d8/+2d6/+2d8/+2d12 de dano e continua se movendo. "
            "Movimentar-se (Movimento): percorre distância igual ao deslocamento de voo."
        ),
    },
    "blindagem_reforcada": {
        "id": "blindagem_reforcada",
        "nome": "Blindagem Reforçada",
        "tipo_acao": "Passiva",
        "dobro_pv_parte": True,
        "nao_fornece_turno_extra": True,
        "resumo": "+5 na Defesa, resistências e RD da parte, e o DOBRO dos PV de uma parte normal (80% dos PV do chefe), sem turno extra.",
        "descricao": (
            "Couraça Protetora: esta parte recebe +5 na Defesa, em testes de resistência e na RD e tem o dobro dos pontos "
            "de vida de uma parte normal (80% dos PV do chefe), mas não fornece um turno extra ao chefe."
        ),
    },
    "braco_adicional": {
        "id": "braco_adicional",
        "nome": "Braço Adicional",
        "tipo_acao": "Passiva / Movimento / Padrão",
        "max_escolhas": 2,
        "resumo": "Empunha item de 1 mão adicional (até 2x para 2 mãos); Ataque Extra (Padrão); Manipular Item (Movimento).",
        "descricao": (
            "Pode ser escolhida até duas vezes. "
            "Empunhadura Extra: pode empunhar um item de uma mão adicional (com duas partes manipuladoras, dois itens de "
            "uma mão ou um item de duas mãos; para armas, usa as estatísticas de uma arma da ficha). "
            "Ataque Extra (Padrão): faz um ataque com a arma empunhada com essa parte. "
            "Manipular Item (Movimento): manipula um item manuseável com essa parte."
        ),
    },
    "conjunto_propulsor": {
        "id": "conjunto_propulsor",
        "nome": "Conjunto Propulsor",
        "tipo_acao": "Passiva / Movimento / Completa",
        "resumo": "Ignora terreno difícil e +6m em todos os deslocamentos; Atropelamento (2d6/2d8/3d10/4d12 + caído); Investida Agressiva (+2d8/+2d10/+2d12/+4d12).",
        "descricao": (
            "Movimento Acelerado: ignora terreno difícil e todas as formas de deslocamento aumentam em +6m. "
            "Atropelamento (Completa): percorre até o dobro do deslocamento atravessando inimigos menores (1x cada); "
            "sofre 2d6/2d8/3d10/4d12 de dano e caído (Reflexos metade e evita). "
            "Investida Agressiva (Completa): se acertar a investida, causa +2d8/+2d10/+2d12/+4d12 de dano. "
            "Movimentar-se (Movimento): percorre distância igual ao deslocamento."
        ),
    },
    "disparador_acoplado": {
        "id": "disparador_acoplado",
        "nome": "Disparador Acoplado",
        "tipo_acao": "Passiva / Movimento / Padrão / Completa",
        "resumo": "Vantagem em ataques à distância; Acumular Munição (+2 dados); Disparo Explosivo (6m raio); Disparo Unificado (dano + caído).",
        "descricao": (
            "Mira Aprimorada: ataques à distância rolam dois dados e usam o melhor resultado. "
            "Acumular Munição (Movimento): próximo disparo com esta parte causa +2 dados extras de dano. "
            "Disparo Explosivo (Completa): esfera de 6m de raio em alcance médio causando 2d6/4d6/6d6/10d6 (Ref metade); "
            "Recarga (movimento). "
            "Disparo Unificado (Padrão): ataca criatura em alcance médio causando 2d8/4d8/6d8/10d8 e derruba (Ref metade e evita)."
        ),
    },
    "emaranhado_tentacular": {
        "id": "emaranhado_tentacular",
        "nome": "Emaranhado Tentacular",
        "tipo_acao": "Passiva / Movimento / Padrão",
        "resumo": "9m ao redor é terreno difícil; Agarrar Aprimorado (Movimento, até 1/patamar); Arremesso Tentacular (1d6 × 1,5m + impacto).",
        "descricao": (
            "Tentáculos Disruptivos: área de 9m de raio ao redor do chefe é terreno difícil. "
            "Agarrar Aprimorado (Movimento): manobra agarrar em alcance curto usando ataque CaC (modificado por tamanho); "
            "mantém até 1 criatura por patamar agarrada. "
            "Arremesso Tentacular (Padrão): arremessa criatura menor agarrada a 1d6 × 1,5m (fica caída e sofre 1d6 de "
            "impacto por 1,5m se atingir obstáculo)."
        ),
    },
    "escudo_mental": {
        "id": "escudo_mental",
        "nome": "Escudo Mental",
        "tipo_acao": "Passiva / Reação / Padrão",
        "resumo": "+5 Vontade e imunidade mental/psíquica; Erguer Defesas (vantagem em Von acumula carga); Rajada Mental (Adaga Mental +2d6/carga).",
        "descricao": (
            "Mente Protegida: +5 em Vontade e imunidade a efeitos mentais e dano psíquico. "
            "Erguer Defesas (Reação): 1x/rodada, ao fazer teste de Vontade, rola 2 dados e usa o melhor; se passar, "
            "acumula 1 carga psíquica. "
            "Rajada Mental (Padrão): em alcance médio como Adaga Mental sem gastar PM (limite = ND original), gastando "
            "todas as cargas acumuladas (+2d6 de dano cada); Recarga (movimento)."
        ),
    },
    "gerador_de_aura": {
        "id": "gerador_de_aura",
        "nome": "Gerador de Aura",
        "tipo_acao": "Passiva / Padrão",
        "resumo": "Aura de 9m concede camuflagem leve a todas as criaturas (exceto p/ chefe); Pulso Agressivo causa 2d6/4d6/6d6/10d6 na aura.",
        "descricao": (
            "Aura Obscurecente: emana aura de 9m de raio; todas as criaturas dentro têm camuflagem leve (o chefe percebe "
            "normalmente na aura). "
            "Pulso Agressivo (Padrão): a aura causa 2d6/4d6/6d6/10d6 de dano a todos os inimigos em seu interior "
            "(Fortitude, Reflexos ou Vontade reduz à metade, conforme natureza da aura)."
        ),
    },
    "matriz_regeneradora": {
        "id": "matriz_regeneradora",
        "nome": "Matriz Regeneradora",
        "tipo_acao": "Passiva / Movimento / Padrão",
        "resumo": "Vantagem em Fortitude; Curar-se (10/25/50/100 PV em uma parte); Recuperar-se (Movimento: refaz resistência contra condição).",
        "descricao": (
            "Fortalecimento Corporal: quando faz um teste de Fortitude, rola dois dados e usa o melhor resultado. "
            "Curar-se (Padrão): recupera 10/25/50/100 PV de uma de suas partes não desabilitada. "
            "Recuperar-se (Movimento): refaz um teste de resistência contra uma condição que o esteja afetando."
        ),
    },
    "oubliette_portatil": {
        "id": "oubliette_portatil",
        "nome": "Oubliette Portátil",
        "tipo_acao": "Passiva / Padrão",
        "resumo": "25% de chance de ataques acertarem engolido (ou –5 no ataque); Engolir (2d6/2d8/4d6/4d12 por turno; escapar 10/25/50/75 de dano).",
        "descricao": (
            "Armadilha Cruel: ataques contra o oubliette têm 25% de chance de atingir uma das criaturas engolidas "
            "(atacante pode aceitar –5 no ataque para evitar). "
            "Engolir (Padrão): usa Engolir; no início do turno do oubliette, vítima engolida sofre 2d6/2d8/4d6/4d12 de dano "
            "e escapa causando 10/25/50/75 de dano ao interior (Defesa 10/15/20/25, RD 0). Até 1 engolida por patamar."
        ),
    },
    "projetor_sonoro": {
        "id": "projetor_sonoro",
        "nome": "Projetor Sonoro",
        "tipo_acao": "Passiva / Padrão",
        "resumo": "Aura de 30m deixa inimigos surdos; Pulso Sônico (Despedaçar grátis); Ruptura Sonora (drena 1d4/1d6/2d4/2d6 PM).",
        "descricao": (
            "Zunido Constante: aura de som agudo com 30m de raio; inimigos na área ficam surdos. "
            "Pulso Sônico (Padrão): contra criatura ou objeto em alcance curto como Despedaçar sem gastar PM (limite = ND "
            "original; aprimoramentos como clérigo de seu nível); Recarga (movimento). "
            "Ruptura Sonora (Padrão): disparo contra criatura em alcance curto faz perder 1d4/1d6/2d4/2d6 PM (Vontade metade)."
        ),
    },
    "reflexos_defensivos": {
        "id": "reflexos_defensivos",
        "nome": "Reflexos Defensivos",
        "tipo_acao": "Passiva / Reação / Movimento",
        "resumo": "+5 Defesa da parte; Evasão e imune a flanqueio; Manobra Defensiva (desvantagem em 1 ataque/rodada); Posicionar-se (6m através de inimigos).",
        "descricao": (
            "Blindagem: esta parte tem +5 na Defesa. "
            "Prontidão de Defesa: o chefe recebe Evasão e não pode ser flanqueado. "
            "Manobra Defensiva (Reação): 1x/rodada, quando sofre um ataque, o atacante rola 2 dados e usa o pior resultado. "
            "Posicionar-se (Movimento): percorre até 6m podendo atravessar espaço de inimigos sem testes (como terreno difícil)."
        ),
    },
}


def _resolver_item_catalogo(catalogo: Dict[str, Dict[str, Any]], chave: str) -> Optional[Dict[str, Any]]:
    if not chave:
        return None
    if chave in catalogo:
        return catalogo[chave]
    chave_low = chave.strip().lower()
    for k, v in catalogo.items():
        if k.lower() == chave_low or str(v.get("nome", "")).strip().lower() == chave_low:
            return v
    return None


def nd_para_numero(nd: str) -> int:
    if nd in ("1/4", "1/2"):
        return 0
    if nd == "S":
        return 22
    if nd == "S+":
        return 25
    try:
        return int(nd)
    except ValueError:
        return 1


def sugerir_formula_dano(dano_medio: int) -> str:
    """Converte dano médio da Tabela 2-3 em uma fórmula prática de dados (ex: 2d8+9)."""
    if dano_medio <= 10:
        bonus = max(1, dano_medio - 4)
        return f"1d6+{bonus}"
    if dano_medio <= 25:
        bonus = max(2, dano_medio - 9)
        return f"2d8+{bonus}"
    if dano_medio <= 80:
        dados = max(2, min(8, dano_medio // 10))
        bonus = max(4, round(dano_medio - dados * 5.5))
        return f"{dados}d10+{bonus}"
    dados = max(4, min(12, dano_medio // 25))
    bonus = max(10, round(dano_medio - dados * 6.5))
    return f"{dados}d12+{bonus}"


def obter_tabelas_construtor() -> Dict[str, Any]:
    return {
        "fonte": "Ameaças de Arton (Manual de Criação de Ameaças, p. 378–390) & Bestiário de Arton (Chefes Finais, p. 175–182)",
        "nds": NDS_ORDENADOS,
        "tipos": TIPOS_AMEACA,
        "tamanhos": TAMANHOS_AMEACA,
        "tesouros": TESOUROS_AMEACA,
        "deslocamento_por_tamanho": DESLOCAMENTO_POR_TAMANHO,
        "tabelas": TABELAS_POR_PAPEL,
        "modelos_chefe": MODELOS_CHEFE_FINAL,
        "fontes_poder": FONTES_PODER,
        "emanacoes": EMANACOES,
        "partes_modulares": PARTES_VILAO_MODULAR,
    }


def gerar_ameaca_manual(
    nome: str,
    nd: str = "1",
    papel: str = "solo",
    tipo: str = "Monstro",
    tamanho: str = "Médio",
    res_forte: str = "fortitude",
    res_media: str = "reflexos",
    res_fraca: str = "vontade",
    deslocamento: Optional[str] = None,
    pontos_de_mana: Optional[int] = None,
    sentidos: Optional[List[str]] = None,
    ataques: Optional[List[Dict[str, Any]]] = None,
    habilidades: Optional[List[Dict[str, Any]]] = None,
    atributos: Optional[Dict[str, int]] = None,
    equipamento: Optional[str] = None,
    tesouro: str = "Padrão",
    ajustes: Optional[Dict[str, int]] = None,
    modelo_chefe: Optional[str] = None,
    fonte_poder: Optional[str] = None,
    emanacoes: Optional[List[str]] = None,
    partes_modulares: Optional[List[str]] = None,
) -> Ameaca:
    """Gera uma ficha de Ameaça balanceada seguindo a Tabela 2-3 oficial (e arquétipos de Chefe Final)."""
    papel_norm = papel.lower() if papel.lower() in TABELAS_POR_PAPEL else "solo"
    nd_norm = nd if nd in TABELAS_POR_PAPEL[papel_norm] else "1"
    params = TABELAS_POR_PAPEL[papel_norm][nd_norm]
    aj = ajustes or {}

    defesa = max(10, params["defesa"] + int(aj.get("defesa", 0)))
    pv = max(1, params["pv"] + int(aj.get("pv", 0)))
    ataque_bonus = params["ataque"] + int(aj.get("ataque", 0))
    cd = params["cd"] + int(aj.get("cd", 0))

    res_map = {
        res_forte.lower(): params["res_forte"],
        res_media.lower(): params["res_media"],
        res_fraca.lower(): params["res_fraca"],
    }
    fort = res_map.get("fortitude", params["res_media"])
    refl = res_map.get("reflexos", params["res_media"])
    vont = res_map.get("vontade", params["res_fraca"])

    nd_num = nd_para_numero(nd_norm)
    metade_nd = nd_num // 2
    bonus_treino = 2 if nd_num <= 6 else (4 if nd_num <= 14 else 6)

    atrib_obj = Atributos(**(atributos or {}))
    iniciativa = metade_nd + bonus_treino + atrib_obj.destreza
    percepcao = metade_nd + bonus_treino + atrib_obj.sabedoria

    if ataques:
        ataques_list = []
        for a in ataques:
            mod_raw = a.get("modalidade") or a.get("tipo") or "corpo a corpo"
            mod_norm = "à distância" if "dist" in str(mod_raw).lower() else "corpo a corpo"
            ataques_list.append(
                AtaqueAmeaca(
                    nome=a.get("nome", "Ataque"),
                    modalidade=mod_norm,
                    bonus_ataque=int(a.get("bonus_ataque", a.get("bonus", ataque_bonus))),
                    dano=str(a.get("dano", sugerir_formula_dano(params["dano_medio"]))),
                )
            )
    else:
        ataques_list = [
            AtaqueAmeaca(
                nome="Ataque Principal",
                modalidade="corpo a corpo",
                bonus_ataque=ataque_bonus,
                dano=sugerir_formula_dano(params["dano_medio"]),
            )
        ]

    habs_list = [HabilidadeAmeaca(**h) for h in (habilidades or [])]

    pm_final = pontos_de_mana
    if pm_final is None and papel_norm == "especial":
        pm_final = max(6, nd_num * 3)

    patamar = params["patamar"]
    tags = ["Custom", f"Patamar: {patamar}"]
    defesas_especiais = DefesasEspeciaisAmeaca()
    fonte_info: Dict[str, Any] = {
        "livro": "Manual de Criação de Ameaças (Ameaças de Arton)",
        "custom": True,
    }

    modelo_norm = (modelo_chefe or "").strip().lower()
    if modelo_norm in ("mestre_da_fonte", "vilao_modular"):
        cd_chefe = CD_CHEFE_POR_PATAMAR.get(patamar, 15)
        rd_chefe = RD_CHEFE_POR_PATAMAR.get(patamar, 0)
        if rd_chefe > 0:
            defesas_especiais.reducao_dano.append(str(rd_chefe))
        if pm_final is not None and pm_final > 0:
            pm_final += 2 * max(1, nd_num)

        if not any(h.nome.strip().lower() == "maior que a morte" for h in habs_list):
            habs_list.append(
                HabilidadeAmeaca(
                    nome="Maior que a Morte",
                    tipo_acao=TipoAcaoEnum.PASSIVA,
                    descricao=DESCRICAO_MAIOR_QUE_A_MORTE,
                )
            )

        tags.append("Chefe Final")
        tags.append("Bestiário de Arton")
        fonte_info["livro"] = "Manual de Criação de Ameaças (Ameaças de Arton) + Chefes Finais (Bestiário de Arton)"

        if modelo_norm == "mestre_da_fonte":
            pv = pv * 2
            tags.append("Mestre da Fonte")
            tags.append("ND Recompensa: +2")

            if fonte_poder:
                fp = _resolver_item_catalogo(FONTES_PODER, fonte_poder)
                if fp:
                    habs_list.append(
                        HabilidadeAmeaca(
                            nome=f"Fonte de Poder: {fp['nome']}",
                            tipo_acao=TipoAcaoEnum.PASSIVA,
                            descricao=f"[Chefe Final • CD {cd_chefe}] {fp['descricao']}",
                        )
                    )
                    tags.append(f"Fonte: {fp['nome']}")

            vistos_em: set = set()
            for em_chave in (emanacoes or []):
                em = _resolver_item_catalogo(EMANACOES, em_chave)
                if not em or em["id"] in vistos_em:
                    continue
                vistos_em.add(em["id"])
                habs_list.append(
                    HabilidadeAmeaca(
                        nome=f"Emanação: {em['nome']}",
                        tipo_acao=TipoAcaoEnum.PASSIVA,
                        descricao=f"[Chefe Final • CD {cd_chefe}] {em['descricao']}",
                    )
                )
                tags.append(f"Emanação: {em['nome']}")

        elif modelo_norm == "vilao_modular":
            tags.append("Vilão Modular")
            pv_parte_base = max(1, round(pv * 0.4))
            contagem_partes: Dict[str, int] = {}
            partes_resolvidas: List[Dict[str, Any]] = []
            for p_chave in (partes_modulares or []):
                parte = _resolver_item_catalogo(PARTES_VILAO_MODULAR, p_chave)
                if not parte:
                    continue
                pid = parte["id"]
                max_rep = int(parte.get("max_escolhas", 1))
                atual_rep = contagem_partes.get(pid, 0)
                if atual_rep >= max_rep:
                    continue
                contagem_partes[pid] = atual_rep + 1
                partes_resolvidas.append(parte)

            bonus_nd_modular = 2 + max(0, len(partes_resolvidas) - 3)
            tags.append(f"ND Recompensa: +{bonus_nd_modular}")

            habs_list.append(
                HabilidadeAmeaca(
                    nome="Arquétipo: Vilão Modular",
                    tipo_acao=TipoAcaoEnum.PASSIVA,
                    descricao=(
                        f"[Chefe Final • CD {cd_chefe}] O chefe possui {len(partes_resolvidas)} parte(s) modular(es) "
                        f"e NÃO pode ser afetado (nem em área) até que todas sejam reduzidas a 0 PV. Cada parte normal "
                        f"tem {pv_parte_base} PV (40% dos PV do chefe), mesmas Defesas/resistências/RD e concede um turno "
                        f"adicional (iniciativa –5, –10, ...)."
                    ),
                )
            )

            ocorrencias_emitidas: Dict[str, int] = {}
            for parte in partes_resolvidas:
                pid = parte["id"]
                ocorrencias_emitidas[pid] = ocorrencias_emitidas.get(pid, 0) + 1
                sufixo = f" #{ocorrencias_emitidas[pid]}" if ocorrencias_emitidas[pid] > 1 else ""
                pv_esta_parte = pv_parte_base * 2 if parte.get("dobro_pv_parte") else pv_parte_base
                turno_nota = "Sem turno extra." if parte.get("nao_fornece_turno_extra") else "Concede +1 turno na rodada."
                habs_list.append(
                    HabilidadeAmeaca(
                        nome=f"Parte Modular: {parte['nome']}{sufixo}",
                        tipo_acao=TipoAcaoEnum.PASSIVA,
                        descricao=f"[{pv_esta_parte} PV • CD {cd_chefe} • {turno_nota}] {parte['descricao']}",
                    )
                )
                tags.append(f"Parte: {parte['nome']}{sufixo}")

    return Ameaca(
        nome=nome.strip() or "Nova Ameaça",
        nd=nd_norm,
        tipo=tipo,
        tamanho=TamanhoEnum(tamanho) if tamanho in TAMANHOS_AMEACA else TamanhoEnum.MEDIO,
        papel=PapelAmeacaEnum(papel_norm),
        iniciativa=iniciativa,
        percepcao=percepcao,
        sentidos=sentidos or [],
        defesa=defesa,
        fortitude=fort,
        reflexos=refl,
        vontade=vont,
        defesas_especiais=defesas_especiais,
        pontos_de_vida=pv,
        pontos_de_mana=pm_final,
        deslocamento=deslocamento or DESLOCAMENTO_POR_TAMANHO.get(tamanho, "9m (6q)"),
        ataques=ataques_list,
        habilidades=habs_list,
        cd_magias=cd,
        atributos=atrib_obj,
        equipamento=equipamento,
        tesouro=tesouro,
        tags=tags,
        fonte=fonte_info,
    )
