# -*- coding: utf-8 -*-
"""Testes do Lote A (v2.22.0): 9 Regras Opcionais de cálculo da ficha."""
from src.dados_regras_opcionais_herois import LISTA_REGRAS_OPCIONAIS
from src.models import Atributos, Cabecalho, ClasseInfo, Item, Personagem
from src.regras import atualizar_ficha
from src.regras.regras_opcionais_herois import gerar_atributos_metodo


def _ficha(classe="Guerreiro", nivel=5, **kwargs) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="TesteLoteA", raca="Humano", nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(forca=0, destreza=3, constituicao=1, inteligencia=0, sabedoria=0, carisma=0),
        **kwargs,
    )


def test_catalogo_regras_lote_a_atualizado():
    for slug in ("armas_leves_e_ageis", "mais_armas_ageis", "rd_combinada", "lancinante_revisado", "lesoes", "custo_de_vida", "devocao_ampla"):
        assert slug in LISTA_REGRAS_OPCIONAIS
        assert LISTA_REGRAS_OPCIONAIS[slug]["automatizada"] is True
    assert "dilacerante" in LISTA_REGRAS_OPCIONAIS["lancinante_revisado"]["descricao"].lower()


def test_gerar_atributos_metodo_heroica_e_demais():
    r_h = gerar_atributos_metodo("heroica", seed=42)
    assert r_h["metodo"] == "Heroica"
    assert len(r_h["valores"]) == 6
    assert r_h["valores"] == sorted(r_h["valores"], reverse=True)
    assert len(r_h["rolagens"]) == 6

    r_k = gerar_atributos_metodo("khalmyr")
    assert r_k["valores"] == [3, 3, 2, 1, 0, -1]

    r_n = gerar_atributos_metodo("nimb", seed=7)
    assert len(r_n["valores"]) == 6


def test_armas_leves_e_ageis_e_mais_armas_ageis():
    # Bordão não é ágil por padrão; com ambas as regras + DES selecionado, usa DES no ataque sem Acuidade
    f = _ficha(
        regras_opcionais_ativas=["armas_leves_e_ageis", "mais_armas_ageis"],
    )
    f.inventario.equipamentos = [
        Item(nome="Bordão", equipado=True, atributo_ataque="des")
    ]
    f = atualizar_ficha(f)
    atq = next(a for a in f.combate.ataques if a.nome == "Bordão")
    assert "Ágil (Mais Armas Ágeis)" in atq.especial
    assert "Armas Leves e Ágeis (DES ataque/dano)" in atq.especial
    assert int(atq.bonus_ataque) == f.pericias["Luta"].total + 3

    # Opt-in: desligadas, Bordão volta a usar FOR (0)
    f_off = _ficha(regras_opcionais_ativas=[])
    f_off.inventario.equipamentos = [
        Item(nome="Bordão", equipado=True, atributo_ataque="des")
    ]
    f_off = atualizar_ficha(f_off)
    atq_off = next(a for a in f_off.combate.ataques if a.nome == "Bordão")
    assert "Mais Armas Ágeis" not in atq_off.especial
    assert int(atq_off.bonus_ataque) == f_off.pericias["Luta"].total


def test_rd_combinada_soma_armadura_e_escudo():
    f_on = _ficha(regras_opcionais_ativas=["rd_combinada"])
    f_on.inventario.equipamentos = [
        Item(nome="Armadura completa", equipado=True, material_especial="Adamante"),
        Item(nome="Escudo pesado", equipado=True, material_especial="Adamante"),
    ]
    f_on = atualizar_ficha(f_on)
    assert "geral 7" in f_on.status.rd

    # Desligada: mantém entradas separadas (não soma para 7)
    f_off = _ficha(regras_opcionais_ativas=[])
    f_off.inventario.equipamentos = [
        Item(nome="Armadura completa", equipado=True, material_especial="Adamante"),
        Item(nome="Escudo pesado", equipado=True, material_especial="Adamante"),
    ]
    f_off = atualizar_ficha(f_off)
    assert "geral 7" not in f_off.status.rd
    assert "geral 5" in f_off.status.rd
    assert "geral 2" in f_off.status.rd


def test_lancinante_revisado_multiplica_dilacerante():
    f_on = _ficha(regras_opcionais_ativas=["lancinante_revisado"])
    f_on.inventario.equipamentos = [
        Item(nome="Machado de batalha", equipado=True, encantos=["Lancinante"]),
        Item(nome="Espada longa", equipado=True, encantos=["Lancinante"]),
    ]
    f_on = atualizar_ficha(f_on)
    mach = next(a for a in f_on.combate.ataques if a.nome == "Machado de batalha")
    esp = next(a for a in f_on.combate.ataques if a.nome == "Espada longa")
    assert "Lancinante Revisado (+30 dano em críticos)" in mach.especial
    assert "Lancinante Revisado (+20 dano em críticos)" in esp.especial

    # Desligada: texto padrão
    f_off = _ficha(regras_opcionais_ativas=[])
    f_off.inventario.equipamentos = [
        Item(nome="Machado de batalha", equipado=True, encantos=["Lancinante"]),
    ]
    f_off = atualizar_ficha(f_off)
    mach_off = next(a for a in f_off.combate.ataques if a.nome == "Machado de batalha")
    assert "Lancinante (crítico multiplica bônus numéricos)" in mach_off.especial


def test_lesoes_penalizam_todas_pericias():
    f_base = atualizar_ficha(_ficha(regras_opcionais_ativas=["lesoes"], lesoes_atuais=0))
    f_les = atualizar_ficha(_ficha(regras_opcionais_ativas=["lesoes"], lesoes_atuais=2))
    assert f_les.pericias["Luta"].total == f_base.pericias["Luta"].total - 4
    assert f_les.pericias["Percepção"].total == f_base.pericias["Percepção"].total - 4
    assert any("Lesões (2× –2)" in fp.fonte for fp in f_les.pericias["Luta"].calculo.fontes)

    # Desligada: ignora lesoes_atuais
    f_off = atualizar_ficha(_ficha(regras_opcionais_ativas=[], lesoes_atuais=3))
    assert f_off.pericias["Luta"].total == f_base.pericias["Luta"].total


def test_custo_de_vida_define_condicao_padrao_descanso():
    f_rico = atualizar_ficha(_ficha(regras_opcionais_ativas=["custo_de_vida"], custo_de_vida_nivel="rico"))
    assert f_rico.status.descanso_calc["condicao_padrao_custo_vida"] == "confortavel"

    f_lux = atualizar_ficha(_ficha(regras_opcionais_ativas=["custo_de_vida"], custo_de_vida_nivel="luxuoso"))
    assert f_lux.status.descanso_calc["condicao_padrao_custo_vida"] == "luxuosa"

    f_off = atualizar_ficha(_ficha(regras_opcionais_ativas=[], custo_de_vida_nivel="luxuoso"))
    assert f_off.status.descanso_calc["condicao_padrao_custo_vida"] is None
