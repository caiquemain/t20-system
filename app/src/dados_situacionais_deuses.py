# -*- coding: utf-8 -*-
"""Modificadores Situacionais e Narrativos — Fase 5: Deuses de Arton.

Cobre habilidades de Frade, Poderes Concedidos de Deuses de Arton e Sacrários
com modificadores mecânicos reais (defesa, ataque, dano, dano_dados, passo_dano,
pericias, pericias_todas, resistencias, rd, cd, cd_magias, custo_pm_magias,
deslocamento, pv_temp, pm_temp).
"""
from __future__ import annotations

from typing import Any, Dict, List

SITUACIONAIS_DEUSES: Dict[str, List[Dict[str, Any]]] = {
    # ─── Frade (Deuses de Arton) ──────────────────────────────────────────────
    "Erudição": [{
        "id": "pm", "rotulo": "Erudição (1 PM: +2 em teste de perícia, até Int PM)",
        "mods": {"pericias_todas": 2}, "custo_pm": 1,
    }],
    "Versiculário": [{
        "id": "preparada", "rotulo": "Magia preparada no versiculário (−1 PM para aprimoramentos)",
        "mods": {"custo_pm_magias": -1},
    }],
    "Estudante Diligente": [{
        "id": "ativo", "rotulo": "Estudante Diligente (−2 PM pelo dia; usa 1 perícia como treinado)",
        "mods": {"pm_temp": -2},
    }],
    "Fé e Razão": [{
        "id": "pm", "rotulo": "Fé e Razão (1 PM: +1 CD em habilidade de frade, até Int PM)",
        "mods": {"cd": 1, "cd_magias": 1}, "custo_pm": 1,
    }],
    "Sacrário da Erudição": [{
        "id": "ativo", "rotulo": "Sacrário da Erudição (3 PM: −1 PM em aprimoramentos de pergaminhos)",
        "mods": {"custo_pm_magias": -1}, "custo_pm": 3,
    }],
    "Sacrário da Resiliência": [{
        "id": "ativo", "rotulo": "Sacrário da Resiliência (3 PM: +2 Defesa e +2 resistências na área)",
        "mods": {"defesa": 2, "resistencias": 2}, "custo_pm": 3,
    }],

    # ─── Poderes Concedidos (Deuses de Arton) ─────────────────────────────────
    "Convicção Ambiciosa": [{
        "id": "desvantagem", "rotulo": "Em desvantagem (+2 em todas as perícias pela cena)",
        "mods": {"pericias_todas": 2},
    }],
    "Curar o Espírito": [{
        "id": "curar", "rotulo": "Curar o Espírito (Car CD 10: alvo tocado recupera 1d4+1 PM)",
        "mods": {"pm_temp": 3}, "rolagem": "1d4+1",
    }],
    "Ferramentas da Guerra": [{
        "id": "consagradas", "rotulo": "Itens preparados (armas +2 dano, armaduras/escudos RD 2 por 1 dia)",
        "mods": {"dano": 2, "rd": 2},
    }],
    "Júbilo na Dor": [{
        "id": "ativo", "rotulo": "Causou ou sofreu dano (+1 RD cumulativa, máx. Sab)",
        "mods": {"rd": 1},
    }],
    "Mediador da Tempestade": [{
        "id": "lefeu", "rotulo": "Com lefeu inteligentes (+5 Diplomacia e Intuição)",
        "mods": {"pericias": {"Diplomacia": 5, "Intuição": 5}},
    }],
    "O Dobro ou Nada": [{
        "id": "ativo", "rotulo": "Paga dobro de PM em habilidade (+5 CD)",
        "mods": {"cd": 5},
    }],
    "Temor Arcano": [{
        "id": "medo", "rotulo": "Inimigo sob medo falhou em TR contra sua magia (+1 PM temp)",
        "mods": {"pm_temp": 1},
    }],
    "Ushultt": [{
        "id": "perto", "rotulo": "Em alcance curto do aliado ushultt (+2 ataque)",
        "mods": {"ataque": 2},
    }],

    # ─── Poderes Concedidos Ativáveis com Bônus Numéricos Reais ───────────────
    "Adaga Noturna": [{
        "id": "ativo", "rotulo": "Adaga Noturna (1 PM: +1d6 dano de frio em arma de perfuração)",
        "mods": {"dano_dados": "1d6"}, "custo_pm": 1,
    }],
    "Barreira de Coral": [{
        "id": "ativo", "rotulo": "Barreira de Coral (3 PM: +5 Defesa pela cena)",
        "mods": {"defesa": 5}, "custo_pm": 3,
    }],
    "Cancioneiro da Esperança": [{
        "id": "ativo", "rotulo": "Cancioneiro da Esperança (2 PM: +2 perícias e +3m deslocamento)",
        "mods": {"pericias_todas": 2, "deslocamento": 3}, "custo_pm": 2,
    }],
    "Espírito Animal": [{
        "id": "ativo", "rotulo": "Espírito Animal (2 PM: +10 PV temporários, não pode ser flanqueado)",
        "mods": {"pv_temp": 10}, "custo_pm": 2,
    }],
    "Exaltar Honra": [{
        "id": "ativo", "rotulo": "Exaltar Honra (2 PM: +5 Diplomacia e Nobreza na aura 9m)",
        "mods": {"pericias": {"Diplomacia": 5, "Nobreza": 5}}, "custo_pm": 2,
    }],
    "Imolação Sagrada": [{
        "id": "ativo", "rotulo": "Imolação Sagrada (1 PM: ataques corpo a corpo causam +1d6 fogo)",
        "mods": {"dano_dados": "1d6"}, "custo_pm": 1,
    }],
    "O Sol que nos Aquece": [{
        "id": "ativo", "rotulo": "O Sol que nos Aquece (2 PM: habilidades de fogo/luz/plantas custam −1 PM)",
        "mods": {"custo_pm_magias": -1}, "custo_pm": 2,
    }],
    "Pilar de Heredrimm": [{
        "id": "ativo", "rotulo": "Pilar de Heredrimm (2 PM: +2 Defesa e RD 5 pela cena)",
        "mods": {"defesa": 2, "rd": 5}, "custo_pm": 2,
    }],
    "Quebrar Encanto": [{
        "id": "quebrar", "rotulo": "Quebrar (+2 ataque para quebrar)",
        "mods": {"ataque": 2},
    }],
    "Saque Celestial": [{
        "id": "ativo", "rotulo": "Saque Celestial (1 PM: +2 ataque e +2 passos de dano corpo a corpo no turno)",
        "mods": {"ataque_cac": 2, "passo_dano": 2}, "custo_pm": 1,
    }],
    "Toque de Não Vida": [{
        "id": "ativo", "rotulo": "Toque de Não Vida (2 PM: +2d12 PV temporários e camuflagem leve)",
        "mods": {"pv_temp": 13}, "custo_pm": 2, "rolagem": "2d12",
    }],
}

NARRATIVOS_DEUSES: Dict[str, str] = {
    "Magias (Frade)": "Progressão de círculos e limite de magias do Frade já calculados em regras/magias.py.",
    "Psicografia": "Fabricação de pergaminhos de qualquer magia divina (CD +5 — regra de ofício/downtime).",
    "Biblioteca Divina": "Concede 1 perícia treinada +1 por patamar (escolha de perícias treinadas).",
    "Cerimonialista Divino": "1h/dia concede dado de auxílio via Religião para 1+Car criaturas (regra de preparação).",
    "Expurgar a Derrota": "Com 0 PM, permite converter 3 PV em 1 PM (regra emergencial de gasto).",
}
