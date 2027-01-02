# -*- coding: utf-8 -*-
"""Testes do sistema de Encantos Mágicos (T20 JdA Cap. 8 + Heróis de Arton Cap. 3)."""
import asyncio

from src.models import (
    Atributos,
    Cabecalho,
    ClasseInfo,
    Habilidade,
    Inventario,
    Item,
    Personagem,
)
from src.regras import atualizar_ficha
from src.routers.dados import get_equipamentos


def _ficha(classe="Guerreiro", nivel=5, forca=3, destreza=2, equipamentos=None, habilidades=None):
    f = Personagem(
        cabecalho=Cabecalho(nome="Teste Encantos", raca="Humano", origem="Soldado", nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(forca=forca, destreza=destreza, constituicao=2, inteligencia=2, sabedoria=2, carisma=2),
        inventario=Inventario(equipamentos=equipamentos or []),
        habilidades=habilidades or [],
    )
    return atualizar_ficha(f)


def test_endpoint_equipamentos_expoe_encantos_e_precos():
    data = asyncio.run(get_equipamentos())
    assert "encantos" in data and "preco_encantos" in data
    enc = data["encantos"]
    assert len(enc["armas"]) >= 50
    assert len(enc["armaduras_escudos"]) >= 45
    assert len(enc["esotericos"]) >= 26
    assert len(enc["acessorios"]) >= 8
    assert enc["armas"]["Magnífica"]["conta_como"] == 2
    assert enc["armas"]["Magnífica"]["prerequisito"] == "Formidável"
    assert data["preco_encantos"][1]["aumento_preco"] == 18000
    assert data["preco_encantos"][3]["aumento_preco"] == 72000


def test_encantos_arma_formidavel_magnifica_energetica_e_elementais():
    espada_base = Item(nome="Espada longa", tipo="Arma", equipado=True)
    f_base = _ficha(equipamentos=[espada_base])
    atq_base = next(a for a in f_base.combate.ataques if a.nome == "Espada longa")
    b_base = int(atq_base.bonus_ataque)

    espada_form = Item(
        nome="Espada longa", tipo="Arma", equipado=True,
        encantos=["Formidável", "Flamejante", "Tumular"],
    )
    f_form = _ficha(equipamentos=[espada_form])
    atq_form = next(a for a in f_form.combate.ataques if a.nome == "Espada longa")
    assert int(atq_form.bonus_ataque) == b_base + 2
    assert "+1d6" in atq_form.dano and "+1d8" in atq_form.dano
    assert atq_form.dano.endswith("+5")  # FOR (+3) + Formidável (+2)

    espada_mag = Item(
        nome="Espada longa", tipo="Arma", equipado=True,
        encantos=["Formidável", "Magnífica"],
    )
    f_mag = _ficha(equipamentos=[espada_mag])
    atq_mag = next(a for a in f_mag.combate.ataques if a.nome == "Espada longa")
    assert int(atq_mag.bonus_ataque) == b_base + 4  # Magnífica substitui Formidável (+4, não +6)
    assert atq_mag.dano.endswith("+7")  # FOR (+3) + Magnífica (+4)

    espada_ener = Item(
        nome="Espada longa", tipo="Arma", equipado=True,
        encantos=["Formidável", "Energética"],
    )
    f_ener = _ficha(equipamentos=[espada_ener])
    atq_ener = next(a for a in f_ener.combate.ataques if a.nome == "Espada longa")
    assert int(atq_ener.bonus_ataque) == b_base + 4
    assert atq_ener.tipo == "Essência"


def test_ameacadora_dobra_margem_antes_de_precisa_e_lancinante():
    # Espada longa: base 19-20 (faixa 2). Ameaçadora dobra p/ 17-20 (+2); Precisa soma +1 -> 16-20.
    espada = Item(
        nome="Espada longa", tipo="Arma", equipado=True,
        melhorias=["Precisa"],
        encantos=["Ameaçadora", "Dilacerante", "Lancinante"],
    )
    f = _ficha(equipamentos=[espada])
    atq = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atq.critico.startswith("16")
    assert "Lancinante" in atq.especial


def test_encantos_defesa_rd_pericias_e_compacto():
    f_sem = _ficha(equipamentos=[
        Item(nome="Couraça", tipo="Armadura", equipado=True),
        Item(nome="Espada longa", tipo="Arma", equipado=True),
    ])
    def_sem = f_sem.status.defesa.total
    fort_sem = f_sem.pericias["Fortitude"].total
    furt_sem = f_sem.pericias["Furtividade"].total

    f_com = _ficha(equipamentos=[
        Item(
            nome="Couraça", tipo="Armadura", equipado=True,
            encantos=["Defensor", "Guardião", "Invulnerável", "Opaco", "Protetor", "Sombrio"],
        ),
        Item(nome="Espada longa", tipo="Arma", equipado=True, encantos=["Defensora"]),
        Item(nome="Mochila", tipo="Geral", espaco=2, encantos=["Compacto"]),
    ])
    # Guardião (+4) + Defensora (+2) = +6 Defesa
    assert f_com.status.defesa.total == def_sem + 6
    # Protetor (+2 Fort/Ref/Von) e Sombrio (+5 Furtividade)
    assert f_com.pericias["Fortitude"].total == fort_sem + 2
    assert f_com.pericias["Furtividade"].total == furt_sem + 5
    # Invulnerável (RD 5 armadura) + Opaco (RD fogo/frio/ácido/eletricidade 10)
    rd_txt = " ".join(f_com.status.rd or []).lower()
    assert "5" in rd_txt and "fogo 10" in rd_txt
    # Compacto: Mochila ocupa 0 espaços (carga igual sem ela)
    assert f_com.inventario.carga_total == f_sem.inventario.carga_total


def test_encanto_esoterico_majestoso_aumenta_cd():
    hab_magias = Habilidade(nome="Magias", tipo="Habilidade de Classe", fonte="Arcanista")
    f_sem = _ficha(classe="Arcanista", nivel=5, habilidades=[hab_magias], equipamentos=[
        Item(nome="Varinha arcana", tipo="Geral", equipado=True),
    ])
    f_com = _ficha(classe="Arcanista", nivel=5, habilidades=[hab_magias], equipamentos=[
        Item(nome="Varinha arcana", tipo="Geral", equipado=True, encantos=["Majestoso"]),
    ])
    assert f_com.combate.cd_magias == f_sem.combate.cd_magias + 2


def test_melhorias_suplementos_normalizadas_e_sub_escolhas():
    from src.models import Magia
    from src.regras.custo_magia import calcular_custo_magia

    data = asyncio.run(get_equipamentos())
    # Todas as 48 melhorias devem ter categorias populadas (incluindo Heróis, Deuses e Ameaças)
    for nome_m, info_m in data["melhorias"].items():
        assert len(info_m.get("categorias") or []) > 0, f"Melhoria sem categorias: {nome_m}"
    assert "Penetrante" in data["melhorias"] and "Arma" in data["melhorias"]["Penetrante"]["categorias"]
    assert "Guarda" in data["melhorias"] and "Arma" in data["melhorias"]["Guarda"]["categorias"]

    f_sem = _ficha(equipamentos=[
        Item(nome="Espada longa", tipo="Arma", equipado=True),
        Item(nome="Varinha arcana", tipo="Geral", equipado=True),
    ])
    f_com = _ficha(equipamentos=[
        Item(
            nome="Espada longa", tipo="Arma", equipado=True,
            melhorias=["Injeção alquímica", "Guarda", "Inscrito"],
            encantos=["Anticriatura"],
            opcoes_melhorias={"Injeção alquímica": "Fogo alquímico", "Anticriatura": "Mortos-vivos"},
        ),
        Item(
            nome="Varinha arcana", tipo="Geral", equipado=True,
            melhorias=["Harmonizado"],
            encantos=["Ajudante"],
            opcoes_melhorias={"Harmonizado": "Bola de Fogo", "Ajudante": "Misticismo"},
        ),
    ])
    atq = next(a for a in f_com.combate.ataques if a.nome == "Espada longa")
    assert "Injeção alquímica (Fogo alquímico)" in atq.especial
    assert "Encanto: Anticriatura (Mortos-vivos)" in atq.especial
    assert f_com.status.defesa.total == f_sem.status.defesa.total + 1  # Guarda
    assert f_com.pericias["Fortitude"].total == f_sem.pericias["Fortitude"].total + 1  # Inscrito
    assert f_com.pericias["Misticismo"].total == f_sem.pericias["Misticismo"].total + 2  # Ajudante

    magia = Magia(nome="Bola de Fogo", circulo=2, escola="Evocação", tipo="Arcana", custo_pm=3)
    assert calcular_custo_magia(f_com, magia).total == 2  # Harmonizado (-1 PM)

