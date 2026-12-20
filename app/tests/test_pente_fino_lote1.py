# -*- coding: utf-8 -*-
"""Testes de validação do Lote 1 do Pente-Fino (v2.15.0):
- Fonte 'Heróis de Arton' nas 5 raças do suplemento
- 60/60 Deuses Menores com 60/60 poderes concedidos válidos e capitalizados
- 6 poderes restaurados (incl. bônus mecânico de +5 Furtividade em Véu de Toris)
- Zero lacunas na auditoria para todos os 6 livros
"""
import pytest

from src.dados_deuses_menores import (
    DADOS_DEUSES_MENORES,
    DADOS_PODERES_CONCEDIDOS_MENORES,
)
from src.dados_racas import DADOS_RACAS
from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Personagem
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear


@pytest.mark.parametrize("raca", ["Duende", "Eiradaan", "Galokk", "Meio-Elfo", "Sátiro"])
def test_racas_herois_possuem_fonte_correta(raca):
    assert raca in DADOS_RACAS, f"Raça ausente: {raca}"
    assert DADOS_RACAS[raca].get("fonte") == "Heróis de Arton"


def test_deuses_menores_60_com_poderes_completos_e_limpos():
    assert len(DADOS_DEUSES_MENORES) == 60
    assert len(DADOS_PODERES_CONCEDIDOS_MENORES) == 60

    for nome_deus, dados in DADOS_DEUSES_MENORES.items():
        poderes = dados.get("poderes") or []
        assert len(poderes) >= 1, f"{nome_deus} sem poder concedido"
        for poder in poderes:
            assert poder and poder.strip() == poder, f"Espaços extras em {nome_deus}: {poder!r}"
            assert poder[0].isupper(), f"Poder não capitalizado em {nome_deus}: {poder!r}"
            assert poder in DADOS_PODERES_CONCEDIDOS_MENORES, (
                f"Poder {poder!r} de {nome_deus} ausente em DADOS_PODERES_CONCEDIDOS_MENORES"
            )
        # Sem lixo de OCR em campos de devotos
        devotos = dados.get("devotos") or []
        for d in devotos:
            assert len(str(d)) < 150, f"Possível OCR em devotos de {nome_deus}: {str(d)[:100]!r}"


def test_capitalizacao_poderes_corrigidos():
    assert "Conjurar Cristal" in DADOS_PODERES_CONCEDIDOS_MENORES
    assert "Domínio do Medo" in DADOS_PODERES_CONCEDIDOS_MENORES
    assert "Conjurar Cristal" in DADOS_DEUSES_MENORES["O Deus Cristal de Urielka"]["poderes"]
    assert "Domínio do Medo" in DADOS_DEUSES_MENORES["O Deus do Medo"]["poderes"]


@pytest.mark.parametrize(
    "nome_poder,deus",
    [
        ("Poder da Amizade", "Artaphan"),
        ("Selo Impedidor", "Dahriol"),
        ("Alcançar os Céus", "Hydora"),
        ("Sombras Venenosas", "Mzzileyn"),
        ("Ego", "Sckhar"),
        ("Véu de Toris", "Toris"),
    ],
)
def test_seis_poderes_restaurados(nome_poder, deus):
    assert nome_poder in DADOS_PODERES_CONCEDIDOS_MENORES
    p = DADOS_PODERES_CONCEDIDOS_MENORES[nome_poder]
    assert p["nome"] == nome_poder
    assert p["tipo"] == "Poder Concedido"
    assert p["fonte"] == "Guia de Deuses Menores"
    assert deus in p["deuses"]
    assert len(p["descricao"]) > 20
    assert p.get("efeitos"), f"{nome_poder} sem efeitos estruturados"
    assert nome_poder in DADOS_DEUSES_MENORES[deus]["poderes"]


def test_veu_de_toris_concede_bonus_furtividade():
    p_base = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Devoto Base", raca="Humano", nivel_total=3),
            classes=[ClasseInfo(nome="Ladino", nivel=3, primaria=True)],
            atributos_base=Atributos(destreza=2),
            suplementos_ativos=["T20 JdA", "Guia de Deuses Menores"],
        )
    )
    poder = DADOS_PODERES_CONCEDIDOS_MENORES["Véu de Toris"]
    p_toris = Personagem(
        cabecalho=Cabecalho(nome="Devoto Toris", raca="Humano", nivel_total=3, deus="Toris"),
        classes=[ClasseInfo(nome="Ladino", nivel=3, primaria=True)],
        atributos_base=Atributos(destreza=2),
        suplementos_ativos=["T20 JdA", "Guia de Deuses Menores"],
        habilidades=[
            Habilidade(
                nome=poder["nome"],
                tipo=poder["tipo"],
                descricao=poder["descricao"],
                fonte="Devoção: Toris",
                efeitos=poder["efeitos"],
            )
        ],
    )
    p_toris = atualizar_ficha(p_toris)
    assert p_toris.pericias["Furtividade"].total == p_base.pericias["Furtividade"].total + 5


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
