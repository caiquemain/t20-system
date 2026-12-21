# -*- coding: utf-8 -*-
"""Testes completos de Multiclasse (T20 JdA v1.3 p. 33 & 97 + Heróis de Arton p. 22)."""
from src.dados_variantes_herois import validar_multiclasse_variante
from src.models import Atributos, Cabecalho, ClasseInfo, Personagem
from src.regras import atualizar_ficha


def _ficha(classes: list[ClasseInfo], raca: str = "Humano", attrs: Atributos | None = None, **kwargs) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(
            nome="TesteMC",
            raca=raca,
            nivel_total=sum(c.nivel for c in classes),
        ),
        classes=classes,
        atributos_base=attrs or Atributos(forca=0, destreza=0, constituicao=0, inteligencia=2, sabedoria=1, carisma=3),
        **kwargs,
    )


def test_arcanista_3_paladino_1_exemplo_oficial():
    """Exemplo oficial T20 JdA p. 33: Arcanista 3 / Paladino 1."""
    f = _ficha([
        ClasseInfo(nome="Arcanista", nivel=3, primaria=True, subclasse="Mago"),
        ClasseInfo(nome="Paladino", nivel=1, primaria=False),
    ])
    f = atualizar_ficha(f)

    # Nível total = soma das classes
    assert f.cabecalho.nivel_total == 4

    # PV: inicial Arcanista (8) + 2 níveis Arcanista (2*2=4) + 1 nível subsequente Paladino (5) = 17
    assert f.status.pv.maximo == 17

    # Proficiências: apenas de Arcanista (NÃO herda Marciais/Pesadas/Escudos de Paladino)
    profs_low = {p.lower() for p in f.status.proficiencias}
    assert not any("marcial" in p or "marciais" in p for p in profs_low)
    assert not any("pesada" in p for p in profs_low)
    assert not any("escudo" in p for p in profs_low)

    # Recebe habilidades de 1º nível de Paladino
    nomes_habs = {h.nome for h in f.habilidades}
    assert "Golpe Divino" in nomes_habs or "Código do Herói" in nomes_habs


def test_guerreiro_3_arcanista_mago_1_soma_int_pm_e_magias():
    f = _ficha(
        [
            ClasseInfo(nome="Guerreiro", nivel=3, primaria=True),
            ClasseInfo(nome="Arcanista", nivel=1, primaria=False, subclasse="Mago"),
        ],
        attrs=Atributos(forca=3, destreza=1, constituicao=2, inteligencia=4, sabedoria=0, carisma=0),
    )
    f = atualizar_ficha(f)

    # Guerreiro inicial (3 PM) + 2 nv Guerreiro (6) + 1 nv Arcanista (6) + INT (+4) = 19 PM
    assert f.status.pm.maximo == 19
    assert f.combate.circulo_maximo == 1
    assert f.combate.circulo_maximo_por_tipo == {"Arcana": 1}
    # Mago nv 1: 3 iniciais + 1 extra do Caminho do Mago = 4
    assert f.combate.limite_magias == 4
    # Mantém proficiências de Guerreiro
    profs_low = {p.lower() for p in f.status.proficiencias}
    assert any("marcia" in p for p in profs_low)


def test_feiticeiro_3_paladino_1_nao_duplica_car_nos_pm():
    f = _ficha(
        [
            ClasseInfo(nome="Arcanista", nivel=3, primaria=True, subclasse="Feiticeiro"),
            ClasseInfo(nome="Paladino", nivel=1, primaria=False),
        ],
        attrs=Atributos(forca=0, destreza=0, constituicao=0, inteligencia=0, sabedoria=0, carisma=4),
    )
    f = atualizar_ficha(f)

    # Arcanista (6 + 2*6 = 18) + Paladino (3) + CAR (4, UMA única vez) = 25 PM
    fontes_car = [b for b in f.status.pm_calc.fontes if "CAR" in b.fonte.upper()]
    assert len(fontes_car) == 1
    assert f.status.pm.maximo == 25


def test_mago_5_clerigo_3_soma_magias_e_circulos_por_tipo():
    f = _ficha(
        [
            ClasseInfo(nome="Arcanista", nivel=5, primaria=True, subclasse="Mago"),
            ClasseInfo(nome="Clérigo", nivel=3, primaria=False),
        ],
        attrs=Atributos(forca=0, destreza=0, constituicao=0, inteligencia=3, sabedoria=3, carisma=0),
    )
    f = atualizar_ficha(f)

    assert f.cabecalho.nivel_total == 8
    assert f.combate.circulo_maximo == 2
    assert f.combate.circulo_maximo_por_tipo == {"Arcana": 2, "Divina": 1}
    # Mago nv 5: 3 + 1 (Mago) + 4 (níveis 2..5) + 1 (2º círculo) = 9
    # Clérigo nv 3: 3 + 2 (níveis 2..3) = 5  (total 14)
    assert f.combate.limite_magias == 14
    assert f.combate.limite_magias_por_circulo[2] >= 1


def test_barbaro_2_guerreiro_4_nivel_classe_vs_personagem():
    f = _ficha([
        ClasseInfo(nome="Guerreiro", nivel=4, primaria=True),
        ClasseInfo(nome="Bárbaro", nivel=2, primaria=False),
    ])
    f = atualizar_ficha(f)

    # ½ nível em perícias usa nível total 6 (+3)
    assert f.pericias["Atletismo"].bonus_nivel == 3
    # Fúria usa nível de classe Bárbaro (2), não 6 (bônus base +2, não +3)
    if f.combate.furia_calc:
        assert f.combate.furia_calc["bonus"] == 2


def test_bloqueio_multiclasse_classe_basica_e_variante():
    assert not validar_multiclasse_variante(["Guerreiro", "Inovador"])["valido"]
    assert not validar_multiclasse_variante(["Arcanista", "Necromante"])["valido"]
    assert validar_multiclasse_variante(["Arcanista", "Paladino"])["valido"]
