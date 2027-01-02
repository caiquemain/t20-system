# -*- coding: utf-8 -*-
"""Fase 5 — Auditoria Exaustiva de Deuses de Arton.

Valida Frade (nv 1/5/10/15/20), 75 Poderes Concedidos de Deuses de Arton,
23 Distinções Divinas, 29 Magias Divinas/Universais, 70 Equipamentos
Religiosos/Litúrgicos, scanner endurecido (0 lacunas), deltas comportamentais
e persistência round-trip (F5).
"""
from src.dados_distincoes_deuses import DADOS_DISTINCOES_DEUSES
from src.dados_equipamentos import DADOS_GERAIS
from src.dados_magias import DADOS_MAGIAS
from src.dados_poderes_concedidos import DADOS_PODERES_CONCEDIDOS
from src.dados_suplementos import FONTE_DEUSES
from src.models import (
    Atributos, Cabecalho, ClasseInfo, Descricao, DistincaoPersonagem,
    Habilidade, Item, Magia, Personagem, Status,
)
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear, pertence_ao_livro
from src.regras.custo_magia import calcular_custo_magia
from src.regras.situacionais import id_toggle


def _ficha(raca: str = "Humano", classe: str = "Frade", nivel: int = 5, deus: str = "Lena") -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="Auditoria Deuses", raca=raca, deus=deus, nivel_total=nivel),
        atributos_base=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=3, sabedoria=4, carisma=3),
        atributos=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=3, sabedoria=4, carisma=3),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        descricao=Descricao(),
        status=Status(),
        suplementos_ativos=[FONTE_DEUSES],
    )


CONCEDIDOS_DEUSES = sorted(k for k, v in DADOS_PODERES_CONCEDIDOS.items() if pertence_ao_livro(v, FONTE_DEUSES))
MAGIAS_DEUSES = sorted(k for k, v in DADOS_MAGIAS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_DEUSES))
EQUIP_DEUSES = sorted(k for k, v in DADOS_GERAIS.items() if isinstance(v, dict) and pertence_ao_livro(v, FONTE_DEUSES))


# ─── 1. FRADE NV 1/5/10/15/20 ────────────────────────────────────────────────
def test_deuses_frade_progressao_exaustiva():
    pv_prev, pm_prev, circ_prev = 0, 0, 0
    for nv in (1, 5, 10, 15, 20):
        f = _ficha(classe="Frade", nivel=nv, deus="Tanna-Toh")
        atualizar_ficha(f)
        assert f.status.pv.maximo >= pv_prev and f.status.pv.maximo > 0
        assert f.status.pm.maximo >= pm_prev and f.status.pm.maximo > 0
        assert f.combate.circulo_maximo >= circ_prev and f.combate.circulo_maximo >= 1
        pv_prev, pm_prev, circ_prev = f.status.pv.maximo, f.status.pm.maximo, f.combate.circulo_maximo
    assert circ_prev == 5


# ─── 2. 75 PODERES CONCEDIDOS, 23 DISTINÇÕES, 29 MAGIAS, 70 EQUIPAMENTOS ─────
def test_deuses_poderes_concedidos_distincoes_magias_e_equipamentos():
    assert len(CONCEDIDOS_DEUSES) >= 70
    assert len(DADOS_DISTINCOES_DEUSES) == 23
    assert len(MAGIAS_DEUSES) >= 25
    assert len(EQUIP_DEUSES) >= 65

    for nome in CONCEDIDOS_DEUSES:
        v = DADOS_PODERES_CONCEDIDOS[nome]
        f = _ficha(classe="Frade", nivel=5)
        f.habilidades.append(Habilidade(
            nome=v.get("nome") or nome, tipo="Poder Concedido",
            descricao=v.get("descricao") or "", efeitos=dict(v.get("efeitos") or {}),
        ))
        atualizar_ficha(f)
        assert f.status.pv.maximo > 0

    for dist_nome in DADOS_DISTINCOES_DEUSES:
        f = _ficha(classe="Frade", nivel=10)
        f.distincoes = [DistincaoPersonagem(nome=dist_nome, admitido=True)]
        atualizar_ficha(f)
        assert f.status.pv.maximo > 0

    for m_nome in MAGIAS_DEUSES:
        mv = DADOS_MAGIAS[m_nome]
        f = _ficha(classe="Frade", nivel=20)
        f.combate.magias.append(Magia(
            nome=m_nome, circulo=int(mv.get("circulo") or 1),
            tipo=mv.get("tipo") or "Divina", escola=mv.get("escola") or "Evocação",
            custo_pm=int(mv.get("custo_pm") or 1),
        ))
        atualizar_ficha(f)
        assert calcular_custo_magia(f, f.combate.magias[0]).total >= 1

    for eq_nome in EQUIP_DEUSES:
        f = _ficha(classe="Frade", nivel=5)
        f.inventario.equipamentos = [Item(nome=eq_nome, tipo="Geral", equipado=True)]
        atualizar_ficha(f)
        assert f.inventario.carga_total >= 0


# ─── 3. SCANNER NUMÉRICO ENDURECIDO: ZERO LACUNAS EM DEUSES ──────────────────
def test_deuses_scanner_zero_lacunas():
    res = escanear(FONTE_DEUSES)
    assert res["total"] >= 100
    assert res["lacunas"] == [], f"Lacunas em Deuses de Arton: {res['lacunas']}"


# ─── 4. TESTES COMPORTAMENTAIS DE DELTA & PERSISTÊNCIA ROUND-TRIP ────────────
def test_deuses_armas_da_selvageria_e_toggles_concedidos():
    # Armas da Selvageria: +2 dano em arma natural racial (Minotauro Chifres)
    f = _ficha(raca="Minotauro", classe="Guerreiro", nivel=5, deus="Megalokk")
    atualizar_ficha(f)
    chifre_off = next(a for a in f.combate.ataques if a.fonte == "Racial")
    dano_off = chifre_off.dano

    f.habilidades.append(Habilidade(
        nome="Armas da Selvageria", tipo="Poder Concedido",
        efeitos={"dano_armas_naturais_bonus": 2},
    ))
    atualizar_ficha(f)
    chifre_on = next(a for a in f.combate.ataques if a.fonte == "Racial")
    assert dano_off == "1d6+4"       # FOR (+2 base +2 racial = +4)
    assert chifre_on.dano == "1d6+6" # +2 de Armas da Selvageria

    # Pilar de Heredrimm (+2 Def, RD 5) + Saque Celestial (+2 ataque, +2 passos) + Imolação Sagrada (+1d6)
    fg = _ficha(classe="Guerreiro", nivel=5, deus="Khalmyr")
    fg.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    fg.habilidades.extend([
        Habilidade(nome="Pilar de Heredrimm", tipo="Poder Concedido"),
        Habilidade(nome="Saque Celestial", tipo="Poder Concedido"),
        Habilidade(nome="Imolação Sagrada", tipo="Poder Concedido"),
    ])
    atualizar_ficha(fg)
    def_off = fg.status.defesa.total
    atq_off = int(next(a for a in fg.combate.ataques if a.nome == "Espada longa").bonus_ataque)

    fg.condicoes_ativas.extend([
        id_toggle("Pilar de Heredrimm", "ativo"),
        id_toggle("Saque Celestial", "ativo"),
        id_toggle("Imolação Sagrada", "ativo"),
    ])
    atualizar_ficha(fg)
    esp = next(a for a in fg.combate.ataques if a.nome == "Espada longa")
    assert fg.status.defesa.total == def_off + 2
    assert "geral 5" in fg.status.rd
    assert int(esp.bonus_ataque) == atq_off + 2
    assert esp.dano == "1d12+1d6+2"


def test_deuses_frade_sacrario_erudicao_versiculario_e_round_trip():
    f = _ficha(classe="Frade", nivel=5, deus="Lena")
    f.habilidades.extend([
        Habilidade(nome="Erudição", tipo="Habilidade de Classe"),
        Habilidade(nome="Versiculário", tipo="Habilidade de Classe"),
        Habilidade(nome="Sacrário da Resiliência", tipo="Poder de Frade"),
    ])
    f.combate.magias.append(Magia(nome="Curar Ferimentos", circulo=1, tipo="Divina", escola="Evocação", custo_pm=1))
    atualizar_ficha(f)
    def_off = f.status.defesa.total
    rel_off = f.pericias["Religião"].total
    custo_off = calcular_custo_magia(f, f.combate.magias[0], aprimoramentos_pm=2).total

    f.condicoes_ativas.extend([
        id_toggle("Erudição", "pm"),
        id_toggle("Versiculário", "preparada"),
        id_toggle("Sacrário da Resiliência", "ativo"),
    ])
    atualizar_ficha(f)
    assert f.status.defesa.total == def_off + 2
    assert f.pericias["Religião"].total == rel_off + 2
    assert calcular_custo_magia(f, f.combate.magias[0], aprimoramentos_pm=2).total == custo_off - 1

    # Round-trip (F5)
    rec = atualizar_ficha(Personagem(**f.model_dump()))
    assert rec.status.defesa.total == def_off + 2
    assert rec.pericias["Religião"].total == rel_off + 2
