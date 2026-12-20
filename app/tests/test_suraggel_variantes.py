# -*- coding: utf-8 -*-
"""Testes completos de Suraggel Variantes — 22 Heranças Planares (Deuses de Arton 1.1, pp. 32, 36–37)."""
import pytest

from src.dados_suraggel_variantes import (
    HERANCAS_PLANARES_SURAGGEL,
    normalizar_suraggel_config,
    obter_catalogo_suraggel_variantes,
    obter_heranca_suraggel_ativa,
)
from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Item, Personagem
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear
from src.regras.situacionais import listar_situacionais
from src.routers.dados import get_dados_suraggel_variantes


def _base_suraggel(raca="Suraggel (Aggelus)", nivel=5, classe="Guerreiro", heranca=None, escolhas=None, sups=None):
    return Personagem(
        cabecalho=Cabecalho(nome="Teste Suraggel", raca=raca, nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(forca=2, destreza=1, constituicao=1, inteligencia=1, sabedoria=1, carisma=1),
        suplementos_ativos=sups if sups is not None else ["T20 JdA", "Deuses de Arton"],
        suraggel_config={"heranca": heranca, "escolhas": escolhas or {}} if heranca else None,
    )


def test_catalogo_possui_22_herancas_oficiais():
    assert len(HERANCAS_PLANARES_SURAGGEL) == 22
    cat = get_dados_suraggel_variantes()
    assert len(cat["herancas"]) == 22
    assert len(cat["magias_arcanas_1"]) > 20
    assert len(cat["armas_exoticas"]) > 5
    assert len(cat["pericias"]) >= 28
    assert len(cat["atributos"]) == 6


def test_classico_mantido_sem_suplemento_ou_config():
    p_sem_sup = _base_suraggel(heranca="drashantyr", sups=["T20 JdA"])
    p_sem_sup = atualizar_ficha(p_sem_sup)
    nomes_sem = [h.nome for h in p_sem_sup.habilidades if h.tipo == "Racial"]
    assert "Herança Divina" in nomes_sem
    assert "Luz Sagrada" in nomes_sem
    assert "Herança de Drashantyr" not in nomes_sem
    assert obter_heranca_suraggel_ativa(p_sem_sup) is None

    p_sul_classico = _base_suraggel(raca="Suraggel (Sulfure)", heranca="classica")
    p_sul_classico = atualizar_ficha(p_sul_classico)
    nomes_sul = [h.nome for h in p_sul_classico.habilidades if h.tipo == "Racial"]
    assert "Herança Divina" in nomes_sul
    assert "Sombras Profanas" in nomes_sul


@pytest.mark.parametrize("heranca_id", list(HERANCAS_PLANARES_SURAGGEL.keys()))
@pytest.mark.parametrize("raca", ["Suraggel (Aggelus)", "Suraggel (Sulfure)"])
def test_todas_22_herancas_substituem_base_para_aggelus_e_sulfure(heranca_id, raca):
    escolhas = {}
    if heranca_id == "al_gazara":
        escolhas = {"atributo": "forca"}
    elif heranca_id == "arboria":
        escolhas = {"forma_selvagem": "Ágil"}
    elif heranca_id == "chacina":
        escolhas = {"forma_selvagem": "Feroz"}
    elif heranca_id == "deathok":
        escolhas = {"pericias": ["Atletismo", "Percepção"]}
    elif heranca_id == "magika":
        escolhas = {"magia": "Alarme", "atributo_chave": "Car"}
    elif heranca_id == "nivenciuen":
        escolhas = {"habilidade_elfica": "Sangue Mágico"}
    elif heranca_id == "pelagia":
        escolhas = {"pericias": ["Cura", "Intuição", "Vontade"]}
    elif heranca_id == "ramknal":
        escolhas = {"pericias": ["Furtividade", "Ladinagem"]}
    elif heranca_id == "werra":
        escolhas = {"proficiencia_tipo": "marciais"}

    p = atualizar_ficha(_base_suraggel(raca=raca, heranca=heranca_id, escolhas=escolhas))
    nomes = [h.nome for h in p.habilidades if h.tipo == "Racial"]
    assert "Herança Divina" in nomes
    assert "Luz Sagrada" not in nomes
    assert "Sombras Profanas" not in nomes
    assert HERANCAS_PLANARES_SURAGGEL[heranca_id]["nome"] in nomes


def test_al_gazara_soma_atributo():
    p_base = atualizar_ficha(_base_suraggel(heranca="classica"))
    p_alg = atualizar_ficha(_base_suraggel(heranca="al_gazara", escolhas={"atributo": "forca"}))
    assert p_alg.atributos.forca == p_base.atributos.forca + 1
    assert any(f.fonte == "Herança de Al-Gazara" for f in p_alg.atributos_calc["forca"].fontes)


def test_arboria_e_chacina_forma_selvagem_e_reducao_pm():
    p_arb = atualizar_ficha(_base_suraggel(heranca="arboria", escolhas={"forma_selvagem": "Veloz"}))
    hab_arb = next(h for h in p_arb.habilidades if h.nome == "Herança de Arbória")
    assert hab_arb.efeitos.get("forma_selvagem_heranca") == "Veloz"

    p_chac = _base_suraggel(classe="Druida", heranca="chacina", escolhas={"forma_selvagem": "Feroz"})
    p_chac.habilidades.append(Habilidade(nome="Forma Selvagem", tipo="Poder de Classe", descricao="", fonte="Druida"))
    p_chac = atualizar_ficha(p_chac)
    hab_chac = next(h for h in p_chac.habilidades if h.nome == "Herança de Chacina")
    assert hab_chac.efeitos.get("forma_selvagem_heranca") == "Feroz"
    assert hab_chac.efeitos.get("forma_selvagem_reducao_pm") == 1


def test_deathok_troca_pericias():
    p1 = atualizar_ficha(_base_suraggel(heranca="deathok", escolhas={"pericias": ["Atletismo", "Misticismo"]}))
    p2 = atualizar_ficha(_base_suraggel(heranca="deathok", escolhas={"pericias": ["Diplomacia", "Stealth_Invalida"]}))
    assert p1.pericias["Atletismo"].total - p2.pericias["Atletismo"].total == 2
    assert p1.pericias["Misticismo"].total - p2.pericias["Misticismo"].total == 2
    assert p2.pericias["Diplomacia"].total - p1.pericias["Diplomacia"].total == 2


def test_drashantyr_pm_e_6_rds():
    p_base = atualizar_ficha(_base_suraggel(heranca="classica"))
    p_dr = atualizar_ficha(_base_suraggel(heranca="drashantyr"))
    assert p_dr.status.pm.maximo == p_base.status.pm.maximo + 1
    for elem in ("ácido", "eletricidade", "fogo", "frio", "luz", "trevas"):
        assert f"{elem} 5" in p_dr.status.rd


def test_kundali_defesa():
    p_base = atualizar_ficha(_base_suraggel(heranca="classica"))
    p_kun = atualizar_ficha(_base_suraggel(heranca="kundali"))
    assert p_kun.status.defesa.total == p_base.status.defesa.total + 2


def test_magika_adiciona_magia_e_reducao_custo():
    p = atualizar_ficha(_base_suraggel(heranca="magika", escolhas={"magia": "Alarme", "atributo_chave": "Car"}))
    assert any(m.nome == "Alarme" for m in p.combate.magias)
    hab = next(h for h in p.habilidades if h.nome == "Herança de Magika")
    assert hab.efeitos.get("reducao_custo_magia") == {"nomes": ["Alarme"], "valor": 1}


def test_nivenciuen_graca_e_sangue_magico():
    p_base = atualizar_ficha(_base_suraggel(heranca="classica"))
    p_graca = atualizar_ficha(_base_suraggel(heranca="nivenciuen", escolhas={"habilidade_elfica": "Graça de Glórienn"}))
    assert p_graca.pericias["Misticismo"].total == p_base.pericias["Misticismo"].total + 2
    assert p_graca.status.deslocamento == 12

    p_sangue = atualizar_ficha(_base_suraggel(nivel=5, heranca="nivenciuen", escolhas={"habilidade_elfica": "Sangue Mágico"}))
    assert p_sangue.status.pm.maximo == p_base.status.pm.maximo + 5


def test_odisseia_pericias_e_carga():
    p_base = atualizar_ficha(_base_suraggel(heranca="classica"))
    p_odi = atualizar_ficha(_base_suraggel(heranca="odisseia"))
    assert p_odi.pericias["Iniciativa"].total == p_base.pericias["Iniciativa"].total + 2
    assert p_odi.pericias["Percepção"].total == p_base.pericias["Percepção"].total + 2
    assert p_odi.inventario.carga_maxima == p_base.inventario.carga_maxima + 2


@pytest.mark.parametrize("nivel,bonus_esperado", [(1, 5), (5, 10), (11, 15), (17, 20)])
def test_vitalia_pv_por_patamar_e_descanso(nivel, bonus_esperado):
    p_base = atualizar_ficha(_base_suraggel(nivel=nivel, heranca="classica"))
    p_vit = atualizar_ficha(_base_suraggel(nivel=nivel, heranca="vitalia"))
    assert p_vit.status.pv.maximo == p_base.status.pv.maximo + bonus_esperado
    assert p_vit.status.descanso_calc["bonus_categoria"] >= 1


def test_werra_ataque_armas_e_proficiencias():
    p_mar = _base_suraggel(classe="Arcanista", heranca="werra", escolhas={"proficiencia_tipo": "marciais"})
    p_mar.inventario.equipamentos.append(Item(nome="Adaga", qtd=1, equipado=True))
    p_mar = atualizar_ficha(p_mar)
    assert "Armas Marciais" in p_mar.status.proficiencias
    atq_werra = next(a for a in p_mar.combate.ataques if a.nome == "Adaga")

    p_base = _base_suraggel(classe="Arcanista", heranca="classica")
    p_base.inventario.equipamentos.append(Item(nome="Adaga", qtd=1, equipado=True))
    p_base = atualizar_ficha(p_base)
    atq_base = next(a for a in p_base.combate.ataques if a.nome == "Adaga")
    assert int(atq_werra.bonus_ataque.replace("+", "")) == int(atq_base.bonus_ataque.replace("+", "")) + 1

    p_exo = _base_suraggel(
        classe="Arcanista",
        heranca="werra",
        escolhas={"proficiencia_tipo": "exoticas", "armas_exoticas": ["Katana", "Chicote"]},
    )
    p_exo = atualizar_ficha(p_exo)
    assert "Katana" in p_exo.status.proficiencias
    assert "Chicote" in p_exo.status.proficiencias


def test_toggles_situacionais_solaris_sombria_serena():
    p_sol = _base_suraggel(heranca="solaris")
    p_sol = atualizar_ficha(p_sol)
    sits_sol = listar_situacionais(p_sol)
    assert len(sits_sol) == 2
    p_sol_on = _base_suraggel(heranca="solaris")
    p_sol_on.condicoes_ativas = ["sit:heranca_de_solaris:luz_solar"]
    p_sol_on = atualizar_ficha(p_sol_on)
    assert p_sol_on.pericias["Percepção"].total == p_sol.pericias["Percepção"].total + 2

    p_som = atualizar_ficha(_base_suraggel(heranca="sombria"))
    assert len(listar_situacionais(p_som)) == 2
    p_som_on = _base_suraggel(heranca="sombria")
    p_som_on.condicoes_ativas = ["sit:heranca_de_sombria:sem_luz"]
    p_som_on = atualizar_ficha(p_som_on)
    assert p_som_on.pericias["Furtividade"].total == p_som.pericias["Furtividade"].total + 2

    p_ser = atualizar_ficha(_base_suraggel(heranca="serena"))
    p_ser_on = _base_suraggel(heranca="serena")
    p_ser_on.condicoes_ativas = ["sit:heranca_de_serena:protecao"]
    p_ser_on = atualizar_ficha(p_ser_on)
    assert p_ser_on.status.defesa.total == p_ser.status.defesa.total + 2
    assert p_ser_on.pericias["Vontade"].total == p_ser.pericias["Vontade"].total + 2


def test_normalizacao_segura():
    assert normalizar_suraggel_config(None) == {"heranca": "classica", "escolhas": {}}
    assert normalizar_suraggel_config({"heranca": "inexistente"}) == {"heranca": "classica", "escolhas": {}}
    norm_ram = normalizar_suraggel_config(
        {"heranca": "ramknal", "escolhas": {"pericias": ["Atletismo", "Furtividade", "Ladinagem", "Enganação"]}}
    )
    assert norm_ram["escolhas"]["pericias"] == ["Furtividade", "Ladinagem"]


def test_auditoria_deuses_de_arton_zero_lacunas():
    res = escanear("Deuses de Arton")
    assert res["lacunas"] == [], f"Lacunas encontradas: {res['lacunas']}"
