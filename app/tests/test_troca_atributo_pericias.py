# -*- coding: utf-8 -*-
"""Testes completos de troca de atributo-chave de perícias (auditoria dos 7 livros)."""
from src.models import (
    Atributos,
    Cabecalho,
    ClasseInfo,
    DistincaoPersonagem,
    Habilidade,
    Item,
    Personagem,
)
from src.regras import atualizar_ficha
from src.regras.custo_magia import obter_atributo_chave_magia
from src.regras.situacionais import id_toggle, listar_situacionais


def _ficha(
    *,
    raca: str = "Humano",
    origem: str = "",
    deus: str = "",
    classe: str = "Guerreiro",
    subclasse: str = "",
    nivel: int = 1,
    atributos: Atributos = None,
    habilidades=None,
    distincoes=None,
    condicoes=None,
    equipamentos=None,
) -> Personagem:
    f = Personagem(
        cabecalho=Cabecalho(
            nome="Teste Swap",
            raca=raca,
            origem=origem,
            deus=deus,
            nivel_total=nivel,
        ),
        classes=[ClasseInfo(nome=classe, subclasse=subclasse, nivel=nivel, primaria=True)],
        atributos_base=atributos
        or Atributos(forca=3, destreza=2, constituicao=1, inteligencia=4, sabedoria=5, carisma=6),
        habilidades=list(habilidades or []),
        distincoes=list(distincoes or []),
        condicoes_ativas=list(condicoes or []),
    )
    if equipamentos:
        f.inventario.equipamentos = list(equipamentos)
    return f


# ── 1. Regressão de habilidades já existentes ──
def test_regressao_existentes():
    f_hynne = _ficha(raca="Hynne")
    atualizar_ficha(f_hynne)
    assert "des" in f_hynne.pericias["Atletismo"].atributos_possiveis
    assert "Pequeno e Rechonchudo" in f_hynne.pericias["Atletismo"].fontes_atributos.get("des", [])

    f_esp = _ficha(
        origem="Espião",
        habilidades=[
            Habilidade(
                nome="Origem Especial: Espião",
                tipo="Origem",
                escolhas_aplicadas={"pericia_carisma": "Investigação"},
            )
        ],
    )
    atualizar_ficha(f_esp)
    assert "car" in f_esp.pericias["Investigação"].atributos_possiveis
    assert "Origem Especial: Espião" in f_esp.pericias["Investigação"].fontes_atributos.get("car", [])

    from src.dados_poderes_concedidos import DADOS_PODERES_CONCEDIDOS
    f_ali = _ficha(
        deus="Allihanna",
        habilidades=[
            Habilidade(
                nome="Compreender os Ermos",
                tipo="Poder Concedido",
                efeitos=dict(DADOS_PODERES_CONCEDIDOS["Compreender os Ermos"]["efeitos"]),
            )
        ],
    )
    atualizar_ficha(f_ali)
    assert "sab" in f_ali.pericias["Adestramento"].atributos_possiveis


# ── 2. Correção dos 3 bugs ──
def test_bug_acrobatico_atletismo_des():
    from src.dados_habilidades import HABILIDADES_GERAIS
    f = _ficha(
        habilidades=[
            Habilidade(
                nome="Acrobático",
                tipo="Poder Geral (Destino)",
                efeitos=dict(HABILIDADES_GERAIS["Acrobatico"]["efeitos"]),
            )
        ]
    )
    atualizar_ficha(f)
    atl = f.pericias["Atletismo"]
    assert "des" in atl.atributos_possiveis
    assert atl.atributo_selecionado == "for"  # mantém padrão até o jogador alternar
    assert "Acrobático" in atl.fontes_atributos.get("des", [])


def test_bug_vitalidade_das_fadas_soma_car_nao_troca():
    from src.dados_poderes_gerais_herois import DADOS_PODERES_GERAIS_HEROIS
    f_sem = _ficha(raca="Sílfide")
    atualizar_ficha(f_sem)
    fort_sem = f_sem.pericias["Fortitude"].total

    f_com = _ficha(
        raca="Sílfide",
        habilidades=[
            Habilidade(
                nome="Vitalidade das Fadas",
                tipo="Poder Geral (Raça)",
                efeitos=dict(DADOS_PODERES_GERAIS_HEROIS["HA_Raca_Vitalidade_Fadas"]["efeitos"]),
            )
        ],
    )
    atualizar_ficha(f_com)
    fort_com = f_com.pericias["Fortitude"]
    assert "car" not in fort_com.atributos_possiveis
    assert fort_com.total == fort_sem + f_com.atributos.carisma


def test_bug_familiar_rato_eiradaan_usa_sab():
    # Mago humano -> int
    f_mago = _ficha(
        classe="Arcanista",
        subclasse="Mago",
        habilidades=[Habilidade(nome="Familiar", tipo="Poder de Arcanista", escolhas_aplicadas={"familiar": "Rato"})],
    )
    atualizar_ficha(f_mago)
    assert "int" in f_mago.pericias["Fortitude"].atributos_possiveis

    # Feiticeiro humano -> car
    f_feit = _ficha(
        classe="Arcanista",
        subclasse="Feiticeiro",
        habilidades=[Habilidade(nome="Familiar", tipo="Poder de Arcanista", escolhas_aplicadas={"familiar": "Rato"})],
    )
    atualizar_ficha(f_feit)
    assert "car" in f_feit.pericias["Fortitude"].atributos_possiveis

    # Eiradaan com Magia Instintiva ativa -> sab
    f_eir = _ficha(
        raca="Eiradaan",
        classe="Arcanista",
        subclasse="Feiticeiro",
        habilidades=[Habilidade(nome="Familiar", tipo="Poder de Arcanista", escolhas_aplicadas={"familiar": "Rato"})],
        condicoes=["magia_instintiva_sab"],
    )
    atualizar_ficha(f_eir)
    assert "sab" in f_eir.pericias["Fortitude"].atributos_possiveis


# ── 3. 5 Passivas (Deuses Menores & Distinções) ──
def test_passiva_cancao_divina_completa():
    from src.dados_deuses_menores import DADOS_PODERES_CONCEDIDOS_MENORES
    efeitos_cd = dict(DADOS_PODERES_CONCEDIDOS_MENORES["Canção Divina"]["efeitos"])
    attrs = Atributos(forca=0, destreza=0, constituicao=0, inteligencia=0, sabedoria=5, carisma=1)

    # Sem cancao_divina_sab: Bardo continua usando CAR em CD e PM
    f_off = _ficha(
        deus="Canora",
        classe="Bardo",
        atributos=attrs,
        habilidades=[Habilidade(nome="Canção Divina", tipo="Poder Concedido", efeitos=efeitos_cd)],
    )
    atualizar_ficha(f_off)
    assert "sab" in f_off.pericias["Atuação"].atributos_possiveis
    assert "Canção Divina" in f_off.pericias["Atuação"].fontes_atributos.get("sab", [])
    assert any(m.nome == "Despedaçar" for m in f_off.combate.magias)
    assert obter_atributo_chave_magia(f_off, "Bardo") == "carisma"

    # Com cancao_divina_sab: Bardo passa a usar SAB em CD e PM
    f_on = _ficha(
        deus="Canora",
        classe="Bardo",
        atributos=attrs,
        habilidades=[Habilidade(nome="Canção Divina", tipo="Poder Concedido", efeitos=dict(efeitos_cd))],
        condicoes=["cancao_divina_sab"],
    )
    atualizar_ficha(f_on)
    assert obter_atributo_chave_magia(f_on, "Bardo") == "sabedoria"
    assert f_on.combate.cd_magias == f_off.combate.cd_magias + 4
    assert f_on.status.pm.maximo == f_off.status.pm.maximo + 4


def test_passivas_distincoes_retorica_disfarce_medicas_tradicao():
    # Senador -> Retórica Impecável: Nobreza +2 e opção CAR
    f_sen = _ficha(distincoes=[DistincaoPersonagem(nome="Senador", admitido=True)])
    atualizar_ficha(f_sen)
    nob = f_sen.pericias["Nobreza"]
    assert "car" in nob.atributos_possiveis
    assert "Retórica Impecável" in nob.fontes_atributos.get("car", [])
    assert any("Retórica Impecável" in s for s in nob.fontes_bonus)

    # Infiltrador de Wynlla -> Disfarce Mental (passivo): Enganação opção INT
    f_inf = _ficha(
        distincoes=[DistincaoPersonagem(nome="Infiltrador de Wynlla", admitido=True, poderes=["Disfarce Mental"])]
    )
    atualizar_ficha(f_inf)
    eng = f_inf.pericias["Enganação"]
    assert "int" in eng.atributos_possiveis
    assert "Disfarce Mental" in eng.fontes_atributos.get("int", [])

    # Médico de Salistick -> Ciências Médicas: Cura opção INT (sem +2 sozinho)
    f_med = _ficha(distincoes=[DistincaoPersonagem(nome="Médico de Salistick", admitido=True)])
    atualizar_ficha(f_med)
    cura = f_med.pericias["Cura"]
    assert "int" in cura.atributos_possiveis
    assert not any("Ciências Médicas" in s for s in cura.fontes_bonus)

    # Médico de Salistick + Gênio Inovador (Cura): já usa INT -> recebe +2
    f_med2 = _ficha(
        classe="Inventor",
        nivel=17,
        distincoes=[DistincaoPersonagem(nome="Médico de Salistick", admitido=True)],
        habilidades=[
            Habilidade(
                nome="Gênio Inovador",
                tipo="Poder de Inventor",
                escolhas_aplicadas={"pericia_1": "Cura"},
            )
        ],
    )
    atualizar_ficha(f_med2)
    cura2 = f_med2.pericias["Cura"]
    assert any("Ciências Médicas" in s and "+2" in s for s in cura2.fontes_bonus)

    # Drogadora -> Tradição da Cura: Ofício (alquimista) com SAB e SEM +2 espúrio pelo padrão livre
    f_drog = _ficha(distincoes=[DistincaoPersonagem(nome="Drogadora", admitido=True)])
    atualizar_ficha(f_drog)
    alq = f_drog.pericias["Ofício (alquimista)"]
    assert "sab" in alq.atributos_possiveis
    assert "Tradição da Cura" in alq.fontes_atributos.get("sab", [])
    assert not any("Tradição da Cura" in s for s in alq.fontes_bonus)

    # Drogadora + outra habilidade concedendo SAB em Ofício (alquimista) -> recebe +2
    f_drog2 = _ficha(
        distincoes=[DistincaoPersonagem(nome="Drogadora", admitido=True)],
        habilidades=[
            Habilidade(
                nome="Efeito Externo Alquimista",
                tipo="Geral",
                efeitos={"pericia_atributo_opcao": {"Ofício (alquimista)": "sab"}},
            )
        ],
    )
    atualizar_ficha(f_drog2)
    alq2 = f_drog2.pericias["Ofício (alquimista)"]
    assert any("Tradição da Cura" in s and "+2" in s for s in alq2.fontes_bonus)


# ── 4. 2 Escolhas permanentes ──
def test_escolhas_falatorio_criativo_e_genio_inovador():
    # Falatório Criativo aceita perícia de Carisma
    f_ok = _ficha(
        raca="Goblin",
        habilidades=[
            Habilidade(
                nome="Falatório Criativo",
                tipo="Poder Geral (Raça)",
                escolhas_aplicadas={"pericia_int": "Enganação"},
            )
        ],
    )
    atualizar_ficha(f_ok)
    assert "int" in f_ok.pericias["Enganação"].atributos_possiveis
    assert "Falatório Criativo" in f_ok.pericias["Enganação"].fontes_atributos.get("int", [])

    # Falatório Criativo rejeita perícia não-Carisma
    f_bad = _ficha(
        raca="Goblin",
        habilidades=[
            Habilidade(
                nome="Falatório Criativo",
                tipo="Poder Geral (Raça)",
                escolhas_aplicadas={"pericia_int": "Atletismo"},
            )
        ],
    )
    atualizar_ficha(f_bad)
    assert "int" not in f_bad.pericias["Atletismo"].atributos_possiveis

    # Gênio Inovador libera INT em 2 perícias escolhidas
    f_gen = _ficha(
        classe="Inventor",
        nivel=17,
        habilidades=[
            Habilidade(
                nome="Gênio Inovador",
                tipo="Poder de Inventor",
                escolhas_aplicadas={"pericia_1": "Fortitude", "pericia_2": "Percepção"},
            )
        ],
    )
    atualizar_ficha(f_gen)
    assert "int" in f_gen.pericias["Fortitude"].atributos_possiveis
    assert "int" in f_gen.pericias["Percepção"].atributos_possiveis
    assert "Gênio Inovador" in f_gen.pericias["Fortitude"].fontes_atributos.get("int", [])


# ── 5. 5 Toggles situacionais ──
def test_toggles_situacionais_troca_atributo():
    # Língua dos Becos OFF vs ON
    tid_lb = id_toggle("Língua dos Becos", "for_car")
    f_lb = _ficha(classe="Lutador", habilidades=[Habilidade(nome="Língua dos Becos", tipo="Poder de Lutador")])
    atualizar_ficha(f_lb)
    for p_car in ("Adestramento", "Atuação", "Diplomacia", "Enganação", "Intimidação", "Jogatina"):
        assert "for" not in f_lb.pericias[p_car].atributos_possiveis

    f_lb.condicoes_ativas = [tid_lb]
    f_lb.pericias["Diplomacia"].atributo_selecionado = "for"
    atualizar_ficha(f_lb)
    for p_car in ("Adestramento", "Atuação", "Diplomacia", "Enganação", "Intimidação", "Jogatina"):
        assert "for" in f_lb.pericias[p_car].atributos_possiveis
    assert f_lb.pericias["Diplomacia"].atributo_selecionado == "for"

    # Ao desligar o toggle, volta para o atributo padrão ("car")
    f_lb.condicoes_ativas = []
    atualizar_ficha(f_lb)
    assert f_lb.pericias["Diplomacia"].atributo_selecionado == "car"
    assert "for" not in f_lb.pericias["Diplomacia"].atributos_possiveis

    # Sarado OFF vs ON
    tid_sar = id_toggle("Sarado", "diplomacia_for")
    f_sar = _ficha(classe="Lutador", habilidades=[Habilidade(nome="Sarado", tipo="Poder de Lutador")])
    atualizar_ficha(f_sar)
    assert "for" not in f_sar.pericias["Diplomacia"].atributos_possiveis
    f_sar.condicoes_ativas = [tid_sar]
    atualizar_ficha(f_sar)
    assert "for" in f_sar.pericias["Diplomacia"].atributos_possiveis

    # Lógica Gnômica OFF vs ON (exclui Luta e Pontaria)
    tid_lg = id_toggle("Lógica Gnômica", "int_pericia")
    f_lg = _ficha(raca="Kliren", habilidades=[Habilidade(nome="Lógica Gnômica", tipo="Poder Geral (Raça)")])
    atualizar_ficha(f_lg)
    assert "int" not in f_lg.pericias["Atletismo"].atributos_possiveis
    f_lg.condicoes_ativas = [tid_lg]
    atualizar_ficha(f_lg)
    assert "int" in f_lg.pericias["Atletismo"].atributos_possiveis
    assert "int" in f_lg.pericias["Vontade"].atributos_possiveis
    assert "int" not in f_lg.pericias["Luta"].atributos_possiveis
    assert "int" not in f_lg.pericias["Pontaria"].atributos_possiveis

    # Disfarce Mental (toggle sob Disfarce Ilusório) OFF vs ON
    tid_dm = id_toggle("Disfarce Mental", "disfarce_ilusorio")
    f_dm = _ficha(
        distincoes=[DistincaoPersonagem(nome="Infiltrador de Wynlla", admitido=True, poderes=["Disfarce Mental"])]
    )
    atualizar_ficha(f_dm)
    assert "int" in f_dm.pericias["Enganação"].atributos_possiveis  # passivo sempre ativo
    assert "int" not in f_dm.pericias["Atletismo"].atributos_possiveis
    f_dm.condicoes_ativas = [tid_dm]
    atualizar_ficha(f_dm)
    assert "int" in f_dm.pericias["Atletismo"].atributos_possiveis
    assert "int" in f_dm.pericias["Luta"].atributos_possiveis

    # Leque: não equipado -> sem toggle; equipado + ON -> Vontade libera CAR
    tid_lq = id_toggle("Leque", "vontade_car")
    f_lq = _ficha(equipamentos=[Item(nome="Leque", quantidade=1, equipado=False)])
    assert not any(e["id"] == tid_lq for e in listar_situacionais(f_lq))
    f_lq.inventario.equipamentos[0].equipado = True
    assert any(e["id"] == tid_lq for e in listar_situacionais(f_lq))
    atualizar_ficha(f_lq)
    assert "car" not in f_lq.pericias["Vontade"].atributos_possiveis
    f_lq.condicoes_ativas = [tid_lq]
    atualizar_ficha(f_lq)
    assert "car" in f_lq.pericias["Vontade"].atributos_possiveis
    assert "Leque" in f_lq.pericias["Vontade"].fontes_atributos.get("car", [])
