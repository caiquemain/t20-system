# -*- coding: utf-8 -*-
"""Catálogo oficial de Suraggel Variantes — 22 Heranças Planares (Deuses de Arton 1.1, pp. 32, 36–37).

Qualquer personagem Suraggel (Aggelus) ou Suraggel (Sulfure), com o suplemento
"Deuses de Arton" ativo, pode substituir sua habilidade racial base
("Luz Sagrada" ou "Sombras Profanas") por qualquer uma das 22 Heranças Planares.
Além disso, segundo a p. 32, um suraggel sempre pode ser devoto da divindade
relacionada à sua herança planar.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

FONTE_DEUSES = "Deuses de Arton"

RACAS_SURAGGEL = ("Suraggel (Aggelus)", "Suraggel (Sulfure)")

ATRIBUTOS_AL_GAZARA = [
    ("forca", "Força", "FOR"),
    ("destreza", "Destreza", "DES"),
    ("constituicao", "Constituição", "CON"),
    ("inteligencia", "Inteligência", "INT"),
    ("sabedoria", "Sabedoria", "SAB"),
    ("carisma", "Carisma", "CAR"),
]

MAPA_ATTR_CURTO = {
    "for": "forca", "forca": "forca", "força": "forca",
    "des": "destreza", "destreza": "destreza",
    "con": "constituicao", "constituicao": "constituicao", "constituição": "constituicao",
    "int": "inteligencia", "inteligencia": "inteligencia", "inteligência": "inteligencia",
    "sab": "sabedoria", "sabedoria": "sabedoria",
    "car": "carisma", "carisma": "carisma",
}

FORMAS_ARBORIA = ["Ágil", "Sorrateira", "Veloz"]
FORMAS_CHACINA = ["Feroz", "Resistente"]
PERICIAS_RAMKNAL = ["Acrobacia", "Enganação", "Furtividade", "Jogatina", "Ladinagem"]
HABILIDADES_NIVENCOUEN = ["Graça de Glórienn", "Sangue Mágico"]

HERANCAS_PLANARES_SURAGGEL: Dict[str, Dict[str, Any]] = {
    "al_gazara": {
        "id": "al_gazara",
        "chave_hab": "Heranca_Al_Gazara_Suraggel",
        "nome": "Herança de Al-Gazara",
        "plano": "Al-Gazara",
        "deus": "Nimb",
        "deus_lore": "Nimb",
        "fonte": FONTE_DEUSES,
        "resumo": "+1 em 1 atributo aleatório",
        "descricao": (
            "Devido à presença do puro caos primordial de Nimb em seu sangue, "
            "você recebe +1 em um atributo aleatório."
        ),
        "escolhas_def": {"tipo": "atributo_aleatorio"},
        "efeitos": {"nota": "+1 em um atributo aleatório (definido na configuração de Suraggel)."},
    },
    "arboria": {
        "id": "arboria",
        "chave_hab": "Heranca_Arboria_Suraggel",
        "nome": "Herança de Arbória",
        "plano": "Arbória",
        "deus": "Allihanna",
        "deus_lore": "Allihanna",
        "fonte": FONTE_DEUSES,
        "resumo": "Forma Selvagem (Ágil, Sorrateira ou Veloz)",
        "descricao": (
            "Como parte do Grande Ciclo de Allihanna, você recebe a habilidade "
            "Forma Selvagem para uma única forma, escolhida entre Ágil, Sorrateira "
            "e Veloz. Caso adquira essa habilidade novamente, o custo dessa forma "
            "diminui em –1 PM."
        ),
        "escolhas_def": {"tipo": "forma_selvagem", "opcoes": FORMAS_ARBORIA},
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 3,
                "acao": "Completa",
                "alcance": "Pessoal",
                "descricao": "Assume a forma selvagem escolhida (–1 PM se já possuir Forma Selvagem).",
            },
        },
    },
    "chacina": {
        "id": "chacina",
        "chave_hab": "Heranca_Chacina_Suraggel",
        "nome": "Herança de Chacina",
        "plano": "Chacina",
        "deus": "Megalokk",
        "deus_lore": "Megalokk",
        "fonte": FONTE_DEUSES,
        "resumo": "Forma Selvagem (Feroz ou Resistente)",
        "descricao": (
            "Pela ferocidade de Megalokk, você recebe a habilidade Forma Selvagem "
            "para uma única forma, escolhida entre Feroz e Resistente. Caso adquira "
            "essa habilidade novamente, o custo dessa forma diminui em –1 PM."
        ),
        "escolhas_def": {"tipo": "forma_selvagem", "opcoes": FORMAS_CHACINA},
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 3,
                "acao": "Completa",
                "alcance": "Pessoal",
                "descricao": "Assume a forma selvagem escolhida (–1 PM se já possuir Forma Selvagem).",
            },
        },
    },
    "deathok": {
        "id": "deathok",
        "chave_hab": "Heranca_Deathok_Suraggel",
        "nome": "Herança de Deathok",
        "plano": "Deathok",
        "deus": "Thwor",
        "deus_lore": "Thwor",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 em 2 perícias (trocáveis a cada manhã)",
        "descricao": (
            "A mudança constante faz parte de sua alma. Você recebe +2 em duas "
            "perícias a sua escolha. A cada manhã, você pode trocar essas perícias."
        ),
        "escolhas_def": {"tipo": "pericias", "quantidade": 2, "trocavel": True},
        "efeitos": {"nota": "+2 em duas perícias à escolha, trocáveis a cada manhã."},
    },
    "drashantyr": {
        "id": "drashantyr",
        "chave_hab": "Heranca_Drashantyr_Suraggel",
        "nome": "Herança de Drashantyr",
        "plano": "Drashantyr",
        "deus": "Kallyadranoch",
        "deus_lore": "Kallyadranoch",
        "fonte": FONTE_DEUSES,
        "resumo": "+1 PM; RD 5 ácido, eletricidade, fogo, frio, luz e trevas",
        "descricao": (
            "Graças ao poder elemental dos dragões, você recebe +1 PM e redução "
            "de ácido, eletricidade, fogo, frio, luz e trevas 5."
        ),
        "escolhas_def": None,
        "efeitos": {
            "pm_max_ini": 1,
            "resistencia_rd": {
                "ácido": 5,
                "eletricidade": 5,
                "fogo": 5,
                "frio": 5,
                "luz": 5,
                "trevas": 5,
            },
        },
    },
    "kundali": {
        "id": "kundali",
        "chave_hab": "Heranca_Kundali_Suraggel",
        "nome": "Herança de Kundali",
        "plano": "Kundali",
        "deus": None,
        "deus_lore": "Tauron (caído)",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Defesa e +2 em manobras de combate",
        "descricao": (
            "Pelo espírito protetor, mas também opressor, de Tauron, você recebe "
            "+2 na Defesa e em testes de manobras de combate."
        ),
        "escolhas_def": None,
        "efeitos": {
            "defesa_bonus": 2,
        },
    },
    "magika": {
        "id": "magika",
        "chave_hab": "Heranca_Magika_Suraggel",
        "nome": "Herança de Magika",
        "plano": "Magika",
        "deus": "Wynna",
        "deus_lore": "Wynna",
        "fonte": FONTE_DEUSES,
        "resumo": "1 magia arcana de 1º círculo (INT ou CAR; –1 PM se repetir)",
        "descricao": (
            "Você aprende e pode lançar uma magia arcana de 1º círculo a sua escolha "
            "(atributo-chave Inteligência ou Carisma, a sua escolha). Caso aprenda "
            "novamente essa magia, seu custo diminui em –1 PM."
        ),
        "escolhas_def": {"tipo": "magia_arcana_1"},
        "efeitos": {"nota": "Aprende uma magia arcana de 1º círculo à escolha (INT ou CAR)."},
    },
    "nivenciuen": {
        "id": "nivenciuen",
        "chave_hab": "Heranca_Nivenciuen_Suraggel",
        "nome": "Herança de Nivenciuén",
        "plano": "Nivenciuén",
        "deus": None,
        "deus_lore": "Glórienn (caída)",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Misticismo + Graça de Glórienn ou Sangue Mágico",
        "descricao": (
            "Mesmo que o Reino de Glórienn tenha sofrido um destino terrível, a antiga "
            "soberania élfica ainda permeia seu sangue. Você recebe +2 em Misticismo e "
            "uma habilidade racial dos elfos entre Graça de Glórienn e Sangue Mágico."
        ),
        "escolhas_def": {"tipo": "habilidade_elfica", "opcoes": HABILIDADES_NIVENCOUEN},
        "efeitos": {
            "bonus_pericia": {"Misticismo": 2},
        },
    },
    "odisseia": {
        "id": "odisseia",
        "chave_hab": "Heranca_Odisseia_Suraggel",
        "nome": "Herança de Odisseia",
        "plano": "Odisseia",
        "deus": "Valkaria",
        "deus_lore": "Valkaria",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Iniciativa, +2 Percepção e +2 espaços de carga",
        "descricao": (
            "Sua alma tocada por Valkaria está sempre preparada para problemas! "
            "Você recebe +2 em Iniciativa e Percepção, e sua capacidade de carga "
            "aumenta em 2 espaços."
        ),
        "escolhas_def": None,
        "efeitos": {
            "bonus_pericia": {"Iniciativa": 2, "Percepção": 2},
            "carga_max_bonus": 2,
        },
    },
    "ordine": {
        "id": "ordine",
        "chave_hab": "Heranca_Ordine_Suraggel",
        "nome": "Herança de Ordine",
        "plano": "Ordine",
        "deus": "Khalmyr",
        "deus_lore": "Khalmyr",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Intuição, +2 Investigação e +2 em testes sem rolagem",
        "descricao": (
            "As forças da lei e ordem de Khalmyr afetam suas ações. Você recebe "
            "+2 em Intuição, em Investigação e em testes sem rolagens de dados "
            "(ao escolher 0, 10 ou 20)."
        ),
        "escolhas_def": None,
        "efeitos": {
            "bonus_pericia": {"Intuição": 2, "Investigação": 2},
        },
    },
    "pelagia": {
        "id": "pelagia",
        "chave_hab": "Heranca_Pelagia_Suraggel",
        "nome": "Herança de Pelágia",
        "plano": "Pelágia",
        "deus": "Oceano",
        "deus_lore": "Oceano",
        "fonte": FONTE_DEUSES,
        "resumo": "3 perícias: 1 PM para escolher 10 (exceto ataque)",
        "descricao": (
            "Mesmo nas situações mais desesperadoras, seu espírito se mantém plácido "
            "e imperturbável como o próprio Oceano. Escolha três perícias. Com elas, "
            "você pode gastar 1 PM para escolher 10 em qualquer situação, exceto testes "
            "de ataque."
        ),
        "escolhas_def": {"tipo": "pericias", "quantidade": 3, "trocavel": False},
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Livre",
                "alcance": "Pessoal",
                "descricao": "Escolhe 10 em teste de uma das 3 perícias escolhidas (exceto ataque).",
            },
        },
    },
    "pyra": {
        "id": "pyra",
        "chave_hab": "Heranca_Pyra_Suraggel",
        "nome": "Herança de Pyra",
        "plano": "Pyra",
        "deus": "Thyatis",
        "deus_lore": "Thyatis",
        "fonte": FONTE_DEUSES,
        "resumo": "2 PM: rola novamente teste de resistência ou p/ remover condição",
        "descricao": (
            "Em algum lugar dentro de você, sempre existe uma segunda chance. Quando "
            "faz um teste de resistência ou um teste de atributo para remover uma "
            "condição, você pode gastar 2 PM para rolá-lo novamente."
        ),
        "escolhas_def": None,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Livre",
                "alcance": "Pessoal",
                "descricao": "Rola novamente um teste de resistência ou de atributo para remover condição.",
            },
        },
    },
    "ramknal": {
        "id": "ramknal",
        "chave_hab": "Heranca_Ramknal_Suraggel",
        "nome": "Herança de Ramknal",
        "plano": "Ramknal",
        "deus": "Hyninn",
        "deus_lore": "Hyninn",
        "fonte": FONTE_DEUSES,
        "resumo": "2 perícias de ladinagem/ardil: 2 PM para +5",
        "descricao": (
            "Escolha duas perícias entre Acrobacia, Enganação, Furtividade, Jogatina "
            "e Ladinagem. Quando faz um teste da perícia escolhida, você pode gastar "
            "2 PM para receber +5 nesse teste."
        ),
        "escolhas_def": {"tipo": "pericias", "quantidade": 2, "opcoes": PERICIAS_RAMKNAL, "trocavel": False},
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Livre",
                "alcance": "Pessoal",
                "descricao": "Gasta 2 PM para +5 em uma das 2 perícias escolhidas.",
            },
        },
    },
    "serena": {
        "id": "serena",
        "chave_hab": "Heranca_Serena_Suraggel",
        "nome": "Herança de Serena",
        "plano": "Serena",
        "deus": "Marah",
        "deus_lore": "Marah",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Defesa e resistências vs oponentes não agredidos",
        "descricao": (
            "Pela proteção de Marah, você recebe +2 na Defesa e em testes de "
            "resistência contra oponentes aos quais não tenha causado dano, perda de PV "
            "ou condições (exceto enfeitiçado, fascinado e pasmo) nessa cena."
        ),
        "escolhas_def": None,
        "efeitos": {},
    },
    "skerry": {
        "id": "skerry",
        "chave_hab": "Heranca_Skerry_Suraggel",
        "nome": "Herança de Skerry",
        "plano": "Skerry",
        "deus": None,
        "deus_lore": "Tilliann (caído)",
        "fonte": FONTE_DEUSES,
        "resumo": "1 PM em Ofício: ser treinado ou rolar 2d20 e usar o melhor",
        "descricao": (
            "Você carrega a força de criatividade. Quando faz um teste de Ofício, pode "
            "gastar 1 PM para ser treinado na perícia em questão ou para rolar dois "
            "dados e usar o melhor resultado."
        ),
        "escolhas_def": None,
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 1,
                "acao": "Livre",
                "alcance": "Pessoal",
                "descricao": "Em teste de Ofício: conta como treinado ou rola 2d20 e usa o melhor.",
            },
        },
    },
    "solaris": {
        "id": "solaris",
        "chave_hab": "Heranca_Solaris_Suraggel",
        "nome": "Herança de Solaris",
        "plano": "Solaris",
        "deus": "Azgher",
        "deus_lore": "Azgher",
        "fonte": FONTE_DEUSES,
        "resumo": "+1 perícias de dia (+2 sob luz solar direta)",
        "descricao": (
            "Pelo poder de Azgher, durante o dia você recebe +1 em todos os testes de "
            "perícia. Se estiver diretamente sob a luz do sol, esse bônus aumenta para +2."
        ),
        "escolhas_def": None,
        "efeitos": {},
    },
    "sombria": {
        "id": "sombria",
        "chave_hab": "Heranca_Sombria_Suraggel",
        "nome": "Herança de Sombria",
        "plano": "Sombria",
        "deus": "Tenebra",
        "deus_lore": "Tenebra",
        "fonte": FONTE_DEUSES,
        "resumo": "+1 perícias à noite (+2 sem iluminação artificial)",
        "descricao": (
            "Pelo poder de Tenebra, durante a noite você recebe +1 em todos os testes "
            "de perícia. Se estiver num local sem nenhuma iluminação artificial (como "
            "tochas ou magia), esse bônus aumenta para +2."
        ),
        "escolhas_def": None,
        "efeitos": {},
    },
    "sora": {
        "id": "sora",
        "chave_hab": "Heranca_Sora_Suraggel",
        "nome": "Herança de Sora",
        "plano": "Sora",
        "deus": "Lin-Wu",
        "deus_lore": "Lin-Wu",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Nobreza, Vontade e testes estendidos/perigos complexos",
        "descricao": (
            "Os honrados espíritos ancestrais de Lin-Wu abençoam sua perseverança. "
            "Você recebe +2 em Nobreza, Vontade e em testes de perícia estendidos "
            "(incluindo contra perigos complexos)."
        ),
        "escolhas_def": None,
        "efeitos": {
            "bonus_pericia": {"Nobreza": 2, "Vontade": 2},
        },
    },
    "terapolis": {
        "id": "terapolis",
        "chave_hab": "Heranca_Terapolis_Suraggel",
        "nome": "Herança de Terápolis",
        "plano": "Terápolis",
        "deus": "Tanna-Toh",
        "deus_lore": "Tanna-Toh",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Intuição e Vontade; teste automático contra ilusões",
        "descricao": (
            "Você recebe +2 em Intuição e Vontade, e pode fazer testes dessas perícias "
            "contra ilusões automaticamente, sem precisar interagir com elas."
        ),
        "escolhas_def": None,
        "efeitos": {
            "bonus_pericia": {"Intuição": 2, "Vontade": 2},
        },
    },
    "venomia": {
        "id": "venomia",
        "chave_hab": "Heranca_Venomia_Suraggel",
        "nome": "Herança de Venomia",
        "plano": "Venomia",
        "deus": "Sszzaas",
        "deus_lore": "Sszzaas",
        "fonte": FONTE_DEUSES,
        "resumo": "+2 Enganação e +2 para evitar manobras e efeitos de movimento",
        "descricao": (
            "Ser escorregadio como Sszzaas faz parte de sua natureza, mesmo que você "
            "não goste disso. Você recebe +2 em Enganação e em testes para evitar "
            "manobras de combate e efeitos de movimento."
        ),
        "escolhas_def": None,
        "efeitos": {
            "bonus_pericia": {"Enganação": 2},
        },
    },
    "vitalia": {
        "id": "vitalia",
        "chave_hab": "Heranca_Vitalia_Suraggel",
        "nome": "Herança de Vitalia",
        "plano": "Vitalia",
        "deus": "Lena",
        "deus_lore": "Lena",
        "fonte": FONTE_DEUSES,
        "resumo": "+5 PV por patamar; descanso +1 categoria",
        "descricao": (
            "A força da vida corre intensa em seu sangue. Você recebe +5 PV por "
            "patamar e sua recuperação de pontos de vida com descanso aumenta em uma "
            "categoria."
        ),
        "escolhas_def": None,
        "efeitos": {
            "pv_por_patamar": 5,
            "descanso_categoria_bonus": 1,
        },
    },
    "werra": {
        "id": "werra",
        "chave_hab": "Heranca_Werra_Suraggel",
        "nome": "Herança de Werra",
        "plano": "Werra",
        "deus": "Arsenal",
        "deus_lore": "Arsenal",
        "fonte": FONTE_DEUSES,
        "resumo": "+1 ataque com armas; proficiência marciais ou 2 exóticas",
        "descricao": (
            "Você possui um conhecimento intuitivo para armas. Você recebe +1 em "
            "testes de ataque com armas e proficiência com armas marciais ou com "
            "duas armas exóticas."
        ),
        "escolhas_def": {"tipo": "proficiencia_werra"},
        "efeitos": {
            "bonus_ataque_armas": 1,
        },
    },
}


def gerar_habilidades_raciais_suraggel() -> Dict[str, Dict[str, Any]]:
    """Retorna as 22 entradas no formato de HABILIDADES_RACIAIS_DADOS."""
    out: Dict[str, Dict[str, Any]] = {}
    for h in HERANCAS_PLANARES_SURAGGEL.values():
        out[h["chave_hab"]] = {
            "nome": h["nome"],
            "tipo": "Racial",
            "descricao": h["descricao"],
            "fonte": h["fonte"],
            "efeitos": dict(h["efeitos"]),
        }
    return out


def normalizar_suraggel_config(cfg: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Sanitiza suraggel_config garantindo estrutura válida e segura."""
    if not isinstance(cfg, dict):
        return {"heranca": "classica", "escolhas": {}}
    heranca = str(cfg.get("heranca") or "classica").strip().lower()
    if heranca != "classica" and heranca not in HERANCAS_PLANARES_SURAGGEL:
        heranca = "classica"
    escolhas_raw = cfg.get("escolhas") if isinstance(cfg.get("escolhas"), dict) else {}
    escolhas: Dict[str, Any] = dict(escolhas_raw)

    if heranca == "al_gazara":
        attr = MAPA_ATTR_CURTO.get(str(escolhas.get("atributo") or "").strip().lower(), "")
        if attr:
            escolhas["atributo"] = attr
        else:
            escolhas.pop("atributo", None)
    elif heranca == "arboria":
        forma = str(escolhas.get("forma_selvagem") or "").strip()
        escolhas["forma_selvagem"] = forma if forma in FORMAS_ARBORIA else FORMAS_ARBORIA[0]
    elif heranca == "chacina":
        forma = str(escolhas.get("forma_selvagem") or "").strip()
        escolhas["forma_selvagem"] = forma if forma in FORMAS_CHACINA else FORMAS_CHACINA[0]
    elif heranca in ("deathok", "pelagia", "ramknal"):
        limite = 3 if heranca == "pelagia" else 2
        lista_raw = escolhas.get("pericias") or []
        if not isinstance(lista_raw, list):
            lista_raw = []
        vistas: List[str] = []
        for p in lista_raw:
            ps = str(p or "").strip()
            if not ps or ps in vistas:
                continue
            if heranca == "ramknal" and ps not in PERICIAS_RAMKNAL:
                continue
            vistas.append(ps)
            if len(vistas) >= limite:
                break
        escolhas["pericias"] = vistas
    elif heranca == "magika":
        attr = str(escolhas.get("atributo_chave") or "Int").strip().capitalize()
        escolhas["atributo_chave"] = "Car" if attr.startswith("C") else "Int"
        magia = str(escolhas.get("magia") or "").strip()
        if magia:
            escolhas["magia"] = magia
        else:
            escolhas.pop("magia", None)
    elif heranca == "nivenciuen":
        hab_elf = str(escolhas.get("habilidade_elfica") or "").strip()
        escolhas["habilidade_elfica"] = (
            hab_elf if hab_elf in HABILIDADES_NIVENCOUEN else HABILIDADES_NIVENCOUEN[0]
        )
    elif heranca == "werra":
        tipo = str(escolhas.get("proficiencia_tipo") or "marciais").strip().lower()
        if tipo not in ("marciais", "exoticas"):
            tipo = "marciais"
        escolhas["proficiencia_tipo"] = tipo
        armas_raw = escolhas.get("armas_exoticas") or []
        if not isinstance(armas_raw, list):
            armas_raw = []
        armas_limpas: List[str] = []
        for a in armas_raw:
            as_ = str(a or "").strip()
            if as_ and as_ not in armas_limpas:
                armas_limpas.append(as_)
            if len(armas_limpas) >= 2:
                break
        escolhas["armas_exoticas"] = armas_limpas if tipo == "exoticas" else []

    return {"heranca": heranca, "escolhas": escolhas}


def obter_heranca_suraggel_ativa(ficha: Any) -> Optional[Dict[str, Any]]:
    """Retorna os metadados da Herança Planar ativa na ficha (ou None se clássica/inativa)."""
    raca = (getattr(ficha.cabecalho, "raca", "") or "").strip()
    if raca not in RACAS_SURAGGEL:
        return None
    suplementos = list(getattr(ficha, "suplementos_ativos", None) or [])
    if FONTE_DEUSES not in suplementos:
        return None
    cfg = normalizar_suraggel_config(getattr(ficha, "suraggel_config", None))
    if cfg["heranca"] == "classica":
        return None
    return HERANCAS_PLANARES_SURAGGEL.get(cfg["heranca"])


def obter_catalogo_suraggel_variantes() -> Dict[str, Any]:
    """Payload completo para o endpoint GET /dados/suraggel-variantes."""
    from .dados_equipamentos import DADOS_ARMAS
    from .dados_magias import DADOS_MAGIAS
    from .dados_pericias import DADOS_PERICIAS

    magias_arcanas_1 = sorted(
        nome
        for nome, info in DADOS_MAGIAS.items()
        if int(info.get("circulo") or 0) == 1
        and str(info.get("tipo") or "") in ("Arcana", "Universal")
    )
    armas_exoticas = sorted(
        nome
        for nome, info in DADOS_ARMAS.items()
        if "ex" in str(info.get("categoria") or "").lower()
    )
    pericias = sorted(DADOS_PERICIAS.keys())
    return {
        "fonte": FONTE_DEUSES,
        "herancas": list(HERANCAS_PLANARES_SURAGGEL.values()),
        "magias_arcanas_1": magias_arcanas_1,
        "armas_exoticas": armas_exoticas,
        "pericias": pericias,
        "atributos": [
            {"chave": c, "nome": n, "sigla": s} for c, n, s in ATRIBUTOS_AL_GAZARA
        ],
    }
