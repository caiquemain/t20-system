"""Testes de melhorias, materiais especiais e regras de carga/equipamento inicial (T20 JdA p.140-141, 164-167)."""

from src.models import Personagem, Cabecalho, ClasseInfo, Atributos, Inventario, Dinheiro, Item
from src.regras import atualizar_ficha
from src.regras.inventario import calcular_penalidade_armadura, espacos_item
from src.regras.custo_magia import calcular_limite_pm_magia


def _ficha_base(classe="Guerreiro", nivel=5, forca=2, destreza=3, inteligencia=3, itens=None, dinheiro=None):
    ficha = Personagem(
        cabecalho=Cabecalho(nome="Teste Equip", raca="Humano", origem="Soldado", nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(
            forca=forca, destreza=destreza, constituicao=1,
            inteligencia=inteligencia, sabedoria=1, carisma=1,
        ),
        inventario=Inventario(
            equipamentos=itens or [],
            dinheiro=dinheiro or Dinheiro(),
        ),
    )
    return atualizar_ficha(ficha)


def test_mochila_traje_zero_espacos_e_moedas_1000_por_espaco():
    f = _ficha_base(
        forca=0,
        itens=[
            Item(nome="Mochila", qtd=1, espaco=0, equipado=False),
            Item(nome="Traje de viajante", qtd=1, espaco=0, equipado=False),
            Item(nome="Saco de dormir", qtd=1, espaco=1, equipado=False),
            Item(nome="Bálsamo restaurador", qtd=1, espaco=0.5, equipado=False),
            Item(nome="Essência de mana", qtd=1, espaco=0.5, equipado=False),
        ],
        dinheiro=Dinheiro(tl=500, tp=1500, to=500),  # 2500 moedas = 2 espaços
    )
    assert espacos_item(f.inventario.equipamentos[0]) == 0.0
    assert espacos_item(f.inventario.equipamentos[1]) == 0.0
    assert f.inventario.carga_total == 1 + 1 + 2  # Saco (1) + 2x0.5 (1) + 2500 moedas (2)


def test_discreto_e_mitral_reduzem_espaco_minimo_1():
    armadura_normal = Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True)
    armadura_discreta = Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, melhorias=["Discreto"])
    armadura_mitral = Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, material_especial="Mitral")
    adaga_mitral = Item(nome="Adaga", qtd=1, espaco=1, equipado=True, material_especial="Mitral")

    assert espacos_item(armadura_normal) == 5.0
    assert espacos_item(armadura_discreta) == 4.0
    assert espacos_item(armadura_mitral) == 4.0
    assert espacos_item(adaga_mitral) == 1.0  # mínimo 1


def test_melhorias_arma_ataque_dano_critico():
    base = _ficha_base(itens=[Item(nome="Espada longa", qtd=1, espaco=1, equipado=True)])
    atq_base = next(a for a in base.combate.ataques if a.nome == "Espada longa")
    bonus_base = int(atq_base.bonus_ataque.replace("+", ""))

    melhorada = _ficha_base(itens=[
        Item(
            nome="Espada longa",
            qtd=1,
            espaco=1,
            equipado=True,
            melhorias=["Certeira", "Pungente", "Cruel", "Atroz"],
        ),
    ])
    atq_mel = next(a for a in melhorada.combate.ataques if a.nome == "Espada longa")
    assert int(atq_mel.bonus_ataque.replace("+", "")) == bonus_base + 2
    assert atq_mel.dano == "1d8+4"  # FOR (+2) + Atroz (+2 dano)

    crit = _ficha_base(itens=[
        Item(
            nome="Espada longa",
            qtd=1,
            espaco=1,
            equipado=True,
            melhorias=["Precisa", "Material especial"],
            material_especial="Mitral",
        ),
    ])
    atq_crit = next(a for a in crit.combate.ataques if a.nome == "Espada longa")
    assert atq_crit.critico == "17/x2"  # Base 19 -> Precisa (18) + Mitral (17)

    macica = _ficha_base(itens=[
        Item(nome="Espada longa", qtd=1, espaco=1, equipado=True, melhorias=["Maciça"]),
    ])
    atq_mac = next(a for a in macica.combate.ataques if a.nome == "Espada longa")
    assert atq_mac.critico == "19/x3"


def test_materiais_especiais_arma():
    adamante = _ficha_base(itens=[
        Item(nome="Espada longa", qtd=1, espaco=1, equipado=True, material_especial="Adamante"),
    ])
    atq_ad = next(a for a in adamante.combate.ataques if a.nome == "Espada longa")
    assert atq_ad.dano.startswith("1d10")  # 1d8 -> 1d10

    gelo = _ficha_base(itens=[
        Item(nome="Espada longa", qtd=1, espaco=1, equipado=True, material_especial="Gelo Eterno"),
    ])
    atq_ge = next(a for a in gelo.combate.ataques if a.nome == "Espada longa")
    assert atq_ge.dano == "1d8+4"  # FOR (+2) + Gelo Eterno (+2 dano de frio)

    mv = _ficha_base(itens=[
        Item(nome="Espada longa", qtd=1, espaco=1, equipado=True, material_especial="Matéria Vermelha"),
    ])
    atq_mv = next(a for a in mv.combate.ataques if a.nome == "Espada longa")
    assert "+1d6" in atq_mv.dano


def test_melhorias_e_materiais_armadura_pesada():
    # Armadura completa: Def +10, Pen -5, Desloc -3m, sem DES
    base = _ficha_base(destreza=3, itens=[
        Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True),
    ])
    assert base.status.defesa.total == 20  # 10 + 10
    assert base.status.deslocamento == 6  # 9 - 3
    assert calcular_penalidade_armadura(base) == 5

    # Reforçada (+1 Def, +1 pen) + Selada (+1 Fort/Ref/Von)
    ref_sel = _ficha_base(destreza=3, itens=[
        Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, melhorias=["Reforçada", "Selada"]),
    ])
    assert ref_sel.status.defesa.total == 21
    assert calcular_penalidade_armadura(ref_sel) == 6
    assert ref_sel.pericias["Fortitude"].total == base.pericias["Fortitude"].total + 1
    assert ref_sel.pericias["Reflexos"].total == base.pericias["Reflexos"].total + 1
    assert ref_sel.pericias["Vontade"].total == base.pericias["Vontade"].total + 1

    # Delicada (+1 DES na Defesa) + Sob medida (-2 pen)
    del_sob = _ficha_base(destreza=3, itens=[
        Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, melhorias=["Delicada", "Ajustada", "Sob medida"]),
    ])
    assert del_sob.status.defesa.total == 21  # 10 + 10 + 1 DES
    assert calcular_penalidade_armadura(del_sob) == 3  # 5 - 2

    # Mitral: sem penalidade de deslocamento, -2 pen, até +2 DES na Defesa
    mitral = _ficha_base(destreza=3, itens=[
        Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, material_especial="Mitral"),
    ])
    assert mitral.status.defesa.total == 22  # 10 + 10 + 2 DES
    assert mitral.status.deslocamento == 9  # sem -3m
    assert calcular_penalidade_armadura(mitral) == 3  # 5 - 2

    # Adamante (RD 5 pesada) & Gelo Eterno (fogo 10 pesada)
    adamante = _ficha_base(itens=[
        Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, material_especial="Adamante"),
    ])
    assert any("geral 5" in r.lower() for r in (adamante.status.rd or []))

    gelo = _ficha_base(itens=[
        Item(nome="Armadura completa", qtd=1, espaco=5, equipado=True, material_especial="Gelo Eterno"),
    ])
    assert any("fogo 10" in r.lower() for r in (gelo.status.rd or []))


def test_melhorias_esoterico_e_pericias_sociais():
    base = _ficha_base(classe="Arcanista", nivel=5, inteligencia=4, itens=[
        Item(nome="Cajado arcano", qtd=1, espaco=2, equipado=True),
    ])
    mel = _ficha_base(classe="Arcanista", nivel=5, inteligencia=4, itens=[
        Item(
            nome="Cajado arcano",
            qtd=1,
            espaco=2,
            equipado=True,
            melhorias=["Vigilante", "Poderoso", "Canalizador", "Banhado a ouro"],
        ),
    ])
    assert mel.status.defesa.total == base.status.defesa.total + 2
    assert mel.combate.cd_magias == base.combate.cd_magias + 1
    assert mel.combate.limite_pm_magia == base.combate.limite_pm_magia + 1
    assert calcular_limite_pm_magia(mel)["limite"] == calcular_limite_pm_magia(base)["limite"] + 1
    assert mel.pericias["Diplomacia"].total == base.pericias["Diplomacia"].total + 2

    macabro = _ficha_base(classe="Guerreiro", itens=[
        Item(nome="Espada longa", qtd=1, espaco=1, equipado=True, melhorias=["Macabro", "Cravejado de gemas"]),
    ])
    base_g = _ficha_base(classe="Guerreiro", itens=[
        Item(nome="Espada longa", qtd=1, espaco=1, equipado=True),
    ])
    assert macabro.pericias["Intimidação"].total == base_g.pericias["Intimidação"].total + 2
    assert macabro.pericias["Diplomacia"].total == base_g.pericias["Diplomacia"].total - 2
    assert macabro.pericias["Enganação"].total == base_g.pericias["Enganação"].total + 2
