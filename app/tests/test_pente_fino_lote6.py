# -*- coding: utf-8 -*-
"""Testes numéricos finais do Lote 6 do Pente-Fino (v2.20.0) — T20 JdA v1.3:
- Tabela 3-9 (p. 167): preços exatos dos 6 materiais especiais (incl. errata Matéria Vermelha & Mitral)
- Normalização de chaves de preço de materiais de Ameaças em /dados/equipamentos
- Todas as 14 classes JdA (PV inicial, PV/nível, PM/nível, proficiências, perícias iniciais e escolhas)
- Todas as 17 raças JdA (atributos, escolhas, deslocamento, tamanho)
- Tabela 3-1 (dinheiro inicial 1–20), Tabela 3-3 (44 armas), Tabela 3-5 (12 armaduras/escudos)
- Preços de melhorias e encantos, custo de PM de todas as magias por círculo
- Zero lacunas na auditoria para todos os 6 livros
"""
import asyncio

import pytest

from src.dados_classes import DADOS_CLASSES
from src.dados_equipamentos import (
    DADOS_ARMADURAS,
    DADOS_ARMAS,
    DADOS_MATERIAIS_ESPECIAIS,
    DINHEIRO_INICIAL_POR_NIVEL,
    PRECO_MELHORIAS,
)
from src.dados_magias import DADOS_MAGIAS
from src.dados_racas import DADOS_RACAS
from src.dados_recompensas import PRECO_ENCANTOS
from src.models import TamanhoEnum
from src.regras.auditoria import escanear
from src.routers.dados import get_equipamentos


def test_tabela_3_9_materiais_especiais_jda_v1_3():
    esperado = {
        "Aço-Rubi": {"Arma": 6000, "Armadura Leve": 3000, "Armadura Pesada": 6000, "Escudo": 3000, "Esotérico": 6000},
        "Adamante": {"Arma": 3000, "Armadura Leve": 6000, "Armadura Pesada": 18000, "Escudo": 6000, "Esotérico": 3000},
        "Gelo Eterno": {"Arma": 600, "Armadura Leve": 1500, "Armadura Pesada": 3000, "Escudo": 1500, "Esotérico": 3000},
        "Madeira Tollon": {"Arma": 1500, "Armadura Leve": None, "Armadura Pesada": None, "Escudo": 1500, "Esotérico": 1500},
        "Matéria Vermelha": {"Arma": 1500, "Armadura Leve": 6000, "Armadura Pesada": 18000, "Escudo": 6000, "Esotérico": 3000},
        "Mitral": {"Arma": 1500, "Armadura Leve": 1500, "Armadura Pesada": 12000, "Escudo": 1500, "Esotérico": 3000},
    }
    for mat, precos in esperado.items():
        assert DADOS_MATERIAIS_ESPECIAIS[mat]["precos"] == precos, f"Divergência em {mat}"


def test_normalizacao_materiais_ameacas_no_endpoint():
    eq = asyncio.run(get_equipamentos())
    mats = eq["materiais_especiais"]
    for mat in ("Casco de monstro", "Lanajuste", "Prata"):
        precos = mats[mat]["precos"]
        for tk in ("Arma", "Armadura Leve", "Armadura Pesada", "Escudo", "Esotérico"):
            assert tk in precos, f"Chave canônica {tk!r} ausente em {mat}"
    assert mats["Prata"]["precos"]["Arma"] == 600
    assert mats["Prata"]["precos"]["Esotérico"] == 400
    assert mats["Casco de monstro"]["precos"]["Armadura Pesada"] == 6000
    assert mats["Lanajuste"]["precos"]["Escudo"] == 1500


def test_14_classes_jda_v1_3_valores_oficiais():
    esperado = {
        "Arcanista": (8, 2, 6, [], ["Misticismo", "Vontade"], None, 2),
        "Bardo": (12, 3, 4, ["Armas Marciais"], ["Atuação", "Reflexos"], None, 6),
        "Bucaneiro": (16, 4, 3, ["Armas Marciais"], ["Reflexos"], ["Luta", "Pontaria"], 4),
        "Bárbaro": (24, 6, 3, ["Armas Marciais", "Escudos"], ["Fortitude", "Luta"], None, 4),
        "Cavaleiro": (20, 5, 3, ["Armas Marciais", "Armaduras Pesadas", "Escudos"], ["Fortitude", "Luta"], None, 2),
        "Caçador": (16, 4, 4, ["Armas Marciais", "Escudos"], ["Sobrevivência"], ["Luta", "Pontaria"], 6),
        "Clérigo": (16, 4, 5, ["Armaduras Pesadas", "Escudos"], ["Religião", "Vontade"], None, 2),
        "Druida": (16, 4, 4, ["Escudos"], ["Sobrevivência", "Vontade"], None, 4),
        "Guerreiro": (20, 5, 3, ["Armas Marciais", "Armaduras Pesadas", "Escudos"], ["Fortitude"], ["Luta", "Pontaria"], 2),
        "Inventor": (12, 3, 4, [], ["Ofício", "Vontade"], None, 4),
        "Ladino": (12, 3, 4, [], ["Ladinagem", "Reflexos"], None, 8),
        "Lutador": (20, 5, 3, [], ["Fortitude", "Luta"], None, 4),
        "Nobre": (16, 4, 4, ["Armas Marciais", "Armaduras Pesadas", "Escudos"], ["Vontade"], ["Diplomacia", "Intimidação"], 4),
        "Paladino": (20, 5, 3, ["Armas Marciais", "Armaduras Pesadas", "Escudos"], ["Luta", "Vontade"], None, 2),
    }
    for nome, (pv_ini, pv_niv, pm_niv, profs, p_ini, p_fix, p_esc) in esperado.items():
        c = DADOS_CLASSES[nome]
        assert c["pv_inicial"] == pv_ini, nome
        assert c["pv_nivel"] == pv_niv, nome
        assert c["pm_nivel"] == pm_niv, nome
        assert c["proficiencias"] == profs, nome
        assert c["pericias_iniciais"] == p_ini, nome
        assert c.get("pericias_fixas_selecao") == p_fix, nome
        assert c["pericias_escolha"] == p_esc, nome


def test_racas_jda_v1_3_tabela_1_2():
    esperado = {
        "Humano": ({}, 3, 9, TamanhoEnum.MEDIO),
        "Anão": ({"con": 2, "sab": 1, "des": -1}, None, 6, TamanhoEnum.MEDIO),
        "Dahllan": ({"sab": 2, "des": 1, "int": -1}, None, 9, TamanhoEnum.MEDIO),
        "Elfo": ({"int": 2, "des": 1, "con": -1}, None, 12, TamanhoEnum.MEDIO),
        "Goblin": ({"des": 2, "int": 1, "car": -1}, None, 9, TamanhoEnum.PEQUENO),
        "Lefou": ({"car": -1}, 3, 9, TamanhoEnum.MEDIO),
        "Minotauro": ({"for": 2, "con": 1, "sab": -1}, None, 9, TamanhoEnum.MEDIO),
        "Qareen": ({"car": 2, "int": 1, "sab": -1}, None, 9, TamanhoEnum.MEDIO),
        "Golem": ({"for": 2, "con": 1, "car": -1}, None, 6, TamanhoEnum.MEDIO),
        "Hynne": ({"des": 2, "car": 1, "for": -1}, None, 6, TamanhoEnum.PEQUENO),
        "Kliren": ({"int": 2, "car": 1, "for": -1}, None, 9, TamanhoEnum.MEDIO),
        "Medusa": ({"des": 2, "car": 1}, None, 9, TamanhoEnum.MEDIO),
        "Osteon": ({"con": -1}, 3, 9, TamanhoEnum.MEDIO),
        "Sereia/Tritão": ({}, 3, 9, TamanhoEnum.MEDIO),
        "Sílfide": ({"car": 2, "des": 1, "for": -2}, None, 9, TamanhoEnum.MINUSCULO),
        "Suraggel (Aggelus)": ({"sab": 2, "car": 1}, None, 9, TamanhoEnum.MEDIO),
        "Suraggel (Sulfure)": ({"des": 2, "int": 1}, None, 9, TamanhoEnum.MEDIO),
        "Trog": ({"con": 2, "for": 1, "int": -1}, None, 9, TamanhoEnum.MEDIO),
    }
    for nome, (attrs, esc, desl, tam) in esperado.items():
        r = DADOS_RACAS[nome]
        assert r["attrs"] == attrs, nome
        assert r.get("escolhas") == esc, nome
        assert r["deslocamento"] == desl, nome
        assert r["tamanho"] == tam, nome


def test_tabelas_equipamentos_melhorias_encantos_e_magias():
    assert DINHEIRO_INICIAL_POR_NIVEL == {
        1: "4d6", 2: 300, 3: 600, 4: 1000, 5: 2000,
        6: 3000, 7: 5000, 8: 7000, 9: 10000, 10: 13000,
        11: 19000, 12: 27000, 13: 36000, 14: 49000, 15: 66000,
        16: 88000, 17: 110000, 18: 150000, 19: 200000, 20: 260000,
    }
    assert sum(1 for v in DADOS_ARMAS.values() if v.get("fonte", "T20 JdA") == "T20 JdA") == 44
    assert sum(1 for v in DADOS_ARMADURAS.values() if v.get("fonte", "T20 JdA") == "T20 JdA") == 12
    assert [PRECO_MELHORIAS[i]["aumento_preco"] for i in (1, 2, 3, 4)] == [300, 3000, 9000, 18000]
    assert [PRECO_ENCANTOS[i]["aumento_preco"] for i in (1, 2, 3)] == [18000, 36000, 72000]

    custo_por_circulo = {1: 1, 2: 3, 3: 6, 4: 10, 5: 15}
    for nome, m in DADOS_MAGIAS.items():
        c = m.get("circulo")
        pm = m.get("custo_pm")
        assert c in custo_por_circulo, f"Círculo inválido em {nome}: {c}"
        if pm is not None:
            assert pm == custo_por_circulo[c], f"Custo PM divergente em {nome}: {pm} vs {custo_por_circulo[c]}"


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
