# -*- coding: utf-8 -*-
"""Catálogo curado de modificadores situacionais (toggles) por habilidade.

Fase 1 — Tormenta20: Jogo do Ano (T20 JdA).
Ver ``regras/situacionais.py`` para o formato. Chave = nome exato da habilidade.
"""
from typing import Any, Dict, List

SITUACIONAIS: Dict[str, List[Dict[str, Any]]] = {
    # ═════════════════════════════════════════════════════════════════════════
    # PODERES GERAIS — COMBATE (T20 JdA)
    # ═════════════════════════════════════════════════════════════════════════
    "Ataque Poderoso": [{
        "id": "ativo", "rotulo": "Ataque Poderoso (–2 ataque, +5 dano)",
        "mods": {"ataque": -2, "dano": 5, "_filtro_arma": "cac_ou_arremesso_potente"},
    }],
    "Ataque Preciso": [{
        "id": "ativo", "rotulo": "Uma arma (outra mão livre): +2 margem, +1 multiplicador",
        "mods": {"margem_ameaca": 2, "multiplicador_critico": 1, "_filtro_arma": "cac"},
        "requer": "uma_arma_outra_mao_livre", "automatico": True,
    }],
    "Carga de Cavalaria": [{
        "id": "investida", "rotulo": "Investida montada (+2d8 dano)",
        "mods": {"dano_dados": "2d8"},
    }],
    "Combate Defensivo": [{
        "id": "ativo", "rotulo": "Combate Defensivo (–2 ataque, +5 Defesa)",
        "mods": {"ataque": -2, "defesa": 5},
    }],
    "Derrubar Aprimorado": [{
        "id": "manobra", "rotulo": "Manobra Derrubar (+2 Luta; 1 PM ataque extra)",
        "mods": {"pericias": {"Luta": 2}}, "custo_pm": 0,
    }],
    "Desarmar Aprimorado": [{
        "id": "manobra", "rotulo": "Manobra Desarmar (+2 Luta; 1 PM arremessa arma)",
        "mods": {"pericias": {"Luta": 2}}, "custo_pm": 0,
    }],
    "Disparo Rápido": [{
        "id": "ativo", "rotulo": "Disparo Rápido (ataque extra à distância, –2 ataques)",
        "mods": {"ataque_dist": -2, "_filtro_arma": "dist"},
    }],
    "Empunhadura Poderosa": [{
        "id": "arma_maior", "rotulo": "Usando arma de tamanho maior (–2 em vez de –5)",
        "mods": {"ataque": -2},
    }],
    "Encouraçado": [{
        "id": "pesada", "rotulo": "Armadura pesada (+2 Defesa)",
        "mods": {"defesa": 2}, "requer": "armadura_pesada", "automatico": True,
    }],
    "Estilo de Arma e Escudo": [{
        "id": "escudo", "rotulo": "Com escudo (+2 Defesa)",
        "mods": {"defesa": 2}, "requer": "escudo", "automatico": True,
    }],
    "Estilo de Arma Longa": [{
        "id": "alongada", "rotulo": "Arma alongada (+2 ataque)",
        "mods": {"ataque_cac": 2, "_filtro_arma": "alongada"},
    }],
    "Estilo de Arremesso": [
        {"id": "dano", "rotulo": "Arma de arremesso (+2 dano)", "mods": {"dano": 2, "_filtro_arma": "arremesso"}},
        {"id": "saque_rapido", "rotulo": "Com Saque Rápido (+2 ataque)", "mods": {"ataque_dist": 2, "_filtro_arma": "arremesso"}},
    ],
    "Estilo de Duas Armas": [{
        "id": "ativo", "rotulo": "Agredir com duas armas (–2 nos ataques)",
        "mods": {"ataque": -2}, "requer": "duas_armas",
    }],
    "Estilo de Duas Mãos": [{
        "id": "duas_maos", "rotulo": "Empunhando arma de duas mãos (+5 dano)",
        "mods": {"dano": 5, "_filtro_arma": "duas_maos_nao_leve"},
    }],
    "Estilo de Uma Arma": [{
        "id": "uma_arma", "rotulo": "Uma arma e outra mão livre (+2 Defesa e Ataque)",
        "mods": {"defesa": 2, "ataque": 2, "_filtro_arma": "cac"},
        "requer": "uma_arma_outra_mao_livre", "automatico": True,
    }],
    "Estilo Desarmado": [{
        "id": "desarmado", "rotulo": "Ataque desarmado (1d6 letal/não letal)",
        "mods": {"texto": "Ataque desarmado 1d6"}, "rolagem": "1d6", "vinculado_motor": True,
    }],
    "Finta Aprimorada": [{
        "id": "fintar", "rotulo": "Fintar (+2 Enganação, ação de movimento)",
        "mods": {"pericias": {"Enganação": 2}},
    }],
    "Mira Apurada": [{
        "id": "mirar", "rotulo": "Mirando (+2 ataque e margem de ameaça)",
        "mods": {"ataque_dist": 2, "margem_ameaca": 2, "_filtro_arma": "dist"},
    }],
    "Quebrar Aprimorado": [{
        "id": "manobra", "rotulo": "Manobra Quebrar (+2 Luta; ataque extra ao destruir)",
        "mods": {"pericias": {"Luta": 2}},
    }],
    "Trespassar": [{
        "id": "abate", "rotulo": "Ataque extra ao zerar PV de inimigo (1 PM)",
        "mods": {"texto": "1 PM: ataque extra"}, "custo_pm": 1, "apenas_lembrete": True,
    }],

    # ═════════════════════════════════════════════════════════════════════════
    # PODERES GERAIS — DESTINO (T20 JdA)
    # ═════════════════════════════════════════════════════════════════════════
    "Atraente": [{
        "id": "atraido", "rotulo": "Contra quem se atrai (+2 perícias de Carisma)",
        "mods": {"pericias": {"Atuação": 2, "Diplomacia": 2, "Enganação": 2, "Intimidação": 2, "Jogatina": 2}},
    }],
    "Comandar": [{
        "id": "ativo", "rotulo": "Comandar aliados (+1 perícias, alcance médio, cena)",
        "mods": {"pericias_todas": 1}, "custo_pm": 1,
    }],
    "Foco em Perícia": [{
        "id": "ativo", "rotulo": "Rolar 2 dados na perícia escolhida e usar o melhor (1 PM)",
        "mods": {"texto": "2d20 pega o melhor"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Torcida": [{
        "id": "ativo", "rotulo": "Com torcida (+2 em perícias e Defesa)",
        "mods": {"pericias_todas": 2, "defesa": 2},
    }],
    "Venefício": [{
        "id": "cd", "rotulo": "CD de venenos (+2)",
        "mods": {"cd": 2}, "automatico": True,
    }],

    # ═════════════════════════════════════════════════════════════════════════
    # HABILIDADES RACIAIS & PODERES DE ORIGEM (T20 JdA)
    # ═════════════════════════════════════════════════════════════════════════
    "Empatia Selvagem": [{
        "id": "duplicada", "rotulo": "Recebeu Empatia Selvagem novamente (+2 Adestramento)",
        "mods": {"pericias": {"Adestramento": 2}},
    }],
    "Engenhoso": [{
        "id": "ferramenta", "rotulo": "Usando ferramenta necessária (+2 no teste de perícia)",
        "mods": {"pericias_todas": 2},
    }],
    "Rato das Ruas": [{
        "id": "recuperacao", "rotulo": "Recuperação mínima de PV/PM igual ao nível",
        "mods": {"texto": "Recuperação mínima = nível"}, "automatico": True, "vinculado_motor": True,
    }],
    "Tatuagem Mística": [{
        "id": "reduz_pm", "rotulo": "Magia da tatuagem aprendida novamente (–1 PM)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Amigo Especial": [{
        "id": "parceiro", "rotulo": "Parceiro animal (+2 na perícia escolhida)",
        "mods": {"texto": "+2 em perícia escolhida (exceto Luta/Pontaria)"}, "apenas_lembrete": True,
    }],
    "Desejo de Liberdade": [{
        "id": "agarrar", "rotulo": "Contra manobra agarrar e efeitos de movimento (+5)",
        "mods": {"pericias": {"Acrobacia": 5, "Atletismo": 5, "Luta": 5, "Reflexos": 5}},
    }],
    "Vendedor de Carcaças": [{
        "id": "extrair", "rotulo": "Extrair recursos de criaturas (1 min, +5 Sobrevivência)",
        "mods": {"pericias": {"Sobrevivência": 5}},
    }],
    "Esforçado": [{
        "id": "estendido", "rotulo": "Testes estendidos e perigos complexos (+2)",
        "mods": {"pericias_todas": 2},
    }],

    # ═════════════════════════════════════════════════════════════════════════
    # HABILIDADES & PODERES DE CLASSE (T20 JdA)
    # ═════════════════════════════════════════════════════════════════════════
    "Sangue dos Inimigos": [{
        "id": "acumulo", "rotulo": "Em fúria após crítico/abate (+1 ataque e dano, cumulativo)",
        "mods": {"ataque": 1, "dano": 1},
    }],
    "Golpe Mágico": [{
        "id": "acerto", "rotulo": "Sob Inspiração ao acertar corpo a corpo (+2 PM temp, máx nível/cena)",
        "mods": {"pm_temp": 2},
    }],
    "Ataque Acrobático": [{
        "id": "salto", "rotulo": "Após salto/pirueta no mesmo turno (+2 ataque e dano)",
        "mods": {"ataque": 2, "dano": 2},
    }],
    "Bravata Audaz": [{
        "id": "cumprida", "rotulo": "Bravata cumprida (+2 PM/nível de bucaneiro pela aventura)",
        "mods": {"texto": "Ativa condição bravata_audaz"}, "vinculado_motor": True,
    }],
    "Explorador": [{
        "id": "terreno", "rotulo": "No terreno predileto (+SAB Defesa, Acrobacia, Atletismo, Furtividade, Percepção, Sobrevivência)",
        "mods": {"texto": "Ativa condição terreno_explorador"}, "vinculado_motor": True,
    }],
    "Caminho do Explorador": [{
        "id": "rastrear", "rotulo": "No terreno predileto (+10 CD para rastreá-lo, ignora terreno difícil)",
        "mods": {"cd": 10},
    }],
    "Ambidestria": [{
        "id": "ativo", "rotulo": "Agredir com duas armas (–2 ataques até próximo turno)",
        "mods": {"ataque": -2}, "requer": "duas_armas",
    }],
    "Armadilha: Arataca": [{
        "id": "disparo", "rotulo": "Arataca (3 PM: 2d6 perfuração + agarrada, CD Sab)",
        "mods": {"texto": "2d6 perfuração"}, "custo_pm": 3, "rolagem": "2d6", "apenas_lembrete": True,
    }],
    "Armadilha: Espinhos": [{
        "id": "disparo", "rotulo": "Espinhos (3 PM: 6d6 perfuração, Reflexos CD Sab metade)",
        "mods": {"texto": "6d6 perfuração"}, "custo_pm": 3, "rolagem": "6d6", "apenas_lembrete": True,
    }],
    "Escudeiro": [{
        "id": "acao_extra", "rotulo": "Escudeiro (1 PM: ação de movimento extra — levantar, sacar ou trazer montaria)",
        "mods": {"texto": "+1 ação de movimento (1 PM); +1 dano e +1 Defesa com armadura já passivos"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Abençoar Arma": [{
        "id": "ativo", "rotulo": "Arma abençoada (3 PM: mágica, +1 passo, usa SAB ataque/dano)",
        "mods": {"passo_dano": 1, "texto": "Usa Sabedoria em ataque/dano e +1 passo"}, "custo_pm": 3,
    }],
    "Caminho dos Ermos": [{
        "id": "rastrear", "rotulo": "Em terrenos naturais (+10 CD para rastreá-lo, ignora terreno difícil)",
        "mods": {"cd": 10},
    }],
    "Aspecto do Inverno": [{
        "id": "frio", "rotulo": "Magias de dano de frio (+1 dano por dado)",
        "mods": {"dano_magia_frio_por_dado": 1, "texto": "+1 dano/dado em magias de frio (RD frio 5 passiva)"}, "automatico": True, "vinculado_motor": True,
    }],
    "Aspecto do Outono": [{
        "id": "ativo", "rotulo": "Aura de Outono (1 PM: inimigos em alcance curto sofrem –2 resistências)",
        "mods": {"texto": "–2 testes de resistência em inimigos (alcance curto)"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Aspecto da Primavera": [{
        "id": "reduz_pm", "rotulo": "Magias escolhidas (até Carisma): –1 PM",
        "mods": {"custo_pm_magias": -1},
    }],
    "Aspecto do Verão": [{
        "id": "chamas", "rotulo": "Arma em chamas (1 PM: +1d6 fogo, +1 PM temp ao acertar)",
        "mods": {"dano_dados": "1d6", "pm_temp": 1}, "custo_pm": 1,
    }],
    "Forma Selvagem": [{
        "id": "animal", "rotulo": "Em Forma Selvagem (3 PM: +10 Enganação para se passar por animal)",
        "mods": {"pericias": {"Enganação": 10}}, "custo_pm": 3,
    }],
    "Encontrar Fraqueza": [{
        "id": "ativo", "rotulo": "Fraqueza encontrada (2 PM: +2 ataque vs armadura/construto ou ignora RD objeto)",
        "mods": {"ataque": 2}, "custo_pm": 2,
    }],
    "Homúnculo": [{
        "id": "guardiao", "rotulo": "Perder 1d6 PV: Homúnculo também vira guardião iniciante (+2 Defesa)",
        "mods": {"defesa": 2}, "rolagem": "1d6",
    }],
    "Invenção Potente": [{
        "id": "ativo", "rotulo": "Item/engenhoca fabricado por você (1 PM: +2 CD)",
        "mods": {"cd": 2}, "custo_pm": 1,
    }],
    "Confiança dos Ringues": [{
        "id": "esquiva", "rotulo": "Inimigo errou ataque corpo a corpo (+2 PM temp, máx nível/cena)",
        "mods": {"pm_temp": 2},
    }],
    "Golpe Imprudente": [{
        "id": "ativo", "rotulo": "Golpe Imprudente (+1 dado de dano desarmado, –5 Defesa)",
        "mods": {"defesa": -5, "texto": "+1 dado de dano no Golpe Relâmpago"},
    }],
    "Lutador de Chão": [{
        "id": "manobra", "rotulo": "Agarrar e derrubar (+2 Luta; 1 PM derrubar livre)",
        "mods": {"pericias": {"Luta": 2}},
    }],
    "Língua dos Becos": [{
        "id": "for_car", "rotulo": "Língua dos Becos (1 PM: Força em perícias de Carisma)",
        "mods": {"pericia_atributo_opcao": {"_attr_car": "for"}}, "custo_pm": 1,
    }],
    "Sarado": [{
        "id": "diplomacia_for", "rotulo": "Diplomacia c/ alvo atraído por físicos definidos (Força)",
        "mods": {"pericia_atributo_opcao": {"Diplomacia": "for"}},
    }],
    "Cura pelas Mãos": [{
        "id": "curar", "rotulo": "Cura pelas Mãos (1 PM: 1d8+1 PV de luz; +1 PM/+1d8+1 a cada 4 nv)",
        "mods": {"texto": "Cura 1d8+1 PV (ou dano em mortos-vivos)"}, "custo_pm": 1, "rolagem": "1d8+1", "apenas_lembrete": True,
    }],
    "Julgamento Divino: Coragem": [{
        "id": "ativo", "rotulo": "Coragem (2 PM: imune a medo, +2 ataque vs maior ND)",
        "mods": {"ataque": 2}, "custo_pm": 2,
    }],
    "Julgamento Divino: Salvação": [{
        "id": "ativo", "rotulo": "Salvação (2 PM: recupera 5 PV ao acertar corpo a corpo no alvo)",
        "mods": {"texto": "+5 PV por acerto corpo a corpo"}, "custo_pm": 2, "apenas_lembrete": True,
    }],
    "Virtude Paladinesca: Castidade": [{
        "id": "blefe", "rotulo": "Perceber blefes (+5 Intuição)",
        "mods": {"pericias": {"Intuição": 5}},
    }],

    # ═════════════════════════════════════════════════════════════════════════
    # PODERES CONCEDIDOS (T20 JdA)
    # ═════════════════════════════════════════════════════════════════════════
    "Apostar com o Trapaceiro": [{
        "id": "aposta", "rotulo": "Apostar com Hyninn (1 PM: você e mestre rolam 1d20)",
        "mods": {"texto": "Escolha entre seu 1d20 ou o oculto do mestre"}, "custo_pm": 1, "rolagem": "1d20", "apenas_lembrete": True,
    }],
    "Aura Restauradora": [{
        "id": "cura", "rotulo": "Efeitos de cura em 9m (+1 PV por dado)",
        "mods": {"cura_por_dado": 1, "texto": "+1 PV por dado em curas (raio 9m)"}, "automatico": True, "vinculado_motor": True,
    }],
    "Carícia Sombria": [{
        "id": "toque", "rotulo": "Carícia Sombria (1 PM: 2d6 trevas, Fort CD Sab metade, cura metade)",
        "mods": {"texto": "2d6 trevas e recupera metade em PV"}, "custo_pm": 1, "rolagem": "2d6", "apenas_lembrete": True,
    }],
    "Conjurar Arma": [{
        "id": "ativo", "rotulo": "Arma conjurada (1 PM: +1 ataque e dano, mágica, cena)",
        "mods": {"ataque": 1, "dano": 1}, "custo_pm": 1,
    }],
    "Curandeira Perfeita": [
        {"id": "maleta", "rotulo": "Com maleta de medicamentos (+2 Cura)", "mods": {"pericias": {"Cura": 2}}},
        {"id": "maleta_apr", "rotulo": "Com maleta aprimorada (+5 Cura)", "mods": {"pericias": {"Cura": 5}}},
    ],
    "Dom da Verdade": [{
        "id": "ativo", "rotulo": "Dom da Verdade (2 PM: +5 Intuição e Percepção vs Enganação/Furtividade)",
        "mods": {"pericias": {"Intuição": 5, "Percepção": 5}}, "custo_pm": 2,
    }],
    "Espada Justiceira": [{
        "id": "ativo", "rotulo": "Espada Justiceira (1 PM: +1 passo de dano em arma corpo a corpo de corte, cena)",
        "mods": {"passo_dano": 1, "_filtro_arma": "cac_corte"}, "custo_pm": 1,
    }],
    "Espada Solar": [{
        "id": "ativo", "rotulo": "Espada Solar (1 PM: arma de corte causa +1d6 fogo até fim da cena)",
        "mods": {"dano_dados": "1d6", "_filtro_arma": "cac_corte"}, "custo_pm": 1,
    }],
    "Êxtase da Loucura": [{
        "id": "falha", "rotulo": "Inimigo falhou em Vontade contra magia (+1 PM temp, máx SAB/cena)",
        "mods": {"pm_temp": 1},
    }],
    "Forma de Macaco": [{
        "id": "ativo", "rotulo": "Forma de Macaco (2 PM: +5 Furtividade, escalada 9m, –5 manobras)",
        "mods": {"pericias": {"Furtividade": 5}}, "custo_pm": 2,
    }],
    "Fúria Divina": [{
        "id": "ativo", "rotulo": "Fúria Divina (2 PM: +2 ataque e dano corpo a corpo pela cena)",
        "mods": {"ataque_cac": 2, "dano": 2, "_filtro_arma": "cac"}, "custo_pm": 2,
    }],
    "Inimigo de Tenebra": [{
        "id": "morto_vivo", "rotulo": "Contra mortos-vivos (+1d6 dano)",
        "mods": {"dano_dados": "1d6"},
    }],
    "Mestre dos Mares": [{
        "id": "reduz_pm", "rotulo": "Acalmar Animal aprendido novamente (–1 PM)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Percepção Temporal": [{
        "id": "ativo", "rotulo": "Percepção Temporal (3 PM: +Sabedoria, mín 0 / máx nível, em ataques, Defesa e Reflexos)",
        "mods": {
            "ataque": 1, "defesa": 1, "pericias": {"Reflexos": 1},
            "_escala_attr": {"_all": {"attr": "sab", "min": 0, "limite_nivel": True}},
        }, "custo_pm": 3,
    }],
    "Pesquisa Abençoada": [
        {"id": "biblioteca", "rotulo": "Pesquisa em coleção/biblioteca pequena (+2)", "mods": {"pericias_todas": 2}},
        {"id": "templo", "rotulo": "Pesquisa em templo/universidade (+5)", "mods": {"pericias_todas": 5}},
    ],
    "Poder Oculto": [{
        "id": "ativo", "rotulo": "Poder Oculto (2 PM: 1d6 define +2 For, Des ou Con pela cena)",
        "mods": {"texto": "1–2 For, 3–4 Des, 5–6 Con (+2)"}, "custo_pm": 2, "rolagem": "1d6", "apenas_lembrete": True,
    }],
    "Presas Primordiais": [{
        "id": "mordida", "rotulo": "Mordida primordial (1 PM: 1d6 perfuração x2, ou +2 passos se já tiver mordida)",
        "mods": {"texto": "Arma natural mordida 1d6 (+2 passos se já tiver mordida)"}, "custo_pm": 1, "rolagem": "1d6", "vinculado_motor": True,
    }],
    "Presas Venenosas": [{
        "id": "veneno", "rotulo": "Arma envenenada (1 PM: próximo acerto causa perda de 1d12 PV)",
        "mods": {"dano_dados": "1d12", "_filtro_arma": "cac"}, "custo_pm": 1,
    }],
    "Rejeição Divina": [{
        "id": "magia_divina", "rotulo": "Resistência a magia divina (+5)",
        "mods": {"resistencias": 5},
    }],
    "Sangue de Ferro": [{
        "id": "ativo", "rotulo": "Sangue de Ferro (3 PM: +2 dano e RD 5 pela cena)",
        "mods": {"dano": 2, "rd": 5}, "custo_pm": 3,
    }],
    "Sangue Ofídico": [{
        "id": "cd", "rotulo": "CD de venenos (+2; +5 Fortitude vs veneno passivo)",
        "mods": {"cd": 2}, "automatico": True,
    }],
    "Servos do Dragão": [{
        "id": "invocar", "rotulo": "Invocar 2d4+1 kobolds capangas (2 PM, cena)",
        "mods": {"texto": "Invoca 2d4+1 kobolds"}, "custo_pm": 2, "rolagem": "2d4+1", "apenas_lembrete": True,
    }],
    "Sopro do Mar": [{
        "id": "sopro", "rotulo": "Sopro do Mar (1 PM: cone 6m, 2d6 frio, Ref CD Sab metade)",
        "mods": {"texto": "2d6 frio em cone 6m"}, "custo_pm": 1, "rolagem": "2d6", "apenas_lembrete": True,
    }],
    "Sorte dos Loucos": [{
        "id": "rerrolar", "rotulo": "Rerrolar teste (1 PM; se falhar perde 1d6 PM)",
        "mods": {"texto": "Falha perde 1d6 PM"}, "custo_pm": 1, "rolagem": "1d6", "apenas_lembrete": True,
    }],
    "Tropas Duyshidakk": [{
        "id": "invocar", "rotulo": "Invocar 1d4+1 goblinoides capangas (2 PM, cena)",
        "mods": {"texto": "Invoca 1d4+1 goblinoides"}, "custo_pm": 2, "rolagem": "1d4+1", "apenas_lembrete": True,
    }],
    "Urro Divino": [{
        "id": "ativo", "rotulo": "Urro Divino (1 PM: soma Constituição ao dano, mín +1)",
        "mods": {"dano": 1, "_escala_attr": {"dano": {"attr": "con", "min": 1}}}, "custo_pm": 1,
    }],
    "Voz da Natureza": [{
        "id": "reduz_pm", "rotulo": "Acalmar Animal aprendido novamente (–1 PM)",
        "mods": {"custo_pm_magias": -1},
    }],

    # ═════════════════════════════════════════════════════════════════════════
    # PODERES DA TORMENTA (T20 JdA) — com escalonamento automático por nº de poderes
    # ═════════════════════════════════════════════════════════════════════════
    "Anatomia Insana": [{
        "id": "ignorar", "rotulo": "Chance de ignorar crítico/furtivo (25% +25%/2 outros poderes Tormenta)",
        "mods": {"texto": "1 em 1d4 (escala com poderes da Tormenta)"}, "rolagem": "1d4", "apenas_lembrete": True,
    }],
    "Armamento Aberrante": [{
        "id": "arma", "rotulo": "Arma orgânica (1 PM: proficiente, +1 passo/2 outros poderes Tormenta)",
        "mods": {"texto": "Arma orgânica pela cena"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Asas Insetoides": [{
        "id": "voo", "rotulo": "Voo insetoide (1 PM: voo 9m +1,5m/outro poder Tormenta)",
        "mods": {"texto": "Deslocamento de voo 9m (+1,5m/poder)"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Corpo Aberrante": [{
        "id": "desarmado", "rotulo": "Dano desarmado (+1 passo, +1 a cada 4 outros poderes Tormenta)",
        "mods": {"texto": "+1 passo dano desarmado"}, "automatico": True, "vinculado_motor": True,
    }],
    "Cuspir Enxame": [{
        "id": "enxame", "rotulo": "Enxame rubro (2 PM: 2d6 ácido/turno; +1 PM/+1d6 por 2 outros poderes)",
        "mods": {"texto": "2d6 ácido sustentado"}, "custo_pm": 2, "rolagem": "2d6", "apenas_lembrete": True,
    }],
    "Dentes Afiados": [{
        "id": "mordida", "rotulo": "Mordida (1d4 corte, x2; 1 PM ataque extra ao agredir)",
        "mods": {"texto": "Mordida 1d4 corte"}, "custo_pm": 1, "rolagem": "1d4", "vinculado_motor": True,
    }],
    "Desprezar a Realidade": [{
        "id": "ativo", "rotulo": "Desprezar a Realidade (2 PM: 20%+5%/2 poderes chance falha, ignora terreno difícil)",
        "mods": {"texto": "Chance de falha 20% (máx 50%)"}, "custo_pm": 2, "apenas_lembrete": True,
    }],
    "Empunhadura Rubra": [{
        "id": "ativo", "rotulo": "Empunhadura Rubra (1 PM: +1 Luta, escala com Tormenta)",
        "mods": {"pericias": {"Luta": 1}, "_escala_tormenta": True}, "custo_pm": 1,
    }],
    "Fome de Mana": [{
        "id": "passar", "rotulo": "Passou em resistência vs magia (+1 PM temp, máx poderes Tormenta/cena)",
        "mods": {"pm_temp": 1},
    }],
    "Larva Explosiva": [{
        "id": "explodir", "rotulo": "Alvo da mordida zerou PV (4d4 ácido adjacentes, +2d4/2 poderes)",
        "mods": {"texto": "Explosão 4d4 ácido"}, "rolagem": "4d4", "apenas_lembrete": True,
    }],
    "Legião Aberrante": [{
        "id": "alvo_unico", "rotulo": "Contra manobras e resistências de alvo único (+1, escala com Tormenta)",
        "mods": {"resistencias": 1, "pericias": {"Luta": 1}, "_escala_tormenta": True},
    }],
    "Membros Estendidos": [{
        "id": "alcance", "rotulo": "Alcance natural corpo a corpo (+1,5m +1,5m/4 outros poderes)",
        "mods": {"texto": "+1,5m alcance corpo a corpo"}, "automatico": True, "apenas_lembrete": True,
    }],
    "Membros Extras": [{
        "id": "ativo", "rotulo": "Patas insetoides (2 PM: 2 ataques 1d4 corte ou armas leves –2)",
        "mods": {"ataque": -2}, "custo_pm": 2, "rolagem": "1d4",
    }],
    "Mente Aberrante": [{
        "id": "mental", "rotulo": "Contra efeitos mentais (+1 Vontade, agressor sofre 1d6 psíquico; escala)",
        "mods": {"pericias": {"Vontade": 1}, "_escala_tormenta": True}, "rolagem": "1d6",
    }],
    "Visco Rubro": [{
        "id": "ativo", "rotulo": "Visco Rubro (1 PM: +1 dano corpo a corpo pela cena, escala com Tormenta)",
        "mods": {"dano": 1, "_escala_tormenta": True, "_filtro_arma": "cac"}, "custo_pm": 1,
    }],
    "Lobo Solitário": [{
        "id": "sem_aliados", "rotulo": "Sem aliados em alcance curto (+1 Defesa e perícias)",
        "mods": {"defesa": 1, "pericias_todas": 1},
    }],
    "Desejos": [{
        "id": "pedido", "rotulo": "Magia pedida por alguém desde seu último turno (−1 PM)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Asas de Borboleta": [{
        "id": "voo", "rotulo": "Voando (1 PM: deslocamento de voo 12m)",
        "mods": {"deslocamento": 3}, "custo_pm": 1,
    }],

    # ─── Fase 2: Ameaças de Arton ─────────────────────────────────────────────
    "Abraço Gélido": [{
        "id": "agarrar_frio", "rotulo": "Agarrando ou ataque desarmado/natural (+2 Luta agarrar, +2 dano frio)",
        "mods": {"pericias": {"Luta": 2}, "dano": 2},
    }],
    "Asas Desorientadoras": [{
        "id": "fintar", "rotulo": "Sem voar (+5 Enganação para fintar se já tiver Finta Aprimorada)",
        "mods": {"pericias": {"Enganação": 5}},
    }],
    "Constritor": [{
        "id": "agarrando", "rotulo": "Agarrando (+2 Luta para agarrar e +2 dano contra alvo agarrado)",
        "mods": {"pericias": {"Luta": 2}, "dano": 2},
    }],
    "Cria das Águas": [{
        "id": "submerso", "rotulo": "Dentro d'água (+2 Defesa, Furtividade e Sobrevivência; percepção às cegas)",
        "mods": {"defesa": 2, "pericias": {"Furtividade": 2, "Sobrevivência": 2}},
    }],
    "Destemor": [{
        "id": "vs_maior", "rotulo": "Contra criatura maior (+2 dano e +2 resistências)",
        "mods": {"dano": 2, "resistencias": 2},
    }],
    "Feroz": [{
        "id": "ferido", "rotulo": "Sofreu dano de inimigo (+2 dano extra corpo a corpo/arremesso, total +4)",
        "mods": {"dano": 2},
    }],
    "Ginete Natural": [{
        "id": "carregando", "rotulo": "Carregando cavaleiro (−2 em todos os testes)",
        "mods": {"pericias_todas": -2},
    }],
    "Habitante das Cavernas": [{
        "id": "subterraneo", "rotulo": "No subterrâneo (+2 Percepção e Sobrevivência)",
        "mods": {"pericias": {"Percepção": 2, "Sobrevivência": 2}},
    }],
    "…Maior a Porrada!": [{
        "id": "ativo", "rotulo": "Acerto corpo a corpo (1 PM: +1d8 de dano do mesmo tipo)",
        "mods": {"dano_dados": "1d8"}, "custo_pm": 1,
    }],
    "Oportunista": [{
        "id": "alvo_ferido", "rotulo": "Contra alvo que sofreu dano de outro aliado (+2 dano)",
        "mods": {"dano": 2},
    }],
    "Rendição": [{
        "id": "inimigo_rendeu", "rotulo": "Inimigo se rendeu (+1d4 PM temporários cumulativos)",
        "mods": {"pm_temp": "1d4", "texto": "1d4 PM temporários cumulativos"}, "rolagem": "1d4",
    }],
    "Rugido Imponente": [{
        "id": "ativo", "rotulo": "Rugido Imponente (1 PM: inimigos em alcance curto sofrem –2 dano por 1 rodada)",
        "mods": {"texto": "Inimigos em alcance curto sofrem –2 dano (1 rodada, Medo)"}, "custo_pm": 1, "apenas_lembrete": True,
    }],
    "Saltador": [{
        "id": "saltar", "rotulo": "Saltando (+10 Atletismo para saltar)",
        "mods": {"pericias": {"Atletismo": 10}},
    }],
    "Táticas de Matilha": [{
        "id": "flanqueando", "rotulo": "Flanqueando oponente (+2 dano e +2 margem de ameaça)",
        "mods": {"dano": 2, "margem_ameaca": 2},
    }],

    # ─── Fase 3: Atlas de Arton (Origens Regionais) ───────────────────────────
    "Origem Regional: Competidor do Circuito": [{
        "id": "abate_torcida", "rotulo": "Sob Torcida, zerou inimigo corpo a corpo (+1 PM)",
        "mods": {"pm_temp": 1, "texto": "Recupera 1 PM ao reduzir inimigo a 0 PV corpo a corpo sob Torcida"},
    }],
    "Origem Regional: Iniciado dos Caça-Monstros": [{
        "id": "nao_humanoide", "rotulo": "Acerto em não-humanoide (1 PM: +1d8 de dano)",
        "mods": {"dano_dados": "1d8"}, "custo_pm": 1,
    }],
    "Origem Regional: Amoque Púrpura": [{
        "id": "furia", "rotulo": "Sob Fúria, Fúria Divina ou Poder Oculto (+2 dano)",
        "mods": {"dano": 2},
    }],
    "Origem Regional: Aprendiz de Dragoeiro": [
        {"id": "vs_maior", "rotulo": "Contra criatura maior (+2 Defesa)", "mods": {"defesa": 2}},
        {"id": "pos_reflexos", "rotulo": "Passou em Reflexos contra a fonte (+1d8 dano na cena)", "mods": {"dano_dados": "1d8"}},
    ],
    "Origem Regional: Desertor da Supremacia": [{
        "id": "bastarda_escudo", "rotulo": "Empunhando espada bastarda e escudo pesado (+2 ataque)",
        "mods": {"ataque": 2}, "requer": "escudo",
    }],
    "Origem Regional: Legionário": [{
        "id": "gladio_escudo", "rotulo": "Empunhando gládio e escudo pesado (+1 margem de ameaça e +1 Defesa)",
        "mods": {"margem_ameaca": 1, "defesa": 1}, "requer": "escudo",
    }],
    "Origem Regional: Selvagem Sanguinário": [{
        "id": "sem_pesada", "rotulo": "Sem armadura pesada (+1 dano com armas e RD 1)",
        "mods": {"dano": 1, "rd": 1}, "automatico": True, "requer": "sem_armadura_pesada",
    }],
    "Origem Regional: Irmão sem Esporas": [{
        "id": "parceiro", "rotulo": "Irmão cavalo (parceiro iniciante: +1 ataque)",
        "mods": {"ataque": 1}, "automatico": True,
    }],
    "Origem Regional: Nobre Zakharoviano": [{
        "id": "arma_posse", "rotulo": "De posse da arma superior (+2 PM por patamar)",
        "mods": {"pm_por_patamar": 2},
    }],
    "Origem Regional: Tamalu": [
        {"id": "tat_defesa", "rotulo": "Tatuagem Mística (+1 Defesa)", "mods": {"defesa": 1}},
        {"id": "tat_magia", "rotulo": "Tatuagem Mística (+2 resistência a magia)", "mods": {"resistencias": 2}},
    ],
    "Origem Regional: Escudeiro Solitário": [{
        "id": "disfarce", "rotulo": "Disfarce de cavaleiro da Luz (+10 Enganação)",
        "mods": {"pericias": {"Enganação": 10}},
    }],
    "Origem Regional: Bandoleiro da Fortaleza": [{
        "id": "vs_medo", "rotulo": "Contra medo (+5 Vontade)",
        "mods": {"pericias": {"Vontade": 5}},
    }],
    "Origem Regional: Prisioneiro das Catacumbas": [{
        "id": "armadilhas", "rotulo": "Contra armadilhas e efeitos de movimento (+5 Reflexos)",
        "mods": {"pericias": {"Reflexos": 5}},
    }],
    "Origem Regional: Procurado: Vivo ou Morto": [{
        "id": "reconhecido", "rotulo": "Contra quem o reconheça (+5 Intimidação, −5 Diplomacia)",
        "mods": {"pericias": {"Intimidação": 5, "Diplomacia": -5}},
    }],
    "Origem Regional: Andarilho Ubaneri": [{
        "id": "escudo_extra", "rotulo": "Já tinha proficiência com escudos (+1 Defesa com escudo)",
        "mods": {"defesa": 1}, "requer": "escudo",
    }],
    "Origem Regional: Guardião Glacial": [{
        "id": "prof_extra", "rotulo": "Já tinha proficiência em arco longo / machado de batalha (+2 dano)",
        "mods": {"dano": 2},
    }],
    "Origem Regional: Nitamuraniano": [{
        "id": "prof_extra", "rotulo": "Já tinha proficiência em katana / arco longo (+2 dano)",
        "mods": {"dano": 2},
    }],
    "Origem Regional: Querido Filho": [{
        "id": "visao_extra", "rotulo": "Já tinha visão no escuro (+2 Percepção)",
        "mods": {"pericias": {"Percepção": 2}},
    }],
    "Origem Regional: Barão Arruinado": [{
        "id": "pos_falha", "rotulo": "Após falhar em perícia com consequência negativa (+2 perícias na cena)",
        "mods": {"pericias_todas": 2},
    }],
    "Origem Regional: Agricultor Sambur": [{
        "id": "bencao", "rotulo": "1×/cena (1 PM: +1d6 em um teste de perícia)",
        "mods": {"texto": "+1d6 em um teste de perícia (1 PM, 1x/cena)"}, "custo_pm": 1, "rolagem": "1d6", "apenas_lembrete": True,
    }],

    # Bestiário de Arton (Raças e Poderes)
    "Herança Gélida": [{
        "id": "frio",
        "rotulo": "Herança Gélida (+1d4 pontos de dano de frio)",
        "mods": {"dano_dados": "1d4", "texto": "+1d4 pontos de dano de frio"},
        "automatico": True,
    }],
    "Corpulento": [{
        "id": "carregando_cavaleiro",
        "rotulo": "Carregando cavaleiro (–2 em testes; condição ruim p/ magias)",
        "mods": {"ataque": -2, "pericias_todas": -2, "texto": "Condição ruim para lançar magias"},
    }],
    "Calor Natural": [{
        "id": "calor_fogo",
        "rotulo": "Calor Natural (+1d6 pontos de dano de fogo na cena)",
        "mods": {"dano_dados": "1d6"},
        "custo_pm": 2,
    }],
    "Fraqueza Glacial": [{
        "id": "contra_frio",
        "rotulo": "Contra efeito de frio (–5 em testes; +1 dano/dado de frio)",
        "mods": {"pericias_todas": -5, "texto": "+1 ponto de dano adicional por dado de frio"},
    }],
    "Perda da Humanidade": [
        {
            "id": "chamado_trevas",
            "rotulo": "Sem repouso na terra (–1 em perícias por bênção vampírica)",
            "mods": {"texto": "–1 em perícias por bênção vampírica (aplicado pelo motor)"},
            "vinculado_motor": True,
        },
        {
            "id": "sensibilidade_sol",
            "rotulo": "Sob luz solar direta (ofuscado; perde 1d6 PV/bênção por rodada)",
            "mods": {"texto": "Fica ofuscado e perde 1d6 PV por bênção vampírica por rodada"},
            "vinculado_motor": True,
        },
    ],
    "Drenar Sangue": [{
        "id": "drenar",
        "rotulo": "Drenar Sangue (ação padrão em alvo agarrado: 2d6 perfuração/patamar)",
        "mods": {"texto": "Causa 2d6 perfuração por patamar e recupera PV = dano (não conta como refeição)"},
        "rolagem": "2d6",
        "apenas_lembrete": True,
    }],
    "Forma de Lobo": [{
        "id": "forma_lobo",
        "rotulo": "Forma de Lobo (+3m deslocamento, Médio, mordida 1d6 ou +1 passo)",
        "mods": {"deslocamento": 3, "texto": "Tamanho Médio e mordida 1d6 (ou +1 passo se já possuir)"},
        "custo_pm": 3,
        "vinculado_motor": True,
    }],
    "Forma de Morcego": [{
        "id": "forma_morcego",
        "rotulo": "Forma de Morcego (Minúsculo, desl. 3m, voo 12m, sem arma natural)",
        "mods": {"texto": "Tamanho Minúsculo, desl. 3m, voo 12m; termina ao atacar, lançar magia ou sofrer dano"},
        "custo_pm": 3,
        "vinculado_motor": True,
    }],
    "Alma da Fornalha": [{
        "id": "fogo_aprimorado",
        "rotulo": "Calor Natural Aprimorado (+1d6 fogo adicional, total +2d6)",
        "mods": {"dano_dados": "1d6", "texto": "Imunidade a fogo; total +2d6 fogo com Calor Natural"},
        "custo_pm": 2,
    }],

}

# ─────────────────────────────────────────────────────────────────────────────
# Números puramente descritivos (isenção de penalidade, regras de conjuração,
# tempo/limites narrativos) — todos conferidos manualmente na Fase 1 (T20 JdA).
# ─────────────────────────────────────────────────────────────────────────────
NARRATIVOS: Dict[str, str] = {
    # Isenções de penalidade (não somam bônus na ficha; anulam penalidade situacional da mesa)
    "Disparo Preciso": "Ignora penalidade de -5 ao atirar em combate corpo a corpo.",
    "Ataque Piedoso": "Ignora penalidade de -5 para causar dano não letal.",
    "Pão e Circo": "Ignora penalidade de -5 para causar dano não letal.",
    "Água no Feijão": "Ignora penalidade de -5 para cozinhar para 5 pessoas.",
    "Gororoba": "Ignora penalidade de -5 para fabricar prato especial adicional.",
    # Habilidades cujo efeito numérico principal já é aplicado por outro campo/motor
    "Dom Artístico": "Bônus +2 Atuação já aplicado via bonus_pericia; dobro de tibares é econômico.",
    "Esse Cheiro...": "Bônus +2 Fortitude já aplicado via bonus_pericia; detecção é qualitativa.",
    "Escavador": "Proficiência e +1 dano com picaretas já aplicados via proficiencia_add e bonus_dano_arma.",
    "Manutenção Eficiente": "Limite +3 engenhocas já aplicado em calcular_inventor; peso 0,5 é de inventário.",
    "Virtude Paladinesca: Temperança": "Bônus de PM das virtudes já calculado em calcular_paladino; consumo 1/2 dose é narrativo.",
    # Regras de progressão/conjuração já tratadas pelo motor de magias/classes
    "Magias (Bardo)": "Círculos, escolas e limite de magias já calculados por regras/magias.py.",
    "Magias (Clérigo)": "Círculos e limite de magias já calculados por regras/magias.py.",
    "Magias (Druida)": "Círculos, escolas e limite de magias já calculados por regras/magias.py.",
    "Golpe Pessoal": "Construtor de técnica customizada; custos listados são tabela de montagem.",
    "Ladrão Arcano": "Regra situacional de roubo de magia (1 PM/círculo até 4º) — não altera atributos fixos.",
    "Arma Improvisada": "Armas improvisadas contam como ataque desarmado +1 passo; busca é CD 20 narrativo.",
    "Espírito Inquebrável": "Em fúria, morre apenas com PV negativo = metade do PV máximo (regra de estado).",
    # Narrativos/especiais de poderes concedidos
    "Dom da Imortalidade": "Ressurreição automática após 3d6 dias ao morrer (regra narrativa).",
    "Dom da Ressurreição": "Ressuscita morto há menos de 1 ano com 1 PV/0 PM (regra narrativa).",
    "Voz dos Monstros": "Comunicação com monstros (Int -4 ou menor é critério qualitativo).",
    # Fase 2: Ameaças de Arton (regras de exceção/narrativas)
    "Ligação Natural": "Ligação mental com criatura inteligente (Int -3 ou mais é critério qualitativo).",
    "Mãos Rudimentares": "Itens precisam ser mágicos ou adaptados (+50% preço, 1 dia — regra econômica).",
    # Bestiário de Arton
    "Cura Acelerada": "Ativação de turno: 1 PM no início do turno para recuperar 5 PV (10 PV a partir do 11º nível).",
}

# Mescla módulos de suplementos (Fase 4+)
from .dados_situacionais_deuses import NARRATIVOS_DEUSES, SITUACIONAIS_DEUSES  # noqa: E402
from .dados_situacionais_herois import NARRATIVOS_HEROIS, SITUACIONAIS_HEROIS  # noqa: E402

SITUACIONAIS.update(SITUACIONAIS_HEROIS)
SITUACIONAIS.update(SITUACIONAIS_DEUSES)
NARRATIVOS.update(NARRATIVOS_HEROIS)
NARRATIVOS.update(NARRATIVOS_DEUSES)

