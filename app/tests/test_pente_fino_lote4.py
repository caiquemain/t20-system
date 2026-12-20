# -*- coding: utf-8 -*-
"""Testes de validação do Lote 4 do Pente-Fino (v2.18.0):
- Regras opcionais: Lesões (Heróis v1.1 p. 304), Parceiros Vulneráveis (JdA p. 262), Custo de Vida (JdA p. 277)
- Defesa Épica preservada (+½ nível na Defesa) e isolamento opt-in
- Catálogo completo de Capangas (6), Veículos (5) e Bases (6 portes, 6 tipos, 41 cômodos, 25 mobílias)
- Endpoint /dados/capangas-veiculos-bases
- Zero lacunas na auditoria para todos os 6 livros
"""
import re

import pytest

from src.dados_regras_opcionais_herois import (
    CUSTO_DE_VIDA_OPCOES,
    LISTA_REGRAS_OPCIONAIS,
    obter_catalogo_regras_opcionais,
)
from src.models import Atributos, Cabecalho, ClasseInfo, Personagem
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear
from src.routers.dados import get_capangas_veiculos_bases


def test_tres_novas_regras_opcionais_e_custo_de_vida():
    assert LISTA_REGRAS_OPCIONAIS["lesoes"]["fonte"] == "Heróis de Arton"
    assert LISTA_REGRAS_OPCIONAIS["lesoes"]["pagina"] == 304
    assert LISTA_REGRAS_OPCIONAIS["parceiros_vulneraveis"]["fonte"] == "T20 JdA"
    assert LISTA_REGRAS_OPCIONAIS["parceiros_vulneraveis"]["pagina"] == 262
    assert LISTA_REGRAS_OPCIONAIS["custo_de_vida"]["fonte"] == "T20 JdA"
    assert LISTA_REGRAS_OPCIONAIS["custo_de_vida"]["pagina"] == 277

    assert CUSTO_DE_VIDA_OPCOES["Pobre"]["custo_mensal"] == 10
    assert CUSTO_DE_VIDA_OPCOES["Médio"]["custo_mensal"] == 50
    assert CUSTO_DE_VIDA_OPCOES["Rico"]["custo_mensal"] == 100
    assert CUSTO_DE_VIDA_OPCOES["Luxuoso"]["custo_mensal"] == 200

    cat = obter_catalogo_regras_opcionais()
    assert "custo_de_vida" in cat
    assert len(cat["custo_de_vida"]) == 4


def test_defesa_epica_e_isolamento_opt_in():
    f_normal = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Normal", raca="Humano", nivel_total=8),
            classes=[ClasseInfo(nome="Guerreiro", nivel=8, primaria=True)],
            atributos_base=Atributos(destreza=2),
        )
    )
    f_epica = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Épico", raca="Humano", nivel_total=8),
            classes=[ClasseInfo(nome="Guerreiro", nivel=8, primaria=True)],
            atributos_base=Atributos(destreza=2),
            regras_opcionais_ativas=["defesa_epica"],
        )
    )
    assert f_epica.status.defesa.total == f_normal.status.defesa.total + 4


def test_capangas_veiculos_bases_catalogo_e_limpeza():
    res = get_capangas_veiculos_bases()
    assert res["fonte"] == "Heróis de Arton"

    grupos = res["capangas"]["grupos"]
    assert len(grupos) == 6
    assert {g["nome"] for g in grupos} == {
        "Bando Duyshidakk",
        "Esqueletos Animados",
        "Pelotão de Infantaria",
        "Tripulação",
        "Turba de Camponeses",
        "Unidade de Arqueiros",
    }

    veiculos = res["veiculos"]["itens"]
    assert len(veiculos) == 5
    assert {v["nome"] for v in veiculos} == {
        "Barcaça",
        "Biga de Guerra",
        "Dirigível Goblin",
        "Jangada",
        "Veleiro",
    }

    bases = res["bases"]
    assert len(bases["portes"]) == 6
    assert len(bases["tipos"]) == 6
    assert len(bases["comodos"]) >= 35
    assert len(bases["mobilias"]) >= 18

    # Garantir descrições limpas sem escapes markdown nem hifenização quebrada
    textos = []
    for g in grupos:
        textos.extend([g["descricao"], g["iniciante"], g["veterano"], g["mestre"]])
    for v in veiculos:
        textos.append(v["descricao"])
    for c in bases["comodos"]:
        textos.append(c["beneficio"])
    for m in bases["mobilias"]:
        textos.append(m["beneficio"])

    for t in textos:
        assert "\\_" not in t
        assert "\\*" not in t
        assert not re.search(r"[a-zà-ú]- [a-zà-ú]", t), f"Hifenização quebrada: {t!r}"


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
