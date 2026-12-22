# -*- coding: utf-8 -*-
"""Modificadores Situacionais e Narrativos — Fase 4: Heróis de Arton.

Separado em módulo próprio para manter ``dados_situacionais.py`` legível.
Todas as entradas aplicáveis à ficha usam alvos mecânicos reais (defesa,
ataque, dano, dano_dados, passo_dano, margem_ameaca, multiplicador_critico,
pericias, pericias_todas, resistencias, rd, cd_magias, custo_pm_magias,
pm_por_patamar, pm_temp, pv_temp).
"""
from __future__ import annotations

from typing import Any, Dict, List

SITUACIONAIS_HEROIS: Dict[str, List[Dict[str, Any]]] = {
    # ─── Origens Especiais de Heróis de Arton ─────────────────────────────────
    "Origem Especial: Caçador de Ratos": [{
        "id": "vs_menores", "rotulo": "Contra criaturas menores (+2 ataques e perícias)",
        "mods": {"ataque": 2, "pericias_todas": 2},
    }],
    "Origem Especial: Carcereiro": [{
        "id": "vs_mental", "rotulo": "Contra efeitos mentais (+2 Vontade)",
        "mods": {"pericias": {"Vontade": 2}},
    }],
    "Origem Especial: Catador da Catástrofe": [{
        "id": "tesouro", "rotulo": "Início de aventura: Percepção para achar item",
        "mods": {"texto": "Teste de Percepção no início da aventura para achar item"}, "apenas_lembrete": True,
    }],
    "Origem Especial: Cirurgião-Barbeiro": [{
        "id": "cirurgia", "rotulo": "Cirurgia (2 PM, completa: remove 1 condição, alvo perde 1d6 PV)",
        "mods": {"texto": "Remove 1 condição; alvo sofre 1d6 de dano"}, "custo_pm": 2, "rolagem": "1d6", "apenas_lembrete": True,
    }],
    "Origem Especial: Cocheiro": [{
        "id": "veiculo", "rotulo": "Conduzindo veículo (+2 Defesa e resistências)",
        "mods": {"defesa": 2, "resistencias": 2},
    }],
    "Origem Especial: Construtor": [{
        "id": "ignorar_rd", "rotulo": "Ignorar RD de objetos/construtos (2 PM)",
        "mods": {"texto": "Ataques ignoram RD de objetos e construtos"}, "custo_pm": 2, "apenas_lembrete": True,
    }],
    "Origem Especial: Contrabandista": [{
        "id": "ocultar", "rotulo": "Ocultando itens (+5 Ladinagem)",
        "mods": {"pericias": {"Ladinagem": 5}},
    }],
    "Origem Especial: Coureiro": [{
        "id": "couro", "rotulo": "Armadura de couro reforçada temporariamente (+1 Defesa)",
        "mods": {"defesa": 1},
    }],
    "Origem Especial: Freira": [{
        "id": "ajudar_cura", "rotulo": "Ajudar/Curar (1 PM: +1d4 ao ajudar ou +1 dado de cura)",
        "mods": {"texto": "+1d4 ao ajudar ou +1 dado de cura (1 PM)"}, "custo_pm": 1, "rolagem": "1d4", "apenas_lembrete": True,
    }],
    "Origem Especial: Interrogador": [{
        "id": "vs_feridos", "rotulo": "Contra criaturas feridas (+1 margem de ameaça)",
        "mods": {"margem_ameaca": 1},
    }],
    "Origem Especial: Ladrão de Túmulos": [{
        "id": "vs_mortos_vivos", "rotulo": "Contra mortos-vivos (+2 Defesa e perícias)",
        "mods": {"defesa": 2, "pericias_todas": 2},
    }],
    "Origem Especial: Pescador": [{
        "id": "acao_preparada", "rotulo": "Executando ação preparada (+2 em testes)",
        "mods": {"pericias_todas": 2, "ataque": 2},
    }],
    "Origem Especial: Servo": [{
        "id": "autoridades", "rotulo": "Contra autoridades (+2 Diplomacia e Enganação)",
        "mods": {"pericias": {"Diplomacia": 2, "Enganação": 2}},
    }],
    "Origem Especial: Suporte de Tropas": [{
        "id": "flanquear", "rotulo": "Flanqueando (+2 bônus ao ajudar / flanquear)",
        "mods": {"ataque": 2},
    }],

    # ─── Poderes Gerais (Combate / Destino / Magia / Raça / Grupo) ────────────
    "Bravura Indômita": [{
        "id": "cercado", "rotulo": "Adjacente a 2+ inimigos (+2 ataque e +2 margem de ameaça)",
        "mods": {"ataque": 2, "margem_ameaca": 2},
    }],
    "Coragem Aguerrida": [{
        "id": "ferido", "rotulo": "Metade ou menos dos PV (+2 Defesa e +2 perícias)",
        "mods": {"defesa": 2, "pericias_todas": 2},
    }],
    "Estudar o Adversário": [{
        "id": "erro", "rotulo": "Errou ataque no alvo (+2 ataque contra o mesmo alvo)",
        "mods": {"ataque": 2},
    }],
    "Matador de Monstros": [{
        "id": "vs_grande", "rotulo": "Contra criatura Grande ou maior (+1d10 dano)",
        "mods": {"dano_dados": "1d10"},
    }],
    "Mobilidade": [{
        "id": "moveu_6m", "rotulo": "Moveu-se 6m+ (+2 ataque e +2 Defesa até próximo turno)",
        "mods": {"ataque": 2, "defesa": 2},
    }],
    "Sanguinário": [{
        "id": "sede", "rotulo": "Causou 10+ dano (+1 dano cumulativo na cena)",
        "mods": {"dano": 1},
    }],
    "Sequência de Golpes": [{
        "id": "combo", "rotulo": "Acertou corpo a corpo (+1 ataque e +1 dano contra o mesmo alvo)",
        "mods": {"ataque_cac": 1, "dano": 1},
    }],
    "Truque da Mão Lesta": [{
        "id": "desprevenido", "rotulo": "1 mão livre (1×/cena: deixa inimigo adjacente desprevenido)",
        "mods": {"texto": "Deixa inimigo adjacente desprevenido (1×/cena)"}, "requer": "uma_arma_outra_mao_livre", "apenas_lembrete": True,
    }],
    "Andarilho Urbano": [{
        "id": "cidade", "rotulo": "Em uma cidade (+2 Defesa, Enganação e Investigação)",
        "mods": {"defesa": 2, "pericias": {"Enganação": 2, "Investigação": 2}},
    }],
    "Diligente": [{
        "id": "foco", "rotulo": "Ação de movimento (+2 em teste de perícia no turno)",
        "mods": {"pericias_todas": 2},
    }],
    "Foco em Habilidade": [{
        "id": "cd", "rotulo": "Habilidade escolhida (+2 CD)",
        "mods": {"cd": 2},
    }],
    "Meditação Autoafirmativa": [{
        "id": "meditou", "rotulo": "Meditação bem-sucedida (+2 ataque, Defesa e perícias)",
        "mods": {"ataque": 2, "defesa": 2, "pericias_todas": 2},
    }],
    "Especialização em Magia": [{
        "id": "cd", "rotulo": "Magia com Foco em Magia (+2 CD)",
        "mods": {"cd_magias": 2},
    }],
    "Gênese Elemental": [{
        "id": "capangas", "rotulo": "Aprimoramento (+3 PM: cria 1d4+1/círculo capangas elementais)",
        "mods": {"texto": "Cria 1d4 (+1/círculo) capangas elementais"}, "custo_pm": 3, "rolagem": "1d4", "apenas_lembrete": True,
    }],
    "Magia Suspensa": [
        {"id": "completa", "rotulo": "Execução completa (+1 CD)", "mods": {"cd_magias": 1}},
        {"id": "2_rodadas", "rotulo": "Execução 2 rodadas (+2 CD)", "mods": {"cd_magias": 2}},
    ],
    "Ajudante Nato": [{
        "id": "ajudar", "rotulo": "Ajudando/Flanqueando (+1 bônus ao ajudar; aliados +3 flanqueando)",
        "mods": {"ataque": 1},
    }],
    "Amo": [
        {"id": "pedido_amo", "rotulo": "Desejos a pedido do amo (−2 PM)", "mods": {"custo_pm_magias": -2}},
        {"id": "amo_perigo", "rotulo": "Amo em perigo (−2 perícias)", "mods": {"pericias_todas": -2}},
    ],
    "Arma Amada": [{
        "id": "arma", "rotulo": "Usando arma amada (+2 dano e +5 contra desarmar/quebrar)",
        "mods": {"dano": 2},
    }],
    "Arma Natural Aprimorada": [{
        "id": "natural", "rotulo": "Arma natural racial (+1 passo de dano e +1 margem de ameaça)",
        "mods": {"passo_dano": 1, "margem_ameaca": 1},
    }],
    "Arquearia Élfica": [{
        "id": "arco", "rotulo": "Com arco (+2 dano)",
        "mods": {"dano": 2},
    }],
    "Atração pela Pólvora": [{
        "id": "fogo", "rotulo": "Com armas de fogo (+1 ataque e +2 dano)",
        "mods": {"ataque_dist": 1, "dano": 2},
    }],
    "Esgrima Élfica": [{
        "id": "espada", "rotulo": "Com espadas (+1 ataque; contam como ágeis)",
        "mods": {"ataque_cac": 1},
    }],
    "Familiar de Elemento": [{
        "id": "aprimoramento", "rotulo": "Magia do elemento (+1 PM gratuito p/ aprimoramento)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Familiar de Luz": [{
        "id": "aprimoramento", "rotulo": "Magia de luz (+1 PM gratuito p/ aprimoramento)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Familiar de Trevas": [{
        "id": "aprimoramento", "rotulo": "Magia de trevas (+1 PM gratuito p/ aprimoramento)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Fúria Natural": [{
        "id": "furia", "rotulo": "Em fúria com armas naturais (+1 passo de dano e +1 margem)",
        "mods": {"passo_dano": 1, "margem_ameaca": 1},
    }],
    "Gavinhas": [{
        "id": "armadura", "rotulo": "Sob Armadura de Allihanna (2 gavinhas 1d4, 1 PM ataque extra)",
        "mods": {"texto": "2 gavinhas (1d4, x2, impacto, 3m)"}, "custo_pm": 1, "rolagem": "1d4", "apenas_lembrete": True,
    }],
    "Ginete de Javali": [{
        "id": "javali", "rotulo": "Com javali doherita (+2 Adestramento e Cavalgar)",
        "mods": {"pericias": {"Adestramento": 2, "Cavalgar": 2}}, "automatico": True,
    }],
    "Golpe no Joelho": [{
        "id": "maior", "rotulo": "No espaço de criatura maior (+1 passo de dano e +2 margem)",
        "mods": {"passo_dano": 1, "margem_ameaca": 2},
    }],
    "Magia Ofídica": [{
        "id": "veneno", "rotulo": "Venenos (+1 CD e +1 perda PV/dado por círculo)",
        "mods": {"cd": 1},
    }],
    "Meditação Mística": [{
        "id": "meditar", "rotulo": "1×/dia: medita 1d4 min para recuperar PM = nível",
        "mods": {"texto": "Recupera PM iguais ao nível (1×/dia)"}, "rolagem": "1d4", "apenas_lembrete": True,
    }],
    "Pirata Oceânico": [{
        "id": "tridente", "rotulo": "Com tridente/arpão (+2 ataque; contam como ágeis)",
        "mods": {"ataque": 2},
    }],
    "Protetor Táurico": [{
        "id": "carregando", "rotulo": "Carregando aliado (cobertura leve +5 Defesa para aliado)",
        "mods": {"defesa": 5},
    }],
    "Saliva Corrosiva": [{
        "id": "acido", "rotulo": "Mordida ou arma revestida (+1d6 ácido)",
        "mods": {"dano_dados": "1d6"},
    }],
    "Sangue Mágico (Poder de Raça)": [{
        "id": "ativo", "rotulo": "1×/dia: ganha PM até Con (perde 1d4 PV/PM no fim do turno)",
        "mods": {"pm_temp": 1, "texto": "Ganha PM até Con; perde 1d4 PV/PM no fim do turno"}, "rolagem": "1d4",
    }],
    "Veneno Aprimorado": [{
        "id": "veneno", "rotulo": "Natureza Venenosa aprimorada (2d12 perda de PV)",
        "mods": {"texto": "Veneno causa perda de 2d12 PV"}, "rolagem": "2d12", "apenas_lembrete": True,
    }],
    "Barragem de Golpes": [{
        "id": "aliado", "rotulo": "Aliado causou dano no alvo (+1 dano cumulativo)",
        "mods": {"dano": 1},
    }],
    "Conforto Familiar": [{
        "id": "descanso", "rotulo": "Dormiu perto de aliados (+3 PV e +1 PM temp/patamar)",
        "mods": {"pv_temp": 3, "pm_temp": 1},
    }],
    "Parede de Escudos": [{
        "id": "parede", "rotulo": "Adjacente a aliados com escudo (+5 Defesa e RD 5)",
        "mods": {"defesa": 5, "rd": 5}, "requer": "escudo",
    }],
    "Saúde Coletiva": [{
        "id": "cura", "rotulo": "Curando membro do grupo (+2 PV por dado de cura)",
        "mods": {"cura_por_dado": 2},
    }],
    "Carregado": [{
        "id": "energizado", "rotulo": "Arma energizada (+2d8 de dano no próximo ataque)",
        "mods": {"dano_dados": "2d8"},
    }],
    "Sequencial": [{
        "id": "combo", "rotulo": "Ataque sequencial (+1d6 de dano, sobe +1 passo/acerto)",
        "mods": {"dano_dados": "1d6"},
    }],
    "Sifão": [{
        "id": "drenar", "rotulo": "Sifão (+1 PM temporário a cada 10 pontos de dano)",
        "mods": {"pm_temp": 1},
    }],
    "Simetria Radial": [{
        "id": "agarrar", "rotulo": "Evitar ser agarrado (+5; imune a flanquear/caído)",
        "mods": {"pericias": {"Luta": 5, "Acrobacia": 5}},
    }],

    # ─── Classes Variantes & Treinador (Heróis de Arton) ──────────────────────
    "Petisco Merecido": [{
        "id": "petisco", "rotulo": "Petisco Merecido (2 PM: +2 For/Des no melhor amigo)",
        "mods": {"texto": "+2 For e Des ao melhor amigo em alcance curto"}, "custo_pm": 2, "apenas_lembrete": True,
    }],
    "Façanha Atlética": [{
        "id": "pm", "rotulo": "Façanha Atlética (1 PM: +2 em teste de perícia, até For PM)",
        "mods": {"pericias_todas": 2}, "custo_pm": 1,
    }],
    "Orgulho": [{
        "id": "pm", "rotulo": "Orgulho (1 PM: +2 em teste de perícia, até Car PM)",
        "mods": {"pericias_todas": 2}, "custo_pm": 1,
    }],
    "Suborno": [{
        "id": "ouro", "rotulo": "Suborno pago (1+ TO: +2 CD em Enfeitiçar)",
        "mods": {"cd_magias": 2},
    }],
    "Ostentação": [{
        "id": "banhado", "rotulo": "Item banhado a ouro (+1 CD de habilidades de burguês)",
        "mods": {"cd": 1},
    }],
    "Magnata": [{
        "id": "ouro_pm", "rotulo": "Consumiu TO para pagar PM (+10 PV temporários)",
        "mods": {"pv_temp": 10},
    }],
    "Truques de Capa": [{
        "id": "distracao", "rotulo": "Capa esvoaçante (2 PM: +5 Reflexos e Vontade)",
        "mods": {"pericias": {"Reflexos": 5, "Vontade": 5}}, "custo_pm": 2,
    }],
    "Técnica Avançada": [{
        "id": "classica", "rotulo": "Escola Clássica (+5 dano)",
        "mods": {"dano": 5},
    }],
    "Vínculo com a Terra": [{
        "id": "terreno", "rotulo": "No terreno do sítio sagrado (−1 PM em magias)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Temperado pelo Clima": [{
        "id": "clima", "rotulo": "Elemento do sítio sagrado (RD 5)",
        "mods": {"rd": 5},
    }],
    "Sequência Especial": [{
        "id": "combo", "rotulo": "Sequência Especial (2 PM: +2 ataque e +2 dano)",
        "mods": {"ataque": 2, "dano": 2}, "custo_pm": 2,
    }],
    "Fúria Primitiva": [{
        "id": "furia", "rotulo": "Sem armadura e arma primitiva (Fúria −1 PM)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Magificação": [{
        "id": "cargas", "rotulo": "1+ carga arcana e 1+ marcial (+2 ataque e +2 dano)",
        "mods": {"ataque": 2, "dano": 2},
    }],
    "Bravado Magimarcial": [
        {"id": "magia", "rotulo": "Gasta 1 carga marcial (−1 PM em magia)", "mods": {"custo_pm_magias": -1}},
        {"id": "ataque", "rotulo": "Gasta 1 carga arcana (+1d6 dano em ataque)", "mods": {"dano_dados": "1d6"}},
    ],
    "Dança Defensiva": [
        {"id": "tr", "rotulo": "Gasta 1 carga marcial (+5 em resistências)", "mods": {"resistencias": 5}},
        {"id": "rd", "rotulo": "Gasta 1 carga arcana (RD 10)", "mods": {"rd": 10}},
    ],
    "Domínio Sobre a Morte": [{
        "id": "necro", "rotulo": "Magia de necromancia (custo em PM pela metade)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Ladainha de Combate": [{
        "id": "ativa", "rotulo": "Ladainha ativa (2 PM: +1 ataque, +1 dano e +1 Defesa em 9m)",
        "mods": {"ataque": 1, "dano": 1, "defesa": 1}, "custo_pm": 2,
    }],
    "Santo Curandeiro": [{
        "id": "curar", "rotulo": "Santo Curandeiro (1+ PM: cura 2d8 PV em alcance médio)",
        "mods": {"texto": "Aliado mais ferido em alcance médio recupera 2d8 PV"}, "custo_pm": 1, "rolagem": "2d8", "apenas_lembrete": True,
    }],
    "Pira Santa": [{
        "id": "pira", "rotulo": "Pira Santa sob Ladainha (1+ PM: dano de luz em inimigo)",
        "mods": {"texto": "Causa dano de luz ao inimigo de maior ND em alcance médio"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Vingador Santificado": [{
        "id": "dobro", "rotulo": "Ladainha (+5 PM: dobra bônus e imune a críticos)",
        "mods": {"ataque": 1, "dano": 1, "defesa": 1}, "custo_pm": 5,
    }],
    "Rajada de Flechas": [{
        "id": "rajada", "rotulo": "Rajada de Flechas (2 PM: ataca raio 3m com +2 dano)",
        "mods": {"dano": 2}, "custo_pm": 2,
    }],
    "Roubo Divino": [{
        "id": "usurpar", "rotulo": "Usurpar (−1 PM e +1 CD a cada 10 em Enganação)",
        "mods": {"custo_pm_magias": -1, "cd_magias": 1},
    }],
    "Jovem Pajem": [{
        "id": "treino", "rotulo": "Já treinado (+2 Adestramento ou Ofício armeiro)",
        "mods": {"pericias": {"Adestramento": 2}},
    }],
    "Suserano": [{
        "id": "vassalos", "rotulo": "Com vassalos inferiores (+5 Diplomacia e Intimidação)",
        "mods": {"pericias": {"Diplomacia": 5, "Intimidação": 5}},
    }],
    "Marquês": [{
        "id": "soldado", "rotulo": "Caminho do Soldado (RD 5 e +2 Defesa)",
        "mods": {"rd": 5, "defesa": 2},
    }],
    "Charme": [{
        "id": "pericia", "rotulo": "Charme (1 PM: +2 em teste de perícia, até Car PM)",
        "mods": {"pericias_todas": 2}, "custo_pm": 1,
    }],
    "Disfarce Elaborado": [{
        "id": "disfarce", "rotulo": "Disfarce Elaborado (−3 PM temporários p/ usar 1 poder do disfarce)",
        "mods": {"pm_temp": -3},
    }],

    # ─── Novos Poderes de Classe (Heróis de Arton) ────────────────────────────
    "Alquimia Arcana": [{
        "id": "cd", "rotulo": "Preparados e poções (+1 CD por círculo acessível)",
        "mods": {"cd": 1},
    }],
    "Apoteose Dracônica": [{
        "id": "elem", "rotulo": "Magia do elemento (+1 dano por dado)",
        "mods": {"dano": 1},
    }],
    "Apoteose Feérica": [{
        "id": "vontade", "rotulo": "Inimigo falhou em Vontade (+1 PM temp, +2 se encantamento/ilusão)",
        "mods": {"pm_temp": 1},
    }],
    "Arcanista de Linha de Frente": [{
        "id": "adjacente", "rotulo": "Alvo adjacente (+2 CD efetiva e +1 dado extra de dano)",
        "mods": {"cd_magias": 2},
    }],
    "Magia Performática": [{
        "id": "atuacao", "rotulo": "Atuação CD 20+PM (+1 CD em magia)",
        "mods": {"cd_magias": 1},
    }],
    "O Próprio Sangue": [{
        "id": "reaprendida", "rotulo": "Magia reaprendida como feiticeiro (+2 CD)",
        "mods": {"cd_magias": 2},
    }],
    "Transliteração Impossível": [{
        "id": "pergaminho", "rotulo": "Com pergaminho de magia conhecida (+2 PM para aprimoramentos)",
        "mods": {"custo_pm_magias": -2},
    }],
    "Ampliar Brado": [{
        "id": "brado", "rotulo": "Brados (alcance médio e +2 CD)",
        "mods": {"cd": 2},
    }],
    "Arremesso Violento": [{
        "id": "furia", "rotulo": "Em fúria com arremesso (+1 passo de dano)",
        "mods": {"passo_dano": 1},
    }],
    "Brado: Assombroso": [{
        "id": "ativo", "rotulo": "Brado Assombroso (1+ PM: 1d6 psíquico/PM, Von CD Con metade)",
        "mods": {"texto": "1d6 psíquico por PM gasto (Von CD Con metade)"}, "custo_pm": 1, "rolagem": "1d6", "apenas_lembrete": True,
    }],
    "Enigma do Aço": [{
        "id": "mundana", "rotulo": "Com arma mundana (+5 ataque e +2 dados extras de dano)",
        "mods": {"ataque": 5},
    }],
    "Fúria Bestial": [{
        "id": "furia", "rotulo": "Em fúria com armas naturais (+2 passos de dano e +1 multiplicador)",
        "mods": {"passo_dano": 2, "multiplicador_critico": 1},
    }],
    "Fúria Elemental": [{
        "id": "furia", "rotulo": "Em fúria (+1d12 dano elemental)",
        "mods": {"dano_dados": "1d12"},
    }],
    "Impiedoso": [{
        "id": "vulneravel", "rotulo": "Contra criatura vulnerável (+2 ataque, dano e CD)",
        "mods": {"ataque": 2, "dano": 2, "cd": 2, "cd_magias": 2},
    }],
    "Sede Sanguinária": [{
        "id": "abate", "rotulo": "Crítico ou abate em fúria (+10 PV e +2 PM)",
        "mods": {"pv_temp": 10, "pm_temp": 2},
    }],
    "Acorde Místico": [{
        "id": "ativo", "rotulo": "Acorde Místico (1d6+1d6/círculo, Atuação vs Vontade)",
        "mods": {"texto": "Causa 1d6 (+1d6/círculo) em alcance curto"}, "rolagem": "1d6", "apenas_lembrete": True,
    }],
    "Música: Marcha Vitoriosa": [{
        "id": "marcha", "rotulo": "Marcha Vitoriosa (+1 dano por cada 10 em Atuação)",
        "mods": {"dano": 2},
    }],
    "Portas da Fama": [{
        "id": "proibido", "rotulo": "Entrar em lugar proibido (+10 Diplomacia, Enganação e Furtividade)",
        "mods": {"pericias": {"Diplomacia": 10, "Enganação": 10, "Furtividade": 10}},
    }],
    "Triunfo do Amor": [{
        "id": "ativo", "rotulo": "Conquista romântica (+1 PM/patamar na aventura)",
        "mods": {"pm_por_patamar": 1},
    }],
    "Dançar nas Cordas": [{
        "id": "passou", "rotulo": "Ataque Acrobático após passar por inimigo (+5 ataques no turno)",
        "mods": {"ataque": 5},
    }],
    "Introdução Calorosa": [{
        "id": "padrao", "rotulo": "1ª rodada (+2 dano ou +1 PM temp)",
        "mods": {"dano": 2, "pm_temp": 1},
    }],
    "Lobo do Mar": [{
        "id": "novo_lugar", "rotulo": "Em lugar nunca visitado (Audácia −1 PM e funciona em ataques)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Pirouette": [{
        "id": "ativo", "rotulo": "Sob En Garde (+5 Defesa por 1 rodada)",
        "mods": {"defesa": 5},
    }],
    "Identificar Presas": [{
        "id": "info", "rotulo": "Presa identificada (+1 dano por informação)",
        "mods": {"dano": 1},
    }],
    "Lâminas Guardiãs": [{
        "id": "duas_armas", "rotulo": "Duas armas corpo a corpo (+2 Defesa e resistências)",
        "mods": {"defesa": 2, "resistencias": 2}, "requer": "duas_armas",
    }],
    "Lanceiro": [{
        "id": "lanca", "rotulo": "Com lança (+2 ataque e +2 dano; 2 mãos +1 passo)",
        "mods": {"ataque": 2, "dano": 2},
    }],
    "Primeiro Sangue": [{
        "id": "rodada_1", "rotulo": "1ª rodada de combate (+2 ataque e +2 passos de dano)",
        "mods": {"ataque": 2, "passo_dano": 2},
    }],
    "Tiro de Abate": [{
        "id": "mirar", "rotulo": "Mirando (+2 ataque à distância e +2 margem de ameaça)",
        "mods": {"ataque_dist": 2, "margem_ameaca": 2},
    }],
    "Tocaia Habilidosa": [{
        "id": "marca", "rotulo": "Marca da Presa (+1 CD por PM gasto)",
        "mods": {"cd": 1},
    }],
    "Último Sangue": [{
        "id": "sangrando", "rotulo": "Contra alvo sangrando (+1 passo/dado extra de dano)",
        "mods": {"passo_dano": 1},
    }],
    "Armas da Cavalaria": [{
        "id": "cavalaria", "rotulo": "Com arma de cavalaria (+2 ataque e +2 dano)",
        "mods": {"ataque": 2, "dano": 2},
    }],
    "Cavaleiro das Paixões": [{
        "id": "paixoes", "rotulo": "Evocar Paixões (+5 em testes de atributo)",
        "mods": {"pericias_todas": 5},
    }],
    "Paixão: Amor": [{
        "id": "amor", "rotulo": "Paixão: Amor (recupera 2d4 PM por ponto de Duelo)",
        "mods": {"pm_temp": 4}, "rolagem": "2d4",
    }],
    "Paixão: Honra": [{
        "id": "honra", "rotulo": "Paixão: Honra (recupera 2d12 PV por ponto de Duelo)",
        "mods": {"pv_temp": 12}, "rolagem": "2d12",
    }],
    "Canalizar Concentrado": [{
        "id": "alvo_unico", "rotulo": "Canalizar Energia em alvo único (+2 CD e +1/dado)",
        "mods": {"cd": 2},
    }],
    "Égide da Fé": [{
        "id": "escudo_fe", "rotulo": "Escudo da Fé (+5 PV temporários por +1 Defesa)",
        "mods": {"pv_temp": 10},
    }],
    "Liturgia Marcial": [{
        "id": "ativo", "rotulo": "Ação de movimento (+2 ataque e +2 dano no próximo ataque)",
        "mods": {"ataque_cac": 2, "dano": 2},
    }],
    "Banquete Selvagem": [{
        "id": "ativo", "rotulo": "Forma selvagem devorando (+5 Intimidação e +2 dano)",
        "mods": {"pericias": {"Intimidação": 5}, "dano": 2},
    }],
    "Ciclo da Vida": [{
        "id": "cadaver", "rotulo": "1×/cena: decompõe cadáver (+2 PM por ND)",
        "mods": {"pm_temp": 2},
    }],
    "Oráculo da Natureza": [{
        "id": "imovel", "rotulo": "Imóvel (+2 CD de magias e −2 PM para aprimoramentos)",
        "mods": {"cd_magias": 2, "custo_pm_magias": -2},
    }],
    "Determinação Inabalável": [{
        "id": "ferido", "rotulo": "Metade ou menos dos PV (+2 resistências; Durão −1 PM)",
        "mods": {"resistencias": 2},
    }],
    "Estrategista Inspirador": [{
        "id": "turno_1", "rotulo": "1º turno (+1 PM temp a cada 10 em Guerra)",
        "mods": {"pm_temp": 2},
    }],
    "Executor": [{
        "id": "ferido", "rotulo": "Contra alvo com menos da metade dos PV (+1d6 dano)",
        "mods": {"dano_dados": "1d6"},
    }],
    "Mente Disciplinada": [{
        "id": "aliado", "rotulo": "Sob bônus numérico de aliado (+1 extra em Defesa/dano/perícia)",
        "mods": {"defesa": 1, "dano": 1, "pericias_todas": 1},
    }],
    "Recuperar Fôlego": [{
        "id": "0_pm", "rotulo": "1×/cena com 0 PM (recupera 1d8 PM)",
        "mods": {"pm_temp": 4}, "rolagem": "1d8",
    }],
    "Resiliência Marcial": [{
        "id": "dano_letal", "rotulo": "Sofreu dano letal (+1 RD cumulativa na cena)",
        "mods": {"rd": 1},
    }],
    "Alquimista Exímio": [{
        "id": "alquimia", "rotulo": "Preparados e poções (+2 CD e +1/dado)",
        "mods": {"cd": 2},
    }],
    "Estilista": [{
        "id": "vestuario", "rotulo": "Vestuário próprio (+1 bônus e soma em Diplomacia/Enganação)",
        "mods": {"pericias": {"Diplomacia": 1, "Enganação": 1}},
    }],
    "Forçar a Calibragem": [{
        "id": "calibrar", "rotulo": "Forçar engenhoca (−5 Ofício, +2 CD)",
        "mods": {"pericias": {"Ofício": -5}, "cd": 2},
    }],
    "Ameaça Brutal": [{
        "id": "feriu", "rotulo": "Assustar alvo ferido na última rodada (+5 Intimidação)",
        "mods": {"pericias": {"Intimidação": 5}},
    }],
    "Conhecimento Anatômico": [{
        "id": "humanoide", "rotulo": "Ataque Furtivo vs humanoide (+1 passo nos dados)",
        "mods": {"passo_dano": 1},
    }],
    "Precisão Furtiva": [{
        "id": "desprevenido", "rotulo": "Alvo desprevenido/flanqueado (+2 margem de ameaça)",
        "mods": {"margem_ameaca": 2},
    }],
    "Sabotagem Corrosiva": [{
        "id": "acido", "rotulo": "Gastando ácido (+5 Ladinagem)",
        "mods": {"pericias": {"Ladinagem": 5}},
    }],
    "Caminhar pelas Paredes": [{
        "id": "saltar", "rotulo": "Saltando (+10 Atletismo)",
        "mods": {"pericias": {"Atletismo": 10}},
    }],
    "Caminho Suave": [{
        "id": "manobra", "rotulo": "Manobra desarmada (1 PM: +2 Luta, até Sab PM)",
        "mods": {"pericias": {"Luta": 2}}, "custo_pm": 1,
    }],
    "Ruas Furiosas": [{
        "id": "quebrar", "rotulo": "Destruiu objeto (+1d6 × Con PV temporários)",
        "mods": {"pv_temp": 6}, "rolagem": "1d6",
    }],
    "Sequência Defensiva": [{
        "id": "acertou", "rotulo": "Acertou ataque desarmado (+2 Defesa cumulativo)",
        "mods": {"defesa": 2},
    }],
    "Discurso de Batalha": [{
        "id": "turno_1", "rotulo": "1º turno (+2 PM temp por 10 em Diplomacia/Intimidação)",
        "mods": {"pm_temp": 2},
    }],
    "Ordens Encorajadoras": [{
        "id": "ordens", "rotulo": "Sob Gritar Ordens (+10 PV temporários)",
        "mods": {"pv_temp": 10},
    }],
    "Senescal": [{
        "id": "dominio", "rotulo": "Testes de base/domínio (+1 por patamar)",
        "mods": {"pericias_todas": 1},
    }],
    "Voz Límpida": [{
        "id": "aliados", "rotulo": "Habilidades de nobre em aliados (−1 PM)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Aura Vingadora": [{
        "id": "aura", "rotulo": "Na aura (+1d6 luz em 1 ataque corpo a corpo/rodada)",
        "mods": {"dano_dados": "1d6"},
    }],
    "Expurgo Sagrado": [{
        "id": "abissal", "rotulo": "Golpe Divino vs abissais/mortos-vivos (−1 PM e +1 passo)",
        "mods": {"custo_pm_magias": -1, "passo_dano": 1},
    }],
    "Sacrifício": [{
        "id": "ativo", "rotulo": "Sacrifica 5 PV/patamar (+1d10 dano/patamar corpo a corpo)",
        "mods": {"dano_dados": "1d10"},
    }],
    "Bom Garoto": [{
        "id": "abate", "rotulo": "Melhor amigo fez crítico ou zerou inimigo (+1 PM)",
        "mods": {"pm_temp": 1},
    }],
    "Charme Cafajeste": [
        {"id": "inamistoso", "rotulo": "Enfeitiçar alvo inamistoso (+2 CD)", "mods": {"cd_magias": 2}},
        {"id": "hostil", "rotulo": "Enfeitiçar alvo hostil (+5 CD)", "mods": {"cd_magias": 5}},
    ],
    "Lógica Gnômica": [{
        "id": "int_pericia", "rotulo": "Lógica Gnômica (1×/cena, 3 PM: Inteligência em perícia exceto ataque)",
        "mods": {"pericia_atributo_opcao": {"_todas_exceto_ataque": "int"}}, "custo_pm": 3,
    }],
    "Disfarce Mental": [{
        "id": "disfarce_ilusorio", "rotulo": "Sob Disfarce Ilusório (INT na perícia do disfarce; +5 vs Adivinhação)",
        "mods": {"pericia_atributo_opcao": {"_todas": "int"}},
    }],
}

NARRATIVOS_HEROIS: Dict[str, str] = {
    # Passivos parciais ou regras de progressão/economia/downtime de Heróis de Arton
    "Origem Especial: Padeiro": "Bônus +1 dano com armas de impacto já aplicado em inventario.py; substituição de Atletismo por Ofício (cozinheiro) é situacional.",
    "Líder da Matilha": "Permite estender Direcionar a outros melhores amigos (regra de múltiplos companheiros).",
    "Sangue Élfico": "Visão na penumbra e +1 PM/nível ímpar já aplicados por visao_penumbra e pm_por_nivel_impar.",
    "Magia Instintiva": "Sabedoria como atributo-chave de magias arcanas/Misticismo já aplicado por pericia_atributo_opcao.",
    "Afinidade Elemental (Água)": "Deslocamento de natação e magia Criar Elementos já aplicados pelos efeitos raciais.",
    "Alma Livre": "Permite escolher 1 poder de outra classe com nível -4 (regra de construção de ficha).",
    "Tradição Perdida": "Regra de construção: escolhe atributo para somar nos PM de classe conjuradora.",
    "Dinheiro Atrai Dinheiro": "+5% nas tabelas de tesouro do grupo (regra econômica de mesa).",
    "Língua das Criaturas": "Comunicação com criaturas não inteligentes (Int -4 ou -5 é critério qualitativo).",
    "Poder Monetário": "Conversão de TO em PM até Carisma (regra econômica de gasto).",
    "Negociante Nato": "Venda de itens por 60% (+10% a cada 10 acima de CD 20 — regra econômica).",
    "Novo Rico": "+1 PM por nível de poder de cada item mágico vestido (regra de itens mágicos).",
    "Grunhidos": "Conhece idioma rústico + 1 palavra em valkar por nível (regra narrativa).",
    "Machado de Pedra": "Lista específica de proficiências da variante (já aplicada na classe).",
    "Necropotência": "Regra de absorção de PM ao dobrar gasto de PV de conexão com a morte.",
    "Ritual do Lich": "Regra de campanha/downtime (Filactério T$ 20.000, Poção do Sono Eterno).",
    "Tiro de Supressão": "Debuff -1 cumulativo em ataques do alvo de Marca da Presa.",
    "Disparo Constritor": "2 PM ao mirar para executar manobra à distância (regra tática).",
    "Usurpar": "Enganação CD 15+ para lançar magia divina (regra de conjuração da variante).",
    "Poder Capturado": "1 hora + Enganação CD 20 para roubar 1 poder concedido.",
    "Visconde": "Progressão de título do Vassalo (Caminho do Soldado/Governante).",
    "Conde": "Orçamento T$ 30.000 em itens mágicos + 1 poder (regra de título).",
    "Duque": "Autoridade Feudal sobe 1 passo + 1 poder (regra de título).",
    "Alto Rei": "Orçamento T$ 100.000 e +2 limite de parceiros (regra de título).",
    "Imperador": "+1 em dois atributos + 1 magia divina de até 5º círculo (regra de título).",
    "Truques do Ofício": "Tabela de círculos de magias simuladas do Ventanista.",
    "Provocação Ousada": "Buff +2 para inimigos no 1º turno (regra tática de mesa).",
    "Agrilhoar os Caídos": "Aprisiona espírito ao zerar vivo com necromancia (regra narrativa).",
    "Brado Vitorioso": "Usa brado como ação livre em crítico/abate (regra de ação).",
    "História de Acampamento": "+1 PM/nível no descanso após 1h entretendo (regra de descanso).",
    "Cortejo de Espadas": "Ignora terreno difícil ao passar por inimigo com Acrobacia.",
    "Lorotas da Terra e do Mar": "10 min + Enganação CD 15 para usar 1 poder de mentira no dia.",
    "Onda de Sangue": "Sangramento sobe +1 passo até d12 (condição no inimigo).",
    "Batedor Marcial": "Usa Sobrevivência no lugar de Guerra e recupera 1 PM ao analisar terreno.",
    "Investida Defensiva": "Isenção da penalidade de -2 Defesa na investida.",
    "Mestre das Posturas": "Posturas custam -1 PM e permite manter 2 simultâneas.",
    "Presente dos Deuses": "Concede arma superior/mágica (regra de tesouro/equipamento).",
    "Companheiro Aberrante": "Concede tipo aberrante ao companheiro animal.",
    "Galvanização": "5% do preço para material especial temporário na cena (regra econômica).",
    "Gênio Inovador": "Int em 2 perícias + melhoria gratuita + 2 materiais especiais.",
    "Oficina Esotérica": "Oficina de Campo em esotéricos/poções/pergaminhos.",
    "Chefe de Gangue": "Capangas recebem Ataque Furtivo +1d6 e Evasão.",
    "Improvisação Arcana": "+1 PM em aprimoramentos de pergaminho a cada 2 pontos acima da CD.",
    "Papo Furado": "Melhora atitude da criatura em +1 categoria (regra social).",
    "Mestre das Combinações": "Contagem de combinações sobe +2 por combinação diferente.",
    "Agente de Elite": "Parceiro veterano ou 1 poder de outra classe (nível -4).",
    "Comandante de Campo": "Bônus aplicados aos capangas (+2 dano, +Car Defesa).",
    "Comitiva": "Limite de parceiros +1 (+2 no 11º nível).",
    "Fofocas da Corte": "1h em ambiente social concede 4d6 dados de auxílio.",
    "Hedonismo Aristocrático": "1h + T$ 100/500/2.000 em luxos para PM temporários (regra econômica).",
    "Líder Impiedoso": "Recupera 1 PM quando aliado sob Gritar Ordens faz crítico/abate.",
    "Linhagem Distinta": "Orgulho custa -1 PM; 1×/cena +5 PM dobra bônus.",
}
