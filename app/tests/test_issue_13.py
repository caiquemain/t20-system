# -*- coding: utf-8 -*-
"""Regressão Issue #13:
1. Personagem Minúsculo (Sílfide) reduz 1 passo no dano de armas (1d8 -> 1d6).
2. Armadura Pesada (Brunea) reduz deslocamento em -3m (exceto imunes como Anão).
3. POST /personagens/exportar/pdf funciona em modo stateless (sem NameError).
4. Aumento de Atributo limitado a 1x por patamar no mesmo atributo (T20 JdA p.129).
"""
import asyncio

from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Item, Personagem
from src.regras import atualizar_ficha
from src.routers.pdf import exportar_pdf_stateless


def test_issue_13_minusculo_dano_arma_e_brunea_deslocamento():
    f = Personagem(
        cabecalho=Cabecalho(nome="Amendoim", raca="Sílfide", nivel_total=5),
        atributos_base=Atributos(forca=1, destreza=3, constituicao=2, inteligencia=2, sabedoria=2, carisma=3),
        classes=[ClasseInfo(nome="Guerreiro", nivel=5, primaria=True)],
        inventario={
            "equipamentos": [
                Item(nome="Espada longa", tipo="Arma", equipado=True),
                Item(nome="Brunea", tipo="Armadura", equipado=True),
            ]
        },
    )
    atualizar_ficha(f)

    # 1) Sílfide é Minúsculo -> Espada longa (1d8) cai 1 passo para 1d6; FOR final = 1 - 2 = -1
    esp = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert esp.dano == "1d6-1"
    assert any("Tamanho (Minúsculo" in s for s in esp.dano_fontes)

    # 2) Brunea (Armadura Pesada) reduz deslocamento de 9m para 6m
    assert f.status.deslocamento == 6
    assert f.status.deslocamento_calc.total == 6

    # Anão (Devagar e Sempre) é imune à penalidade de deslocamento de armadura pesada
    f_anao = Personagem(
        cabecalho=Cabecalho(nome="Thorin", raca="Anão", nivel_total=5),
        atributos_base=Atributos(forca=3, destreza=1, constituicao=3),
        classes=[ClasseInfo(nome="Guerreiro", nivel=5, primaria=True)],
        inventario={"equipamentos": [Item(nome="Brunea", tipo="Armadura", equipado=True)]},
    )
    atualizar_ficha(f_anao)
    assert f_anao.status.deslocamento == 6


def test_issue_13_exportar_pdf_stateless():
    f = Personagem(
        cabecalho=Cabecalho(nome="Amendoim", raca="Sílfide", nivel_total=3),
        atributos_base=Atributos(forca=1, destreza=3, constituicao=2),
        classes=[ClasseInfo(nome="Guerreiro", nivel=3, primaria=True)],
    )
    resp = asyncio.run(exportar_pdf_stateless(f))
    assert resp.status_code == 200
    assert resp.body.startswith(b"%PDF")


def test_issue_13_aumento_atributo_limite_por_patamar():
    # Nível 4 (Iniciante = patamar 1): 2x Aumento de Atributo em Força aplica só +1
    f4 = Personagem(
        cabecalho=Cabecalho(nome="Teste", raca="Humano", nivel_total=4),
        atributos_base=Atributos(forca=2),
        classes=[ClasseInfo(nome="Guerreiro", nivel=4, primaria=True)],
        habilidades=[
            Habilidade(nome="Aumento de Atributo", tipo="Poder de Guerreiro", escolhas_aplicadas={"atributo": "forca"}),
            Habilidade(nome="Aumento de Atributo", tipo="Poder de Guerreiro", escolhas_aplicadas={"atributo": "forca"}),
        ],
    )
    atualizar_ficha(f4)
    assert f4.atributos.forca == 3  # 2 base + 1 (2º bloqueado no 1º patamar)

    # Nível 5 (Veterano = patamar 2): 3x Aumento de Atributo em Força aplica só +2
    f5 = Personagem(
        cabecalho=Cabecalho(nome="Teste", raca="Humano", nivel_total=5),
        atributos_base=Atributos(forca=2),
        classes=[ClasseInfo(nome="Guerreiro", nivel=5, primaria=True)],
        habilidades=[
            Habilidade(nome="Aumento de Atributo", tipo="Poder de Guerreiro", escolhas_aplicadas={"atributo": "forca"}),
            Habilidade(nome="Aumento de Atributo", tipo="Poder de Guerreiro", escolhas_aplicadas={"atributo": "forca"}),
            Habilidade(nome="Aumento de Atributo", tipo="Poder de Guerreiro", escolhas_aplicadas={"atributo": "forca"}),
        ],
    )
    atualizar_ficha(f5)
    assert f5.atributos.forca == 4  # 2 base + 2 (3º bloqueado no 2º patamar)
