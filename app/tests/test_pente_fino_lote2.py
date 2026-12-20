# -*- coding: utf-8 -*-
"""Testes de validação do Lote 2 do Pente-Fino (v2.16.0):
- Catálogo completo com 20 Artefatos oficiais (T20 JdA: 4, Ameaças: 2, Deuses: 6, Heróis: 8)
- Campos obrigatórios (tipo, subtipo, fonte, descricao limpa sem escapes markdown/hifenização)
- Endpoints /dados/artefatos, /dados/equipamentos e /dados/itens-magicos-herois
- Zero lacunas na auditoria para todos os 6 livros
"""
import asyncio
import re
from collections import Counter

import pytest

from src.dados_recompensas import ARTEFATOS
from src.regras.auditoria import escanear
from src.routers.dados import (
    get_dados_artefatos,
    get_equipamentos,
    get_itens_magicos_herois,
)


def test_total_artefatos_e_contagem_por_fonte():
    assert len(ARTEFATOS) == 20
    fontes = Counter(v.get("fonte") for v in ARTEFATOS.values())
    assert fontes["T20 JdA"] == 4
    assert fontes["Ameaças de Arton"] == 2
    assert fontes["Deuses de Arton"] == 6
    assert fontes["Heróis de Arton"] == 8


def test_artefatos_esperados_presentes():
    esperados = [
        # T20 JdA
        "A Espada-Deus",
        "A Joia da Alma",
        "O Baralho do Caos",
        "O Olho de Sszzaas",
        # Ameaças de Arton
        "Amuleto do Abutre",
        "Rompedor da Realidade",
        # Deuses de Arton
        "A Armadura Risonha",
        "O Cálice dos Deuses",
        "Holy Avenger",
        "Rhumnam, a Espada-Pistola",
        "A Toga do Reitor",
        "A Coroa da União Púrpura",
        # Heróis de Arton
        "A Armadura de Crânio Negro",
        "O Escudo Impérvio",
        "O Kailash",
        "Lorde Enxame",
        "O Monóculo da Verdade",
        "Slash Calliber",
        "A Vingança de Khinlanas",
        "Wakizashi da Morte",
    ]
    for nome in esperados:
        assert nome in ARTEFATOS, f"Artefato ausente: {nome}"


@pytest.mark.parametrize("nome", list(ARTEFATOS.keys()))
def test_artefato_estrutura_e_descricao_limpa(nome):
    art = ARTEFATOS[nome]
    assert art["tipo"] == "Artefato"
    assert art.get("subtipo") in {"Arma", "Armadura", "Escudo", "Acessório", "Vestuário"}
    assert art.get("fonte") in {"T20 JdA", "Ameaças de Arton", "Deuses de Arton", "Heróis de Arton"}
    desc = art.get("descricao", "")
    assert len(desc) >= 40, f"Descrição muito curta em {nome}: {desc!r}"
    assert "\\_" not in desc, f"Escape markdown \\_ em {nome}"
    assert "\\*" not in desc, f"Escape markdown \\* em {nome}"
    assert "<mark>" not in desc, f"Tag HTML em {nome}"
    assert not re.search(r"[a-zà-ú]- [a-zà-ú]", desc), f"Hifenização quebrada em {nome}: {desc!r}"


def test_endpoints_artefatos():
    resp_art = get_dados_artefatos()
    assert resp_art["total"] == 20
    assert len(resp_art["artefatos"]) == 20

    resp_eq = asyncio.run(get_equipamentos())
    assert "artefatos" in resp_eq
    assert len(resp_eq["artefatos"]) == 20

    resp_her = get_itens_magicos_herois()
    assert "artefatos" in resp_her
    assert len(resp_her["artefatos"]) == 8
    assert all(v.get("fonte") == "Heróis de Arton" for v in resp_her["artefatos"].values())


@pytest.mark.parametrize(
    "livro",
    [
        "T20 JdA",
        "Ameaças de Arton",
        "Heróis de Arton",
        "Deuses de Arton",
        "Atlas de Arton",
        "Bestiário de Arton",
    ],
)
def test_auditoria_todos_os_livros_zero_lacunas(livro):
    res = escanear(livro)
    assert res["lacunas"] == [], f"Lacunas em {livro}: {res['lacunas']}"
