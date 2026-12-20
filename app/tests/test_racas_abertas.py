# -*- coding: utf-8 -*-
"""Testes da regra opcional Raças Abertas (Heróis de Arton v1.1, p. 281)."""
from src.dados_regras_opcionais_herois import LISTA_REGRAS_OPCIONAIS
from src.models import Atributos, Cabecalho, ClasseInfo, Personagem, TamanhoEnum
from src.regras import atualizar_ficha
from src.regras.atributos import obter_slots_raciais, validar_atributos_raciais_abertos


def _ficha(raca: str, classe: str = "Guerreiro", nivel: int = 1, **kwargs) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome="Teste", raca=raca, nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(forca=0, destreza=0, constituicao=0, inteligencia=0, sabedoria=0, carisma=0),
        **kwargs,
    )


def test_metadata_racas_abertas_herois_p281():
    meta = LISTA_REGRAS_OPCIONAIS["racas_abertas"]
    assert meta["pagina"] == 281
    assert meta["automatizada"] is True
    assert "sem repetir" in meta["descricao"].lower()
    assert "máximo +1" not in meta["descricao"].lower()


def test_anao_redistribui_2_1_menos1_e_impacta_derivados():
    f = _ficha(
        "Anão",
        classe="Arcanista",
        nivel=1,
        regras_opcionais_ativas=["racas_abertas"],
        atributos_raciais_abertos={"inteligencia": 2, "carisma": 1, "forca": -1},
    )
    f = atualizar_ficha(f)

    assert f.atributos.inteligencia == 2
    assert f.atributos.carisma == 1
    assert f.atributos.forca == -1
    assert f.atributos.constituicao == 0
    assert f.atributos.sabedoria == 0
    assert f.atributos.destreza == 0
    assert f.modificadores_raciais == {"inteligencia": 2, "carisma": 1, "forca": -1}
    assert any(
        b.fonte == "Raça Aberta: Anão" and b.valor == 2
        for b in f.atributos_calc["inteligencia"].fontes
    )
    # Derivado: Arcanista (8 PV) + Duro como Pedra (+3 PV) + Con 0 = 11 PV; PM = 6 + Int (+2) = 8 PM
    assert f.status.pv.maximo == 11
    assert f.status.pm.maximo == 8


def test_suraggel_aggelus_redistribui_2_e_1():
    f = _ficha(
        "Suraggel (Aggelus)",
        regras_opcionais_ativas=["racas_abertas"],
        atributos_raciais_abertos={"forca": 2, "constituicao": 1},
    )
    f = atualizar_ficha(f)

    assert f.atributos.forca == 2
    assert f.atributos.constituicao == 1
    assert f.atributos.sabedoria == 0
    assert f.atributos.carisma == 0
    assert f.modificadores_raciais == {"forca": 2, "constituicao": 1}


def test_lefou_unifica_slots_permite_carisma_sem_dupla_contagem():
    f = _ficha(
        "Lefou",
        regras_opcionais_ativas=["racas_abertas"],
        escolhas_atributos_raciais=["forca", "destreza", "constituicao"],
        atributos_raciais_abertos={
            "carisma": 1,
            "destreza": 1,
            "sabedoria": 1,
            "forca": -1,
        },
    )
    slots, padrao = obter_slots_raciais(f)
    assert slots == [1, 1, 1, -1]
    assert padrao == {"carisma": -1}

    f = atualizar_ficha(f)
    assert f.atributos.carisma == 1
    assert f.atributos.destreza == 1
    assert f.atributos.sabedoria == 1
    assert f.atributos.forca == -1
    assert f.atributos.constituicao == 0
    assert f.atributos.inteligencia == 0


def test_ogro_redistribui_quatro_slots():
    f = _ficha(
        "Ogro",
        regras_opcionais_ativas=["racas_abertas"],
        atributos_raciais_abertos={
            "carisma": 3,
            "sabedoria": 2,
            "forca": -1,
            "constituicao": -1,
        },
    )
    slots, _ = obter_slots_raciais(f)
    assert slots == [3, 2, -1, -1]

    f = atualizar_ficha(f)
    assert f.atributos.carisma == 3
    assert f.atributos.sabedoria == 2
    assert f.atributos.forca == -1
    assert f.atributos.constituicao == -1
    assert f.atributos.inteligencia == 0


def test_humano_sem_dupla_contagem_com_escolhas_antigas():
    f = _ficha(
        "Humano",
        regras_opcionais_ativas=["racas_abertas"],
        escolhas_atributos_raciais=["forca", "destreza", "constituicao"],
        atributos_raciais_abertos={"inteligencia": 1, "sabedoria": 1, "carisma": 1},
    )
    f = atualizar_ficha(f)
    assert f.atributos.forca == 0
    assert f.atributos.destreza == 0
    assert f.atributos.constituicao == 0
    assert f.atributos.inteligencia == 1
    assert f.atributos.sabedoria == 1
    assert f.atributos.carisma == 1


def test_golem_desperto_ferro_medio_liquido_e_deslocamento_preservado():
    f = _ficha(
        "Golem Desperto",
        regras_opcionais_ativas=["racas_abertas"],
        golem_config={"chassi": "ferro", "fonte_energia": "alquimica", "tamanho": "medio"},
        atributos_raciais_abertos={"destreza": 2, "inteligencia": 1, "sabedoria": -1},
    )
    slots, padrao = obter_slots_raciais(f)
    # base (for +1, car -1) + ferro (for +1, con +1) => for +2, con +1, car -1
    assert slots == [2, 1, -1]
    assert padrao == {"forca": 2, "constituicao": 1, "carisma": -1}

    f = atualizar_ficha(f)
    assert f.atributos.destreza == 2
    assert f.atributos.inteligencia == 1
    assert f.atributos.sabedoria == -1
    assert f.atributos.forca == 0
    assert f.atributos.constituicao == 0
    assert f.atributos.carisma == 0
    assert f.descricao.tamanho == TamanhoEnum.MEDIO
    assert f.status.deslocamento == 6.0


def test_golem_desperto_bronze_pequeno_cinco_slots_sem_dupla_contagem():
    f = _ficha(
        "Golem Desperto",
        regras_opcionais_ativas=["racas_abertas"],
        golem_config={"chassi": "bronze", "fonte_energia": "alquimica", "tamanho": "pequeno"},
        escolhas_atributos_raciais=["forca", "constituicao"],
        atributos_raciais_abertos={
            "forca": 1,
            "destreza": 1,
            "constituicao": 1,
            "inteligencia": 1,
            "sabedoria": -1,
        },
    )
    slots, _ = obter_slots_raciais(f)
    # base (for +1, car -1) + pequeno (des +1) + bronze (2 escolhas +1)
    assert slots == [1, 1, 1, 1, -1]

    f = atualizar_ficha(f)
    assert f.atributos.forca == 1
    assert f.atributos.destreza == 1
    assert f.atributos.constituicao == 1
    assert f.atributos.inteligencia == 1
    assert f.atributos.sabedoria == -1
    assert f.atributos.carisma == 0
    assert f.descricao.tamanho == TamanhoEnum.PEQUENO


def test_golem_desperto_espelhos_medio_cancela_parcial_carisma():
    f = _ficha(
        "Golem Desperto",
        golem_config={"chassi": "espelhos", "fonte_energia": "alquimica", "tamanho": "medio"},
    )
    slots, padrao = obter_slots_raciais(f)
    # base (for +1, car -1) + espelhos (car +2, sab +1, con -1) => for +1, car +1, sab +1, con -1
    assert padrao == {"forca": 1, "carisma": 1, "sabedoria": 1, "constituicao": -1}
    assert slots == [1, 1, 1, -1]


def test_duende_sem_slots_nao_quebra():
    f = _ficha("Duende", regras_opcionais_ativas=["racas_abertas"])
    slots, padrao = obter_slots_raciais(f)
    assert slots == []
    assert padrao == {}

    f = atualizar_ficha(f)
    assert f.atributos.forca == 0


def test_validacao_antifraude_filtra_forjados_duplicados_e_invalidos():
    f = _ficha(
        "Anão",
        regras_opcionais_ativas=["racas_abertas"],
        atributos_raciais_abertos={
            "forca": 2,
            "destreza": 2,       # repetindo +2 (só existe 1 slot +2 em Anão)
            "inteligencia": 5,   # valor forjado
            "sorte": 1,          # chave inválida
            "constituicao": -1,
        },
    )
    slots, _ = obter_slots_raciais(f)
    assert slots == [2, 1, -1]
    validado = validar_atributos_raciais_abertos(f, slots)
    assert validado == {"forca": 2, "constituicao": -1}

    f = atualizar_ficha(f)
    assert f.atributos.forca == 2
    assert f.atributos.destreza == 0
    assert f.atributos.inteligencia == 0
    assert f.atributos.constituicao == -1


def test_fallback_quando_racas_abertas_ativo_com_mapa_vazio():
    f_anao = _ficha("Anão", regras_opcionais_ativas=["racas_abertas"], atributos_raciais_abertos={})
    f_anao = atualizar_ficha(f_anao)
    assert f_anao.atributos.constituicao == 2
    assert f_anao.atributos.sabedoria == 1
    assert f_anao.atributos.destreza == -1

    f_hum = _ficha(
        "Humano",
        regras_opcionais_ativas=["racas_abertas"],
        atributos_raciais_abertos={},
        escolhas_atributos_raciais=["forca", "inteligencia", "carisma"],
    )
    f_hum = atualizar_ficha(f_hum)
    assert f_hum.atributos.forca == 1
    assert f_hum.atributos.inteligencia == 1
    assert f_hum.atributos.carisma == 1


def test_isolamento_opt_in_ignora_mapa_aberto_quando_regra_desligada():
    f = _ficha(
        "Anão",
        regras_opcionais_ativas=[],
        atributos_raciais_abertos={"inteligencia": 2, "carisma": 1, "forca": -1},
    )
    f = atualizar_ficha(f)
    assert f.atributos.constituicao == 2
    assert f.atributos.sabedoria == 1
    assert f.atributos.destreza == -1
    assert f.atributos.inteligencia == 0
    assert f.atributos.carisma == 0
    assert f.atributos.forca == 0
