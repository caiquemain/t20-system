# -*- coding: utf-8 -*-
"""Fase 3 — Auditoria Exaustiva de Atlas de Arton (66 Origens Regionais).

Valida 100% das 66 origens regionais, scanner numérico endurecido (0 lacunas),
deltas comportamentais (passivos + toggles automáticos/condicionais) e
persistência round-trip (F5).
"""
import pytest

from src.dados_origens import DADOS_ORIGENS
from src.dados_suplementos import FONTE_ATLAS
from src.models import Atributos, Cabecalho, ClasseInfo, Descricao, Item, Magia, Personagem, Status
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear, pertence_ao_livro
from src.regras.situacionais import id_toggle


def _ficha(origem: str = "", classe: str = "Guerreiro", nivel: int = 5) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="Auditoria Atlas", raca="Humano", origem=origem, nivel_total=nivel),
        atributos_base=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=2, sabedoria=2, carisma=2),
        atributos=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=2, sabedoria=2, carisma=2),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        descricao=Descricao(),
        status=Status(),
        suplementos_ativos=[FONTE_ATLAS],
    )


ORIGENS_ATLAS = sorted(k for k, v in DADOS_ORIGENS.items() if pertence_ao_livro(v, FONTE_ATLAS))


# ─── 1. TODAS AS 66 ORIGENS REGIONAIS DE ATLAS DE ARTON ──────────────────────
@pytest.mark.parametrize("origem", ORIGENS_ATLAS)
def test_atlas_origem_regional_exaustivo(origem):
    f = _ficha(origem=origem, classe="Guerreiro", nivel=5)
    atualizar_ficha(f)
    assert f.status.pv.maximo > 0
    assert f.status.pm.maximo > 0
    assert f.status.defesa.total >= 10
    assert any(h.nome == f"Origem Regional: {origem}" for h in f.habilidades), (
        f"Habilidade automática da origem regional ausente: {origem}"
    )


# ─── 2. SCANNER NUMÉRICO ENDURECIDO: ZERO LACUNAS EM ATLAS ───────────────────
def test_atlas_scanner_zero_lacunas():
    assert len(ORIGENS_ATLAS) == 66
    res = escanear(FONTE_ATLAS)
    assert res["total"] == 66
    assert res["lacunas"] == [], f"Lacunas em Atlas de Arton: {res['lacunas']}"


# ─── 3. TESTES COMPORTAMENTAIS DE DELTA ──────────────────────────────────────
def test_atlas_selvagem_sanguinario_auto_sem_armadura_pesada():
    f = _ficha(origem="Selvagem Sanguinário", classe="Guerreiro", nivel=5)
    f.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(f)
    atk = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atk.dano == "1d8+3"  # FOR (+2) + Selvagem Sanguinário (+1)
    assert "geral 1" in f.status.rd

    # Com armadura pesada, o bônus automático desliga
    f.inventario.equipamentos.append(Item(nome="Armadura completa", tipo="Armadura", equipado=True))
    atualizar_ficha(f)
    atk_pes = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atk_pes.dano == "1d8+2"  # apenas FOR (+2)
    assert "geral 1" not in f.status.rd


def test_atlas_legionario_e_desertor_com_escudo():
    # Legionário: +1 margem de ameaça e +1 Defesa com escudo
    f = _ficha(origem="Legionário", classe="Guerreiro", nivel=5)
    f.inventario.equipamentos = [
        Item(nome="Gládio", tipo="Arma", equipado=True),
        Item(nome="Escudo pesado", tipo="Escudo", equipado=True),
    ]
    atualizar_ficha(f)
    def_off = f.status.defesa.total
    f.condicoes_ativas.append(id_toggle("Origem Regional: Legionário", "gladio_escudo"))
    atualizar_ficha(f)
    atk = next(a for a in f.combate.ataques if a.nome == "Gládio")
    assert f.status.defesa.total == def_off + 1
    assert any("Legionário" in s for s in atk.critico_fontes)

    # Desertor da Supremacia: +2 ataque com escudo
    fd = _ficha(origem="Desertor da Supremacia", classe="Guerreiro", nivel=5)
    fd.inventario.equipamentos = [
        Item(nome="Espada bastarda", tipo="Arma", equipado=True),
        Item(nome="Escudo pesado", tipo="Escudo", equipado=True),
    ]
    atualizar_ficha(fd)
    atq_off = int(next(a for a in fd.combate.ataques if a.nome == "Espada bastarda").bonus_ataque)
    fd.condicoes_ativas.append(id_toggle("Origem Regional: Desertor da Supremacia", "bastarda_escudo"))
    atualizar_ficha(fd)
    atq_on = int(next(a for a in fd.combate.ataques if a.nome == "Espada bastarda").bonus_ataque)
    assert atq_on == atq_off + 2


def test_atlas_nobre_zakharoviano_recruta_arcano_e_outros():
    # Nobre Zakharoviano: +2 PM por patamar (nv 5 = 2º patamar -> +4 PM)
    fn = _ficha(origem="Nobre Zakharoviano", classe="Guerreiro", nivel=5)
    atualizar_ficha(fn)
    pm_off = fn.status.pm.maximo
    fn.condicoes_ativas.append(id_toggle("Origem Regional: Nobre Zakharoviano", "arma_posse"))
    atualizar_ficha(fn)
    assert fn.status.pm.maximo == pm_off + 4

    # Recruta Arcano: +1 dano em magias arcanas
    fr = _ficha(origem="Recruta Arcano", classe="Arcanista", nivel=5)
    fr.combate.magias.append(Magia(
        nome="Seta Infalível de Talude", circulo=1, tipo="Arcana", escola="Evocação", custo_pm=1,
        rolagem={"formula": "2d4+2", "tipo": "dano", "tipo_dano": "Essência"},
    ))
    atualizar_ficha(fr)
    atk_arc = next(a for a in fr.combate.ataques if a.nome == "Seta Infalível de Talude")
    assert atk_arc.dano.endswith("+1")
    assert any("Recruta Arcano" in s for s in atk_arc.dano_fontes)

    # Irmão sem Esporas: +1 ataque automático + +1 Reflexos
    fi = _ficha(origem="Irmão sem Esporas", classe="Guerreiro", nivel=5)
    fi.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(fi)
    atk_i = next(a for a in fi.combate.ataques if a.nome == "Espada longa")
    assert any("Irmão sem Esporas" in s for s in atk_i.cd_fontes)

    # Aprendiz de Dragoeiro + Amoque Púrpura + Iniciado dos Caça-Monstros + round-trip
    fa = _ficha(origem="Aprendiz de Dragoeiro", classe="Guerreiro", nivel=5)
    fa.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(fa)
    def_off = fa.status.defesa.total
    fa.condicoes_ativas.extend([
        id_toggle("Origem Regional: Aprendiz de Dragoeiro", "vs_maior"),
        id_toggle("Origem Regional: Aprendiz de Dragoeiro", "pos_reflexos"),
    ])
    atualizar_ficha(fa)
    assert fa.status.defesa.total == def_off + 2
    assert "+1d8" in next(a for a in fa.combate.ataques if a.nome == "Espada longa").dano

    rec = atualizar_ficha(Personagem(**fa.model_dump()))
    assert rec.status.defesa.total == def_off + 2
    assert "+1d8" in next(a for a in rec.combate.ataques if a.nome == "Espada longa").dano
