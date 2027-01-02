# -*- coding: utf-8 -*-
"""Fase 4 — Auditoria Exaustiva de Heróis de Arton.

Valida 100% das 14 classes variantes + Treinador (nv 1/5/10/15/20),
30 origens especiais, 5 raças novas, 36 distinções, 73 complicações,
186 equipamentos, scanner endurecido (683 itens, 0 lacunas),
deltas comportamentais e persistência round-trip (F5).
"""
import pytest

from src.dados_classes import DADOS_CLASSES
from src.dados_distincoes_herois import DADOS_DISTINCOES_HEROIS
from src.dados_equipamentos import DADOS_ARMADURAS, DADOS_ARMAS, DADOS_GERAIS
from src.dados_origens import DADOS_ORIGENS
from src.dados_regras_opcionais_herois import DADOS_COMPLICACOES
from src.dados_suplementos import FONTE_HEROIS
from src.models import (
    Atributos, Cabecalho, ClasseInfo, ComplicacaoPersonagem, Descricao,
    DistincaoPersonagem, Habilidade, Item, Magia, Personagem, Status,
)
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear, pertence_ao_livro
from src.regras.custo_magia import calcular_custo_magia
from src.regras.situacionais import id_toggle


def _ficha(raca: str = "Humano", classe: str = "Guerreiro", nivel: int = 5, origem: str = "") -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="Auditoria Heróis", raca=raca, origem=origem, nivel_total=nivel),
        atributos_base=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=2, sabedoria=3, carisma=2),
        atributos=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=2, sabedoria=3, carisma=2),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        descricao=Descricao(),
        status=Status(),
        suplementos_ativos=[FONTE_HEROIS],
    )


CLASSES_HEROIS = sorted(
    {k for k, v in DADOS_CLASSES.items() if pertence_ao_livro(v, FONTE_HEROIS)}
    | ({"Treinador"} if "Treinador" in DADOS_CLASSES else set())
)
ORIGENS_HEROIS = sorted(k for k, v in DADOS_ORIGENS.items() if pertence_ao_livro(v, FONTE_HEROIS))
RACAS_HEROIS = ["Duende", "Eiradaan", "Galokk", "Meio-Elfo", "Sátiro"]
ARMAS_HEROIS = sorted(k for k, v in DADOS_ARMAS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_HEROIS))
ARMADURAS_HEROIS = sorted(k for k, v in DADOS_ARMADURAS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_HEROIS))
GERAIS_HEROIS = sorted(k for k, v in DADOS_GERAIS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_HEROIS))


# ─── 1. TODAS AS 14 CLASSES VARIANTES + TREINADOR (NV 1/5/10/15/20) ──────────
@pytest.mark.parametrize("classe", CLASSES_HEROIS)
def test_herois_classe_progressao_exaustiva(classe):
    pv_prev, pm_prev = 0, 0
    for nv in (1, 5, 10, 15, 20):
        f = _ficha(classe=classe, nivel=nv)
        atualizar_ficha(f)
        assert f.status.pv.maximo >= pv_prev and f.status.pv.maximo > 0
        assert f.status.pm.maximo >= pm_prev and f.status.pm.maximo > 0
        pv_prev, pm_prev = f.status.pv.maximo, f.status.pm.maximo


# ─── 2. TODAS AS 30 ORIGENS E 5 RAÇAS DE HERÓIS DE ARTON ─────────────────────
@pytest.mark.parametrize("origem", ORIGENS_HEROIS)
def test_herois_origem_exaustiva(origem):
    f = _ficha(origem=origem, classe="Guerreiro", nivel=5)
    atualizar_ficha(f)
    assert f.status.pv.maximo > 0
    assert f.status.defesa.total >= 10


@pytest.mark.parametrize("raca", RACAS_HEROIS)
def test_herois_raca_exaustiva(raca):
    f = _ficha(raca=raca, classe="Guerreiro", nivel=5)
    atualizar_ficha(f)
    assert f.status.pv.maximo > 0
    assert f.status.deslocamento > 0


# ─── 3. TODAS AS 36 DISTINÇÕES, 73 COMPLICAÇÕES E 186 EQUIPAMENTOS ───────────
def test_herois_distincoes_e_complicacoes():
    assert len(DADOS_DISTINCOES_HEROIS) == 36
    assert len(DADOS_COMPLICACOES) >= 70
    for dist_nome in DADOS_DISTINCOES_HEROIS:
        f = _ficha(classe="Guerreiro", nivel=10)
        f.distincoes = [DistincaoPersonagem(nome=dist_nome, admitido=True)]
        atualizar_ficha(f)
        assert f.status.pv.maximo > 0
    for comp_nome in DADOS_COMPLICACOES:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.complicacoes = [ComplicacaoPersonagem(nome=comp_nome)]
        atualizar_ficha(f)
        assert f.status.pv.maximo > 0


def test_herois_todos_equipamentos():
    assert len(ARMAS_HEROIS) >= 35
    assert len(ARMADURAS_HEROIS) >= 14
    assert len(GERAIS_HEROIS) >= 130
    for nome in ARMAS_HEROIS:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.inventario.equipamentos = [Item(nome=nome, tipo="Arma", equipado=True)]
        atualizar_ficha(f)
        assert any(a.nome == nome for a in f.combate.ataques), f"Arma sem ataque: {nome}"
    for nome in ARMADURAS_HEROIS:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.inventario.equipamentos = [Item(nome=nome, tipo="Armadura", equipado=True)]
        atualizar_ficha(f)
        assert f.status.defesa.total >= 10
    for nome in GERAIS_HEROIS:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.inventario.equipamentos = [Item(nome=nome, tipo="Geral", equipado=True)]
        atualizar_ficha(f)
        assert f.inventario.carga_total >= 0


# ─── 4. SCANNER NUMÉRICO ENDURECIDO: ZERO LACUNAS EM HERÓIS ──────────────────
def test_herois_scanner_zero_lacunas():
    res = escanear(FONTE_HEROIS)
    assert res["total"] >= 680
    assert res["lacunas"] == [], f"Lacunas em Heróis de Arton: {res['lacunas']}"


# ─── 5. TESTES COMPORTAMENTAIS DE DELTA & PERSISTÊNCIA ROUND-TRIP ────────────
def test_herois_conforto_aco_ferreiro_militar_e_padeiro():
    # Conforto do Aço: +2 Defesa só com armadura pesada
    f = _ficha(classe="Guerreiro", nivel=5)
    f.habilidades.append(Habilidade(
        nome="Conforto do Aço", tipo="Poder de Raça",
        efeitos={"defesa_bonus_armadura_pesada": 2},
    ))
    atualizar_ficha(f)
    assert not any("Conforto do Aço" in k for k in f.status.defesa.detalhes)
    f.inventario.equipamentos = [Item(nome="Armadura completa", tipo="Armadura", equipado=True)]
    atualizar_ficha(f)
    assert any("Conforto do Aço" in k for k in f.status.defesa.detalhes)

    # Ferreiro Militar (+2 dano martelos/marretas) + Padeiro (+1 dano impacto)
    ff = _ficha(origem="Ferreiro Militar", classe="Guerreiro", nivel=5)
    ff.inventario.equipamentos = [Item(nome="Martelo de guerra", tipo="Arma", equipado=True)]
    atualizar_ficha(ff)
    atk_m = next(a for a in ff.combate.ataques if a.nome == "Martelo de guerra")
    assert "+2 dano" in (atk_m.especial or "")

    fp = _ficha(origem="Padeiro", classe="Guerreiro", nivel=5)
    fp.inventario.equipamentos = [Item(nome="Clava", tipo="Arma", equipado=True)]
    atualizar_ficha(fp)
    atk_c = next(a for a in fp.combate.ataques if a.nome == "Clava")
    assert "+1 dano" in (atk_c.especial or "")


def test_herois_toggles_combate_cd_e_round_trip():
    # Bravura Indômita (+2 ataque, +2 margem) + Parede de Escudos (+5 Def, RD 5) + Primeiro Sangue (+2 ataque, +2 passos)
    f = _ficha(classe="Guerreiro", nivel=5)
    f.classes.append(ClasseInfo(nome="Caçador", nivel=2))
    f.inventario.equipamentos = [
        Item(nome="Espada longa", tipo="Arma", equipado=True),
        Item(nome="Escudo pesado", tipo="Escudo", equipado=True),
    ]
    f.habilidades.extend([
        Habilidade(nome="Bravura Indômita", tipo="Poder de Combate"),
        Habilidade(nome="Parede de Escudos", tipo="Poder de Grupo"),
        Habilidade(nome="Primeiro Sangue", tipo="Poder de Caçador"),
    ])
    atualizar_ficha(f)
    def_off = f.status.defesa.total
    atq_off = int(next(a for a in f.combate.ataques if a.nome == "Espada longa").bonus_ataque)

    f.condicoes_ativas.extend([
        id_toggle("Bravura Indômita", "cercado"),
        id_toggle("Parede de Escudos", "parede"),
        id_toggle("Primeiro Sangue", "rodada_1"),
    ])
    atualizar_ficha(f)
    esp = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert f.status.defesa.total == def_off + 5
    assert "geral 5" in f.status.rd
    assert int(esp.bonus_ataque) == atq_off + 4
    assert esp.dano == "1d12+2"  # 1d8 -> +2 passos -> 1d12, +2 FOR
    assert esp.critico == "17/x2"

    # Força da Devoção (+1 CD a cada 2 concedidos) + Oráculo da Natureza (+2 CD, -2 PM)
    fc = _ficha(classe="Clérigo", nivel=5)
    fc.classes.append(ClasseInfo(nome="Druida", nivel=2))
    fc.habilidades.extend([
        Habilidade(nome="Força da Devoção", tipo="Poder de Clérigo"),
        Habilidade(nome="Oráculo da Natureza", tipo="Poder de Druida"),
        Habilidade(nome="Cura Gentil", tipo="Poder Concedido"),
        Habilidade(nome="Aura Restauradora", tipo="Poder Concedido"),
    ])
    fc.combate.magias.append(Magia(nome="Curar Ferimentos", circulo=1, tipo="Divina", escola="Evocação", custo_pm=1))
    atualizar_ficha(fc)
    cd_base = fc.combate.cd_magias
    assert any("Força da Devoção" in b.fonte for b in fc.combate.cd_magias_calc.fontes)

    fc.condicoes_ativas.append(id_toggle("Oráculo da Natureza", "imovel"))
    atualizar_ficha(fc)
    assert fc.combate.cd_magias == cd_base + 2
    assert calcular_custo_magia(fc, fc.combate.magias[0], aprimoramentos_pm=3).total == 2

    # Round-trip (F5) preservando toggles, complicação e distinção
    f.complicacoes = [ComplicacaoPersonagem(nome="Impulsivo")]
    f.distincoes = [DistincaoPersonagem(nome=next(iter(DADOS_DISTINCOES_HEROIS)), admitido=True)]
    atualizar_ficha(f)
    rec = atualizar_ficha(Personagem(**f.model_dump()))
    assert rec.complicacoes[0].nome == "Impulsivo"
    assert rec.distincoes[0].nome == f.distincoes[0].nome
    assert rec.status.defesa.total == def_off + 5
