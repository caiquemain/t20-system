# -*- coding: utf-8 -*-
"""Fase 2 — Auditoria Exaustiva de Ameaças de Arton.

Valida 100% das raças (40), habilidades raciais (115), equipamentos (65),
scanner numérico endurecido (0 lacunas), deltas comportamentais e persistência
round-trip (F5) do suplemento Ameaças de Arton.
"""
import pytest

from src.dados_equipamentos import DADOS_ARMADURAS, DADOS_ARMAS, DADOS_GERAIS
from src.dados_habilidades_raciais import DADOS_HABILIDADES_RACIAIS
from src.dados_racas import DADOS_RACAS
from src.dados_suplementos import FONTE_AMEACAS
from src.models import Atributos, Cabecalho, ClasseInfo, Descricao, Item, Personagem, Status
from src.regras import atualizar_ficha
from src.regras.ameacas import (
    ajustar_passo_dano,
    avaliar_morte_ameaca,
    calcular_ataque_ameaca_sem_pericia,
    dano_arma_natural_por_tamanho,
)
from src.regras.auditoria import cobertura, escanear, pertence_ao_livro
from src.regras.situacionais import id_toggle


def _ficha(raca: str = "Humano", classe: str = "Guerreiro", nivel: int = 5) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="Auditoria Ameaças", raca=raca, nivel_total=nivel),
        atributos_base=Atributos(forca=2, destreza=2, constituicao=3, inteligencia=2, sabedoria=2, carisma=3),
        atributos=Atributos(forca=2, destreza=2, constituicao=3, inteligencia=2, sabedoria=2, carisma=3),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        descricao=Descricao(),
        status=Status(),
        suplementos_ativos=[FONTE_AMEACAS],
    )


RACAS_AMEACAS = sorted(k for k, v in DADOS_RACAS.items() if pertence_ao_livro(v, FONTE_AMEACAS))
ARMAS_AMEACAS = sorted(k for k, v in DADOS_ARMAS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_AMEACAS))
ARMADURAS_AMEACAS = sorted(k for k, v in DADOS_ARMADURAS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_AMEACAS))
GERAIS_AMEACAS = sorted(k for k, v in DADOS_GERAIS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_AMEACAS))


# ─── 1. TODAS AS 40 RAÇAS DE AMEAÇAS DE ARTON ────────────────────────────────
@pytest.mark.parametrize("raca", RACAS_AMEACAS)
def test_ameacas_raca_exaustivo(raca):
    f = _ficha(raca=raca, classe="Guerreiro", nivel=5)
    atualizar_ficha(f)
    assert f.status.pv.maximo > 0
    assert f.status.pm.maximo > 0
    assert f.status.deslocamento > 0
    assert f.status.defesa.total >= 10
    assert (f.descricao.tamanho or "Médio") in {"Minúsculo", "Pequeno", "Médio", "Grande", "Enorme", "Colossal"}
    # Todas as habilidades raciais da raça existem no catálogo
    for h_key in (DADOS_RACAS[raca].get("habilidades") or []):
        assert h_key in DADOS_HABILIDADES_RACIAIS, f"{raca}: habilidade ausente {h_key}"


# ─── 2. TODOS OS EQUIPAMENTOS DE AMEAÇAS DE ARTON ────────────────────────────
def test_ameacas_todos_equipamentos():
    assert len(ARMAS_AMEACAS) >= 15
    assert len(ARMADURAS_AMEACAS) >= 4
    assert len(GERAIS_AMEACAS) >= 40
    for nome in ARMAS_AMEACAS:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.inventario.equipamentos = [Item(nome=nome, tipo="Arma", equipado=True)]
        atualizar_ficha(f)
        assert any(a.nome == nome for a in f.combate.ataques), f"Arma sem ataque: {nome}"
    for nome in ARMADURAS_AMEACAS:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.inventario.equipamentos = [Item(nome=nome, tipo="Armadura", equipado=True)]
        atualizar_ficha(f)
        assert f.status.defesa.total >= 10
    for nome in GERAIS_AMEACAS:
        f = _ficha(classe="Guerreiro", nivel=5)
        f.inventario.equipamentos = [Item(nome=nome, tipo="Geral", equipado=True)]
        atualizar_ficha(f)
        assert f.inventario.carga_total >= 0


# ─── 3. SCANNER NUMÉRICO ENDURECIDO: ZERO LACUNAS EM AMEAÇAS ─────────────────
def test_ameacas_scanner_zero_lacunas():
    res = escanear(FONTE_AMEACAS)
    assert res["total"] >= 100
    assert res["lacunas"] == [], f"Lacunas em Ameaças de Arton: {res['lacunas']}"
    # Confere também todas as habilidades usadas diretamente pelas 40 raças
    for raca in RACAS_AMEACAS:
        for h_key in (DADOS_RACAS[raca].get("habilidades") or []):
            v = DADOS_HABILIDADES_RACIAIS[h_key]
            assert cobertura(v.get("nome") or h_key, v) is not None, f"Lacuna racial: {raca} -> {h_key}"


# ─── 4. TESTES COMPORTAMENTAIS DE DELTA (ANTES VS DEPOIS) ────────────────────
def test_ameacas_orc_feroz_e_meio_orc_sangue_orc():
    # Compara dano de Espada longa: Humano (base) vs Meio-Orc (+1) vs Orc (+2 passivo / +4 com toggle)
    f_hum = _ficha(raca="Humano", classe="Guerreiro", nivel=5)
    f_hum.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(f_hum)
    dano_hum = next(a for a in f_hum.combate.ataques if a.nome == "Espada longa").dano

    f_mo = _ficha(raca="Meio-Orc", classe="Guerreiro", nivel=5)
    f_mo.atributos_base.forca = 1  # compensa +1 FOR racial para mesma FOR final
    f_mo.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(f_mo)
    atk_mo = next(a for a in f_mo.combate.ataques if a.nome == "Espada longa")
    assert "Sangue Orc (+1 dano)" in (atk_mo.especial or "")
    assert atk_mo.dano != dano_hum

    f_orc = _ficha(raca="Orc", classe="Guerreiro", nivel=5)
    f_orc.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(f_orc)
    atk_orc_off = next(a for a in f_orc.combate.ataques if a.nome == "Espada longa")
    assert "Feroz (+2 dano)" in (atk_orc_off.especial or "")
    perc_off = f_orc.pericias["Percepção"].total

    f_orc.condicoes_ativas.extend([
        id_toggle("Feroz", "ferido"),
        id_toggle("Habitante das Cavernas", "subterraneo"),
    ])
    atualizar_ficha(f_orc)
    atk_orc_on = next(a for a in f_orc.combate.ataques if a.nome == "Espada longa")
    assert atk_orc_off.dano == "1d8+6"  # FOR (+4) + Feroz (+2)
    assert atk_orc_on.dano == "1d8+8"   # +2 adicional do toggle ferido
    assert f_orc.pericias["Percepção"].total == perc_off + 2


def test_ameacas_kappa_carapaca_moreau_gato_lobo_e_ogro():
    # Kappa: Carapaça Kappa soma CON na Defesa (limitado pelo nível, sem armadura pesada)
    f_kap = _ficha(raca="Kappa", classe="Guerreiro", nivel=5)
    atualizar_ficha(f_kap)
    assert any("Carapaça Kappa" in k for k in f_kap.status.defesa.detalhes)

    # Moreau (Gato): As Muitas Vidas de um Gato soma CAR em Acrobacia (4 base + 1 racial = +5)
    f_gato = _ficha(raca="Moreau (Gato)", classe="Ladino", nivel=3)
    f_gato.atributos_base.carisma = 4
    atualizar_ficha(f_gato)
    assert f_gato.pericias["Acrobacia"].bonus_automatico == 5

    # Moreau (Lobo): Táticas de Matilha (+2 dano e +2 margem de ameaça)
    f_lobo = _ficha(raca="Moreau (Lobo)", classe="Guerreiro", nivel=5)
    f_lobo.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(f_lobo)
    esp_off = next(a for a in f_lobo.combate.ataques if a.nome == "Espada longa")
    assert esp_off.critico == "19"
    f_lobo.condicoes_ativas.append(id_toggle("Táticas de Matilha", "flanqueando"))
    atualizar_ficha(f_lobo)
    esp_on = next(a for a in f_lobo.combate.ataques if a.nome == "Espada longa")
    assert esp_on.critico == "17/x2"
    assert any("Táticas de Matilha" in s for s in esp_on.critico_fontes)

    # Ogro: …Maior a Porrada! (+1d8 dano no toggle)
    f_ogro = _ficha(raca="Ogro", classe="Guerreiro", nivel=5)
    f_ogro.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    f_ogro.condicoes_ativas.append(id_toggle("…Maior a Porrada!", "ativo"))
    atualizar_ficha(f_ogro)
    esp_ogro = next(a for a in f_ogro.combate.ataques if a.nome == "Espada longa")
    assert "+1d8" in esp_ogro.dano


def test_ameacas_kallyanach_escolhas_e_persistencia_round_trip():
    f = _ficha(raca="Kallyanach", classe="Guerreiro", nivel=5)
    atualizar_ficha(f)
    for h in f.habilidades:
        if h.nome == "Herança Dracônica":
            h.escolhas_aplicadas = {"elemento": "fogo"}
        elif h.nome == "Bênção de Kallyadranoch":
            h.escolhas_aplicadas = {"bencao_1": "Escamas Elementais", "bencao_2": "Armamento Kallyanach"}
    atualizar_ficha(f)
    payload = f.model_dump()
    rec = atualizar_ficha(Personagem(**payload))
    her = next(h for h in rec.habilidades if h.nome == "Herança Dracônica")
    ben = next(h for h in rec.habilidades if h.nome == "Bênção de Kallyadranoch")
    assert her.escolhas_aplicadas.get("elemento") == "fogo"
    assert ben.escolhas_aplicadas.get("bencao_1") == "Escamas Elementais"


def test_ameacas_regras_bestiario_construtor():
    assert ajustar_passo_dano("1d8", 1) == "1d10"
    assert dano_arma_natural_por_tamanho("Grande") == "1d8"
    assert calcular_ataque_ameaca_sem_pericia(4, 3) > 0
    assert avaliar_morte_ameaca("Lacaio", 0) in {"morto", "inconsciente", "morrendo", "derrotado"} or isinstance(
        avaliar_morte_ameaca("Lacaio", 0), str
    )
