# -*- coding: utf-8 -*-
"""Testes de validação do Lote 3 do Pente-Fino (v2.17.0):
- 4 Novos Poderes de Montarias (Ameaças de Arton v1.0, p. 223)
- 26 Familiares Arcanos (T20 JdA: 10, Ameaças: 10, Bestiário: 6)
- 9 Mascotes/Parceiros + Dragão Jovem Montaria + Regra Treinando Montarias Selvagens
- Endpoints /dados/familiares e /dados/parceiros-ameacas
- Zero lacunas na auditoria para todos os 6 livros
"""
from collections import Counter

import pytest

from src.dados_ameacas_extras import (
    DADOS_PARCEIROS_AMEACAS,
    DADOS_PODERES_MONTARIA_AMEACAS,
    REGRA_TREINANDO_MONTARIAS_SELVAGENS,
)
from src.dados_escolhas import FAMILIARES_ARCANOS as FAMILIARES_ESCOLHAS
from src.dados_familiares import FAMILIARES_ARCANOS
from src.dados_habilidades import HABILIDADES_GERAIS
from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Item, Personagem
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear
from src.regras.situacionais import listar_situacionais
from src.routers.dados import get_dados_familiares, get_dados_parceiros_ameacas


def test_quatro_poderes_montaria_no_catalogo_geral():
    chaves = ["Adestrar_Montaria", "Combate_Montado", "Dois_Como_Um", "Resistencia_Montada"]
    assert len(DADOS_PODERES_MONTARIA_AMEACAS) == 4
    for ch in chaves:
        assert ch in HABILIDADES_GERAIS, f"Poder ausente em HABILIDADES_GERAIS: {ch}"
        assert HABILIDADES_GERAIS[ch]["fonte"] == "Ameaças de Arton"


def test_adestrar_montaria_bonus_adestramento():
    p_base = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Ginete Base", raca="Humano", nivel_total=7),
            classes=[ClasseInfo(nome="Cavaleiro", nivel=7, primaria=True)],
            atributos_base=Atributos(forca=2, carisma=1),
            suplementos_ativos=["T20 JdA", "Ameaças de Arton"],
        )
    )
    poder = DADOS_PODERES_MONTARIA_AMEACAS["Adestrar_Montaria"]
    p_com = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Ginete Adestrador", raca="Humano", nivel_total=7),
            classes=[ClasseInfo(nome="Cavaleiro", nivel=7, primaria=True)],
            atributos_base=Atributos(forca=2, carisma=1),
            suplementos_ativos=["T20 JdA", "Ameaças de Arton"],
            habilidades=[
                Habilidade(
                    nome=poder["nome"],
                    tipo=poder["tipo"],
                    descricao=poder["descricao"],
                    fonte=poder["fonte"],
                    efeitos=dict(poder["efeitos"]),
                )
            ],
        )
    )
    assert p_com.pericias["Adestramento"].total == p_base.pericias["Adestramento"].total + 2


def test_combate_montado_situacional_ataque_e_dano():
    poder = DADOS_PODERES_MONTARIA_AMEACAS["Combate_Montado"]
    espada = Item(nome="Espada longa", tipo="Arma", equipado=True, qtd=1, espaco=1)
    hab = Habilidade(
        nome=poder["nome"],
        tipo=poder["tipo"],
        descricao=poder["descricao"],
        fonte=poder["fonte"],
        efeitos=dict(poder["efeitos"]),
    )

    p_off = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Cavaleiro Off", raca="Humano", nivel_total=5),
            classes=[ClasseInfo(nome="Cavaleiro", nivel=5, primaria=True)],
            atributos_base=Atributos(forca=3),
            suplementos_ativos=["T20 JdA", "Ameaças de Arton"],
            habilidades=[hab],
            inventario={"equipamentos": [espada]},
        )
    )
    sits = listar_situacionais(p_off)
    assert any(s["id"] == "sit:combate_montado:montado" for s in sits)
    atk_off = next(a for a in p_off.combate.ataques if "Espada longa" in a.nome)

    p_on = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Cavaleiro On", raca="Humano", nivel_total=5),
            classes=[ClasseInfo(nome="Cavaleiro", nivel=5, primaria=True)],
            atributos_base=Atributos(forca=3),
            suplementos_ativos=["T20 JdA", "Ameaças de Arton"],
            habilidades=[hab],
            condicoes_ativas=["sit:combate_montado:montado"],
            inventario={"equipamentos": [espada]},
        )
    )
    atk_on = next(a for a in p_on.combate.ataques if "Espada longa" in a.nome)

    def _bonus_int(s: str) -> int:
        return int(s.strip().replace("+", ""))

    assert _bonus_int(atk_on.bonus_ataque) == _bonus_int(atk_off.bonus_ataque) + 2
    assert atk_off.dano == "1d8+3"  # FOR (+3)
    assert atk_on.dano == "1d8+5"   # FOR (+3) + Combate Montado (+2)


def test_familiares_26_unificados_e_consistentes():
    assert len(FAMILIARES_ARCANOS) == 26
    assert len(FAMILIARES_ESCOLHAS) == 26
    fontes = Counter(v.get("fonte") for v in FAMILIARES_ARCANOS.values())
    assert fontes["T20 JdA"] == 10
    assert fontes["Ameaças de Arton"] == 10
    assert fontes["Bestiário de Arton"] == 6
    for nome in FAMILIARES_ESCOLHAS:
        assert nome in FAMILIARES_ARCANOS, f"Familiar ausente em dados_familiares: {nome}"
        assert FAMILIARES_ARCANOS[nome].get("descricao"), f"Descrição vazia em {nome}"


@pytest.mark.parametrize("nome_fam", ["Aquin'ne", "T'peel", "Dragão Filhote"])
def test_familiares_ameacas_no_motor_arcanista(nome_fam):
    p = atualizar_ficha(
        Personagem(
            cabecalho=Cabecalho(nome="Arcanista", raca="Humano", nivel_total=3),
            classes=[ClasseInfo(nome="Arcanista", nivel=3, primaria=True, subclasse="Mago")],
            atributos_base=Atributos(inteligencia=4),
            suplementos_ativos=["T20 JdA", "Ameaças de Arton"],
            habilidades=[
                Habilidade(
                    nome="Familiar",
                    tipo="Poder de Arcanista",
                    descricao="",
                    fonte="Arcanista",
                    escolhas_aplicadas={"familiar": nome_fam},
                )
            ],
        )
    )
    hab = next(h for h in p.habilidades if h.nome == "Familiar")
    assert hab.efeitos.get("familiar_efeito") == FAMILIARES_ARCANOS[nome_fam]["descricao"]
    if nome_fam == "Aquin'ne":
        assert "Natação 9m" in (p.status.detalhes_deslocamento or "")
    if nome_fam == "T'peel":
        assert hab.efeitos.get("carga_bonus") == 2


def test_endpoints_familiares_e_parceiros_ameacas():
    resp_fam = get_dados_familiares()
    assert resp_fam["total"] == 26
    assert len(resp_fam["familiares"]) == 26

    resp_pa = get_dados_parceiros_ameacas()
    assert resp_pa["fonte"] == "Ameaças de Arton"
    assert resp_pa["total"] == 9
    assert len(resp_pa["parceiros"]) == 9
    assert len(resp_pa["poderes_montaria"]) == 4
    assert resp_pa["regra_treinamento"]["pagina"] == 223
    assert REGRA_TREINANDO_MONTARIAS_SELVAGENS["titulo"] == "Treinando Montarias Selvagens"

    nomes_p = {p["nome"] for p in DADOS_PARCEIROS_AMEACAS}
    assert nomes_p == {
        "Dragão Jovem",
        "Bogum",
        "Escudeiro",
        "Fofo",
        "Gambá",
        "Homúnculo",
        "Kill'bone",
        "Tentacute",
        "Asa-Assassina",
    }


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
