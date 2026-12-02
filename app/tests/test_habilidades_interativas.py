"""Testes de habilidades interativas (Versiculário, Aspecto da Primavera), limpeza de metadados e mecânicas órfãs."""

from src.models import Personagem, Cabecalho, ClasseInfo, Atributos, Habilidade, Magia, Combate, Inventario
from src.regras import atualizar_ficha
from src.regras.custo_magia import calcular_custo_magia


def _ficha(classe="Frade", nivel=3, forca=0, destreza=0, constituicao=1, inteligencia=2, sabedoria=4, carisma=2, deus="", habilidades=None, magias=None):
    f = Personagem(
        cabecalho=Cabecalho(nome="Teste Hab", raca="Humano", origem="Acólito", deus=deus, nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(
            forca=forca, destreza=destreza, constituicao=constituicao,
            inteligencia=inteligencia, sabedoria=sabedoria, carisma=carisma,
        ),
        habilidades=habilidades or [],
        combate=Combate(magias=magias or []),
        inventario=Inventario(),
    )
    return atualizar_ficha(f)


def test_versiculario_nao_vaza_metadados_e_reduz_1_pm_em_aprimoramentos():
    curar = Magia(nome="Curar Ferimentos", circulo=1, escola="Evocação", custo_pm=1, descricao="Cura 2d8+2.")
    santuario = Magia(nome="Santuário", circulo=1, escola="Abjuração", custo_pm=1, descricao="Protege.")

    # 1. Sem escolhas: escolhas_aplicadas NÃO deve conter metadados crus de efeitos
    f_sem = _ficha(classe="Frade", nivel=3, inteligencia=2, magias=[curar, santuario])
    hab_v = next(h for h in f_sem.habilidades if h.nome == "Versiculário")
    assert "versiculario_pm_aprimoramento" not in (hab_v.escolhas_aplicadas or {})
    assert "versiculario_max_attr" not in (hab_v.escolhas_aplicadas or {})

    # 2. Preparando Curar Ferimentos no Versiculário
    hab_v.escolhas_aplicadas = {"magias_versiculario": ["Curar Ferimentos"]}
    f_com = atualizar_ficha(f_sem)

    # Sem aprimoramento (aprimoramentos_pm=0): custo permanece 1 PM (não reduz base)
    custo_base = calcular_custo_magia(f_com, curar, aprimoramentos_pm=0)
    assert custo_base.total == 1

    # Com aprimoramento (+2 PM): base 1 + aprim 2 - Versiculário 1 = 2 PM
    custo_aprim = calcular_custo_magia(f_com, curar, aprimoramentos_pm=2)
    assert custo_aprim.total == 2
    assert any("Versiculário" in x.fonte for x in custo_aprim.fontes)

    # Magia NÃO preparada no Versiculário não ganha desconto
    custo_outra = calcular_custo_magia(f_com, santuario, aprimoramentos_pm=2)
    assert custo_outra.total == 3


def test_aspecto_da_primavera_reduz_1_pm_nas_magias_escolhidas():
    bola = Magia(nome="Bola de Fogo", circulo=2, escola="Evocação", custo_pm=3, descricao="6d6 fogo.")
    hab_prim = Habilidade(
        nome="Aspecto da Primavera",
        tipo="Poder de Druida",
        fonte="Druida",
        efeitos={"reducao_pm_magias_escolhidas": {"qtd_atributo": "car", "minimo": 1, "valor": 1}},
        escolhas_aplicadas={"magias_aspecto_primavera": ["Bola de Fogo"]},
    )
    f = _ficha(classe="Druida", nivel=5, carisma=2, habilidades=[hab_prim], magias=[bola])
    custo = calcular_custo_magia(f, bola, aprimoramentos_pm=0)
    assert custo.total == 2  # 3 - 1
    assert any("Aspecto da Primavera" in x.fonte for x in custo.fontes)


def test_lider_energico_soma_carisma_em_iniciativa():
    f_sem = _ficha(classe="Nobre", nivel=3, destreza=1, carisma=4)
    ini_sem = f_sem.pericias["Iniciativa"].total

    hab_le = Habilidade(
        nome="Líder Enérgico",
        tipo="Poder de Nobre",
        fonte="Nobre",
        efeitos={"iniciativa_soma_car": True},
    )
    f_com = _ficha(classe="Nobre", nivel=3, destreza=1, carisma=4, habilidades=[hab_le])
    assert f_com.pericias["Iniciativa"].total == ini_sem + 4


def test_abencoar_arma_concede_proficiencia_arma_preferida_do_deus():
    hab_ab = Habilidade(
        nome="Abençoar Arma",
        tipo="Poder de Clérigo",
        fonte="Clérigo",
        efeitos={"proficiencia_arma_divindade": True},
    )
    f = _ficha(classe="Clérigo", nivel=2, deus="Khalmyr", habilidades=[hab_ab])
    assert "Espada longa" in (f.status.proficiencias or [])


def test_invencao_potente_registra_bonus_cd():
    hab_ip = Habilidade(
        nome="Invenção Potente",
        tipo="Poder de Inventor",
        fonte="Inventor",
        efeitos={"invencao_potente_cd": 2},
    )
    f = _ficha(classe="Inventor", nivel=3, habilidades=[hab_ip])
    assert any("Invenção Potente" in e for e in (f.status.efeitos_ativos or []))


def test_educacao_privilegiada_no_catalogo_de_escolhas():
    from src.dados_escolhas import PODERES_COM_ESCOLHA, montar_catalogo_escolhas
    assert "Educação Privilegiada" in PODERES_COM_ESCOLHA
    assert len(PODERES_COM_ESCOLHA["Educação Privilegiada"]) == 2
    cat = montar_catalogo_escolhas()
    assert "Educação Privilegiada" in cat["PODERES_COM_ESCOLHA"]
    assert len(cat["PODERES_COM_ESCOLHA"]["Educação Privilegiada"][0]["opcoes"]) > 0


def test_foco_em_magia_reduz_1_pm_cumulativo():
    hab_foco = Habilidade(
        nome="Foco em Magia",
        tipo="Poder Geral (Magia)",
        fonte="T20 JdA",
        efeitos={"foco_magia_reducao_pm": 1, "multiplo": True},
        escolhas_aplicadas={"magia": "Bola de Fogo"},
    )
    magia = Magia(nome="Bola de Fogo", circulo=2, escola="Evocação", tipo="Arcana", custo_pm=3)
    f = _ficha(classe="Arcanista", nivel=5, habilidades=[hab_foco])
    custo = calcular_custo_magia(f, magia, aprimoramentos_pm=0)
    assert custo.total == 2
    assert any("Foco em Magia" in src.fonte for src in custo.fontes)

