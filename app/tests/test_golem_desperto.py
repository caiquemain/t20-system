# -*- coding: utf-8 -*-
"""Testes completos dos 2 Golens: Golem Clássico (T20 JdA) e Golem Desperto (Ameaças de Arton)."""
import zipfile
from io import BytesIO

from openpyxl import load_workbook

from src.dados_golem_desperto import (
    CHASSIS_GOLEM_DESPERTO,
    FONTES_ENERGIA_GOLEM,
    TAMANHOS_GOLEM_DESPERTO,
    normalizar_golem_config,
    obter_catalogo_golem_desperto,
)
from src.dados_suplementos import FONTE_AMEACAS
from src.models import Atributos, Cabecalho, ClasseInfo, Personagem
from src.odt_export import gerar_odt_bytes
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear
from src.routers.dados import get_dados_golem_desperto
from src.xlsx_export import gerar_xlsx_bytes


def _ficha_golem(raca="Golem Desperto", cfg=None, escolhas=None, nivel=5):
    return Personagem(
        cabecalho=Cabecalho(nome=f"Teste {raca}", raca=raca, origem="Acólito", nivel_total=nivel),
        classes=[ClasseInfo(nome="Guerreiro", nivel=nivel, primaria=True)],
        atributos_base=Atributos(forca=2, destreza=2, constituicao=2, inteligencia=1, sabedoria=1, carisma=1),
        golem_config=cfg,
        escolhas_atributos_raciais=list(escolhas or []),
    )


def test_catalogo_e_endpoint_golem_desperto():
    cat = get_dados_golem_desperto()
    assert cat == obter_catalogo_golem_desperto()
    assert len(cat["chassis"]) == 9
    assert "mashin" in cat["chassis"]
    assert len(cat["fontes_energia"]) == 4
    assert len(cat["tamanhos"]) == 3


def test_golem_classico_jda_inalterado():
    f = atualizar_ficha(_ficha_golem(raca="Golem"))
    # Base 2/2/2/1/1/1 + For +2, Con +1, Car -1 = 4/2/3/1/1/0
    assert f.atributos.forca == 4
    assert f.atributos.constituicao == 3
    assert f.atributos.carisma == 0
    assert f.status.deslocamento == 6
    assert f.status.defesa.total >= 14  # 10 + DES 2 + Chassi 2
    assert f.status.penalidade_armadura >= 2
    assert f.cabecalho.origem == ""  # Propósito de Criação bloqueia origem


def test_todos_9_chassis_e_3_tamanhos_golem_desperto():
    for chassi_key, ch_info in CHASSIS_GOLEM_DESPERTO.items():
        for tam_key, tam_info in TAMANHOS_GOLEM_DESPERTO.items():
            cfg = {"chassi": chassi_key, "fonte_energia": "alquimica", "tamanho": tam_key}
            escolhas = ["inteligencia", "sabedoria"] if ch_info.get("escolhas_attrs") == 2 else []
            f = atualizar_ficha(_ficha_golem(cfg=cfg, escolhas=escolhas))

            cfg_norm = normalizar_golem_config(cfg)
            tam_esperado = TAMANHOS_GOLEM_DESPERTO[cfg_norm["tamanho"]]
            assert f.descricao.tamanho.value == tam_esperado["tamanho_enum"]
            assert f.status.deslocamento == ch_info["deslocamento"]
            assert f.cabecalho.origem == ""  # Propósito de Criação

            # Verifica soma cumulativa: base(2,2,2,1,1,1) + (For+1, Car-1) + chassi + tamanho + escolhas
            esperado_for = 2 + 1 + ch_info["attrs"].get("for", 0)
            esperado_des = 2 + ch_info["attrs"].get("des", 0) + tam_esperado["attrs"].get("des", 0)
            esperado_con = 2 + ch_info["attrs"].get("con", 0)
            esperado_car = 1 - 1 + ch_info["attrs"].get("car", 0)
            assert f.atributos.forca == esperado_for, f"{chassi_key}/{tam_key} FOR"
            assert f.atributos.destreza == esperado_des, f"{chassi_key}/{tam_key} DES"
            assert f.atributos.constituicao == esperado_con, f"{chassi_key}/{tam_key} CON"
            assert f.atributos.carisma == esperado_car, f"{chassi_key}/{tam_key} CAR"

            if chassi_key == "mashin":
                assert f.descricao.tamanho.value == "Médio"
                assert f.atributos.inteligencia == 2  # +1 da escolha
                assert f.atributos.sabedoria == 2     # +1 da escolha
            if chassi_key == "bronze":
                assert f.atributos.inteligencia == 2
                assert f.atributos.sabedoria == 2
            if chassi_key == "ferro":
                assert f.status.defesa.total >= 10 + f.atributos.destreza + 2
                assert f.status.penalidade_armadura >= 2
            if chassi_key == "gelo_eterno":
                assert any("frio" in i.lower() for i in f.status.imunidades)
                assert any("fogo 10" in r.lower() for r in f.status.rd)
            if chassi_key == "pedra":
                rd_blob = " | ".join(f.status.rd).lower()
                assert "corte 5" in rd_blob and "fogo 5" in rd_blob and "perfuração 5" in rd_blob
            if chassi_key == "carne":
                im_blob = " | ".join(f.status.imunidades).lower()
                assert "metamorfose" in im_blob and "trevas" in im_blob


def test_fontes_energia_e_bloqueios_oficiais():
    # Carne bloqueia elemental:agua, elemental:fogo e vapor
    assert normalizar_golem_config({"chassi": "carne", "fonte_energia": "vapor"})["fonte_energia"] == "alquimica"
    cfg_carne_fogo = normalizar_golem_config({"chassi": "carne", "fonte_energia": "elemental", "elemento": "fogo"})
    assert cfg_carne_fogo["elemento"] not in ("agua", "fogo")

    # Gelo Eterno bloqueia elemental:fogo e vapor
    assert normalizar_golem_config({"chassi": "gelo_eterno", "fonte_energia": "vapor"})["fonte_energia"] == "alquimica"
    cfg_gelo_fogo = normalizar_golem_config({"chassi": "gelo_eterno", "fonte_energia": "elemental", "elemento": "fogo"})
    assert cfg_gelo_fogo["elemento"] != "fogo"

    # Vapor em Pedra funciona e concede imunidade a fogo
    f_vapor = atualizar_ficha(_ficha_golem(cfg={"chassi": "pedra", "fonte_energia": "vapor", "tamanho": "grande"}))
    assert any("fogo" in i.lower() for i in f_vapor.status.imunidades)
    assert any(h.nome == "Fonte de Energia: Vapor" for h in f_vapor.habilidades)

    # Elemental em Ferro concede imunidade ao dano escolhido
    f_elem = atualizar_ficha(_ficha_golem(cfg={"chassi": "ferro", "fonte_energia": "elemental", "elemento": "ar", "tamanho": "medio"}))
    assert any("eletricidade" in i.lower() for i in f_elem.status.imunidades)

    # Sagrada habilita escolha de magia
    f_sag = atualizar_ficha(_ficha_golem(cfg={"chassi": "barro", "fonte_energia": "sagrada", "tamanho": "pequeno"}))
    hab_sag = next(h for h in f_sag.habilidades if h.nome == "Fonte de Energia: Sagrada")
    assert hab_sag.efeitos.get("magia_adicional_escolha") == {
        "circulo": 1,
        "tipo": "Divina",
        "atributo": "Sab",
    }


def test_auditoria_ameacas_zero_lacunas_e_exportacoes():
    res = escanear(FONTE_AMEACAS)
    assert res["lacunas"] == [], f"Lacunas em Ameaças de Arton: {res['lacunas']}"

    f = atualizar_ficha(_ficha_golem(cfg={"chassi": "pedra", "fonte_energia": "vapor", "tamanho": "grande"}))
    odt_bytes = gerar_odt_bytes(f, compacto=True)
    with zipfile.ZipFile(BytesIO(odt_bytes), "r") as zf:
        xml = zf.read("content.xml").decode("utf-8")
        assert "Golem Desperto" in xml
        assert "Chassi: Pedra" in xml

    xlsx_bytes = gerar_xlsx_bytes(f)
    wb = load_workbook(BytesIO(xlsx_bytes), read_only=True)
    assert len(wb.sheetnames) == 5
    wb.close()


def test_mashin_isolado_e_chassi_maravilhas():
    from src.dados_golem_desperto import MARAVILHAS_MECANICAS_DADOS
    from src.models import Habilidade

    assert len(MARAVILHAS_MECANICAS_DADOS) == 10

    # 1. Raça isolada Mashin: base(2,2,2,1,1,1) + (For+1, Car-1) + 2 escolhas (Int, Sab)
    f_m = _ficha_golem(raca="Mashin", escolhas=["inteligencia", "sabedoria"])
    f_m = atualizar_ficha(f_m)
    assert f_m.atributos.forca == 3
    assert f_m.atributos.carisma == 0
    assert f_m.atributos.inteligencia == 2
    assert f_m.atributos.sabedoria == 2
    assert f_m.cabecalho.origem == ""  # Propósito de Criação bloqueia origem
    im_m = " | ".join(f_m.status.imunidades).lower()
    assert "cansaço" in im_m and "metabólico" in im_m and "veneno" in im_m
    assert any("visão no escuro" in s.lower() for s in f_m.status.sentidos)
    nomes_m = {h.nome for h in f_m.habilidades}
    assert "Maravilha Mecânica" in nomes_m
    assert "Propósito de Criação" in nomes_m

    # Sem escolher maravilha: mantém 2 perícias treináveis
    ch_sem = next(h for h in f_m.habilidades if h.nome == "Mashin (Chassi)")
    assert ch_sem.efeitos.get("pericia_escolha") == 2

    # 2. Golem Desperto com chassi Mashin: injeta Maravilha Mecânica + reduz perícias para 1 ao escolher
    f_gd = _ficha_golem(
        raca="Golem Desperto",
        cfg={"chassi": "mashin", "fonte_energia": "vapor", "tamanho": "grande"},
        escolhas=["inteligencia", "sabedoria"],
    )
    f_gd.habilidades.append(
        Habilidade(
            nome="Maravilha Mecânica",
            tipo="Racial",
            descricao="Maravilha",
            escolhas_aplicadas={"maravilha_1": "Pernas Aprimoradas"},
        )
    )
    f_gd = atualizar_ficha(f_gd)
    assert f_gd.descricao.tamanho.value == "Médio"  # Travado pelo Mashin
    ch_gd = next(h for h in f_gd.habilidades if h.nome == "Chassi: Mashin")
    assert ch_gd.efeitos.get("pericia_escolha") == 1  # Reduzido de 2 para 1
    hab_pernas = next((h for h in f_gd.habilidades if h.nome == "Pernas Aprimoradas"), None)
    assert hab_pernas is not None
    assert hab_pernas.custo_pm == 2
    assert "+6m" in hab_pernas.descricao
    assert "habilidade_ativavel" in hab_pernas.efeitos


def test_golem_desperto_troca_todos_chassis_fontes_e_limpa_origem():
    for raca in ("Golem", "Golem Desperto", "Mashin"):
        f = _ficha_golem(raca=raca, cfg={"chassi": "pedra", "fonte_energia": "vapor", "tamanho": "grande"})
        f.cabecalho.origem = "Acólito"
        f.escolhas_origem = ["Cura", "Vontade de Ferro"]
        f = atualizar_ficha(f)
        assert f.cabecalho.origem == ""
        assert f.escolhas_origem == []

    # Testa todos os 9 chassis preservando o nome exato
    for chassi_key, chassi_info in CHASSIS_GOLEM_DESPERTO.items():
        cfg = {"chassi": chassi_key, "fonte_energia": "alquimica", "tamanho": "medio"}
        f = atualizar_ficha(_ficha_golem(raca="Golem Desperto", cfg=cfg))
        assert f.golem_config["chassi"] == chassi_key
        assert f.golem_config["fonte_energia"] == "alquimica"
        assert any(h.nome == f"Chassi: {chassi_info['nome']}" for h in f.habilidades)

    # Elemental não deve criar imunidade_dano_escolha duplicado
    f_el = atualizar_ficha(
        _ficha_golem(raca="Golem Desperto", cfg={"chassi": "barro", "fonte_energia": "elemental", "elemento": "agua", "tamanho": "medio"})
    )
    hab_el = next(h for h in f_el.habilidades if h.nome == "Fonte de Energia: Elemental")
    assert "imunidade_dano_escolha" not in hab_el.efeitos
    assert hab_el.efeitos.get("imunidade") == ["Imune a Frio"]
    assert hab_el.escolhas_aplicadas.get("elemento_escolha") == "Frio"
