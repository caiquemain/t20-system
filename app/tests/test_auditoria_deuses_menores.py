# -*- coding: utf-8 -*-
"""Fase 6 — Auditoria Exaustiva de Guia de Deuses Menores + Regressão Final.

Valida:
1. Todos os 60 Deuses Menores e seus Poderes Concedidos.
2. Regras oficiais do Guia de Deuses Menores (p. 4):
   - Conjuradores divinos (Clérigo/Druida/Frade) limitados ao círculo = status_divino (1–5).
   - Classes divinas (Clérigo/Druida/Frade/Paladino) ganham +min(nível, 1 + status_divino) PM
     no lugar do 2º poder concedido.
   - Endpoints /deuses, /dados/deuses e /dados/poderes-concedidos expõem os 60 Deuses Menores.
3. Regressão final ponta a ponta: exportações PDF, ODT e XLSX funcionando sem erro.
"""
import pytest

from src.dados_deuses_menores import (
    DADOS_DEUSES_MENORES, DADOS_PODERES_CONCEDIDOS_MENORES, FONTE_DEUSES_MENORES,
)
from src.models import Atributos, Cabecalho, ClasseInfo, Descricao, Item, Magia, Personagem, Status
from src.odt_export import gerar_odt_bytes
from src.regras import atualizar_ficha
from src.routers.dados import listar_nomes_deuses, listar_poderes_concedidos, obter_detalhes_deuses
from src.routers.pdf import gerar_pdf_bytes
from src.xlsx_export import gerar_xlsx_bytes


def _ficha(classe: str = "Clérigo", nivel: int = 10, deus: str = "") -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="Devoto Menor", raca="Humano", deus=deus, nivel_total=nivel),
        atributos_base=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=2, sabedoria=4, carisma=2),
        atributos=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=2, sabedoria=4, carisma=2),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        descricao=Descricao(),
        status=Status(),
        suplementos_ativos=[FONTE_DEUSES_MENORES],
    )


DEUSES_MENORES_LISTA = sorted(DADOS_DEUSES_MENORES.keys())


@pytest.mark.parametrize("deus_nome", DEUSES_MENORES_LISTA)
def test_fase_6_todos_60_deuses_menores(deus_nome):
    info = DADOS_DEUSES_MENORES[deus_nome]
    st = int(info.get("status_divino") or 1)
    assert 1 <= st <= 5
    f = _ficha(classe="Clérigo", nivel=17, deus=deus_nome)
    atualizar_ficha(f)
    # Clérigo nv 17 teria 5º círculo, mas Deus Menor limita ao status_divino
    assert f.combate.circulo_maximo == st
    assert f.status.pm.maximo > 0


def test_fase_6_regra_pm_e_circulo_deuses_menores():
    # Escamandra (Status 1): Clérigo nv 10 -> círculo máx 1, +min(10, 1+1) = +2 PM
    f_sem = _ficha(classe="Clérigo", nivel=10, deus="Lena")
    atualizar_ficha(f_sem)
    pm_maior = f_sem.status.pm.maximo
    assert f_sem.combate.circulo_maximo == 3

    f_st1 = _ficha(classe="Clérigo", nivel=10, deus="Escamandra")
    atualizar_ficha(f_st1)
    assert f_st1.combate.circulo_maximo == 1
    assert f_st1.status.pm.maximo == pm_maior + 2

    # Goharom (Status 4): no nível 2, bônus de PM é limitado pelo nível -> min(2, 1+4) = +2 PM
    f_nv2_sem = _ficha(classe="Frade", nivel=2, deus="Tanna-Toh")
    atualizar_ficha(f_nv2_sem)
    f_nv2_dm = _ficha(classe="Frade", nivel=2, deus="Goharom")
    atualizar_ficha(f_nv2_dm)
    assert f_nv2_dm.status.pm.maximo == f_nv2_sem.status.pm.maximo + 2

    # Guerreiro (classe NÃO divina) não recebe o bônus de PM do 2º poder concedido
    f_g_sem = _ficha(classe="Guerreiro", nivel=5, deus="Khalmyr")
    atualizar_ficha(f_g_sem)
    f_g_dm = _ficha(classe="Guerreiro", nivel=5, deus="Goharom")
    atualizar_ficha(f_g_dm)
    assert f_g_dm.status.pm.maximo == f_g_sem.status.pm.maximo


def test_fase_6_api_expoe_deuses_menores():
    nomes = listar_nomes_deuses()
    assert len(nomes) == 20 + len(DADOS_DEUSES_MENORES)
    det = obter_detalhes_deuses()
    assert "Goharom" in det and det["Goharom"].get("eh_deus_menor") is True
    assert det["Goharom"].get("fonte") == FONTE_DEUSES_MENORES
    pcs = listar_poderes_concedidos()
    for nome_pc in DADOS_PODERES_CONCEDIDOS_MENORES:
        assert nome_pc in pcs


def test_fase_6_regressao_final_exportacoes_pdf_odt_xlsx():
    f = _ficha(classe="Frade", nivel=5, deus="Gratissa")
    f.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    f.combate.magias = [Magia(nome="Curar Ferimentos", circulo=1, tipo="Divina", escola="Evocação", custo_pm=1)]
    atualizar_ficha(f)

    pdf_b = gerar_pdf_bytes(f)
    odt_b = gerar_odt_bytes(f)
    xlsx_b = gerar_xlsx_bytes(f)
    assert pdf_b.startswith(b"%PDF") and len(pdf_b) > 10_000
    assert odt_b.startswith(b"PK") and len(odt_b) > 1_000
    assert xlsx_b.startswith(b"PK") and len(xlsx_b) > 1_000
