# -*- coding: utf-8 -*-
"""Testes de atributo na rolagem de dano de armas e ataques naturais (T20 JdA p.142, 148, 224 + suplementos)."""
from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Item, Magia, Personagem
from src.regras import atualizar_ficha
from src.regras.situacionais import id_toggle


def _ficha(
    raca="Humano",
    classe="Guerreiro",
    nivel=5,
    forca=0,
    destreza=0,
    inteligencia=0,
    sabedoria=0,
    carisma=0,
    habilidades=None,
    itens=None,
    condicoes=None,
    regras_opcionais=None,
    magias=None,
):
    f = Personagem(
        cabecalho=Cabecalho(nome="TesteDano", raca=raca, nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(
            forca=forca,
            destreza=destreza,
            constituicao=1,
            inteligencia=inteligencia,
            sabedoria=sabedoria,
            carisma=carisma,
        ),
        suplementos_ativos=["T20 JdA", "Ameaças de Arton", "Heróis de Arton", "Deuses de Arton"],
        habilidades=list(habilidades or []),
        condicoes_ativas=list(condicoes or []),
        regras_opcionais_ativas=list(regras_opcionais or []),
    )
    if magias:
        f.combate.magias = list(magias)
    for it in (itens or []):
        f.inventario.equipamentos.append(it if isinstance(it, Item) else Item(nome=it, tipo="Arma", equipado=True))
    return atualizar_ficha(f)


def test_corpo_a_corpo_aplica_forca_positiva_zero_e_negativa():
    f_pos = _ficha(forca=4, itens=["Machado de guerra"])
    atk_pos = next(a for a in f_pos.combate.ataques if a.nome == "Machado de guerra")
    assert atk_pos.dano == "1d12+4"
    assert "Atributo (FOR): +4" in atk_pos.dano_fontes
    assert atk_pos.dano_fontes[-1] == "Total: 1d12+4"

    f_zero = _ficha(forca=0, itens=["Espada longa"])
    atk_zero = next(a for a in f_zero.combate.ataques if a.nome == "Espada longa")
    assert atk_zero.dano == "1d8"
    assert not any("Atributo (" in s for s in atk_zero.dano_fontes)

    f_neg = _ficha(forca=-2, itens=["Espada longa"])
    atk_neg = next(a for a in f_neg.combate.ataques if a.nome == "Espada longa")
    assert atk_neg.dano == "1d8-2"
    assert "Atributo (FOR): -2" in atk_neg.dano_fontes


def test_arremesso_aplica_forca_e_permite_des_com_acuidade():
    # Azagaia (T20 JdA), Chakram (Heróis) e Shuriken (Ameaças) aplicam FOR no dano
    f = _ficha(forca=3, destreza=1, itens=["Azagaia", "Chakram", "Shuriken"])
    por_nome = {a.nome: a for a in f.combate.ataques}
    assert por_nome["Azagaia"].dano == "1d6+3"
    assert por_nome["Chakram"].dano == "1d6+3"
    assert por_nome["Shuriken"].dano == "1d4+3"

    # Com Acuidade com Arma e DES > FOR, arremesso usa DES no dano
    f_ac = _ficha(
        forca=1,
        destreza=4,
        habilidades=[Habilidade(nome="Acuidade com Arma", tipo="Poder Geral (Combate)")],
        itens=["Azagaia"],
    )
    az = next(a for a in f_ac.combate.ataques if a.nome == "Azagaia")
    assert az.dano == "1d6+4"
    assert "Atributo (DES — Acuidade com Arma): +4" in az.dano_fontes


def test_disparo_sem_forca_exceto_for_no_dano_e_estilo_de_disparo():
    # Besta leve, Arco curto, Pistola não aplicam FOR; Arco longo, Funda, Arco de guerra e Balestra aplicam FOR
    f = _ficha(
        forca=4,
        destreza=3,
        itens=["Besta leve", "Arco curto", "Pistola", "Arco longo", "Funda", "Arco de guerra", "Balestra"],
    )
    por_nome = {a.nome: a for a in f.combate.ataques}
    assert por_nome["Besta leve"].dano == "1d8"
    assert por_nome["Arco curto"].dano == "1d6"
    assert por_nome["Pistola"].dano == "2d6"
    assert por_nome["Arco longo"].dano == "1d8+4"
    assert por_nome["Funda"].dano == "1d4+4"
    assert por_nome["Arco de guerra"].dano == "1d12+4"
    assert por_nome["Balestra"].dano == "1d12+4"

    # FOR negativa também se aplica em Arco longo / Funda (T20 JdA p.148)
    f_neg = _ficha(forca=-1, itens=["Arco longo", "Besta leve"])
    por_neg = {a.nome: a for a in f_neg.combate.ataques}
    assert por_neg["Arco longo"].dano == "1d8-1"
    assert por_neg["Besta leve"].dano == "1d8"

    # Estilo de Disparo soma DES em armas de disparo e acumula com FOR do Arco longo
    f_ed = _ficha(
        forca=2,
        destreza=4,
        habilidades=[Habilidade(nome="Estilo de Disparo", tipo="Poder Geral (Combate)", efeitos={"dano_atributo_extra": "des"})],
        itens=["Arco curto", "Arco longo", "Espada longa"],
    )
    por_ed = {a.nome: a for a in f_ed.combate.ataques}
    assert por_ed["Arco curto"].dano == "1d6+4"
    assert "Estilo de Disparo (DES): +4" in por_ed["Arco curto"].dano_fontes
    assert por_ed["Arco longo"].dano == "1d8+6"  # FOR (+2) + Estilo de Disparo DES (+4)
    assert por_ed["Espada longa"].dano == "1d8+2"  # CaC não recebe Estilo de Disparo


def test_substituicoes_atributo_dano_acuidade_armeiro_balistica_ayrelynn_adaga_arma_magica():
    # Adaga sem Acuidade: DES só no ataque, dano continua FOR
    f_adaga = _ficha(
        forca=1,
        destreza=4,
        itens=[Item(nome="Adaga", tipo="Arma", equipado=True, atributo_ataque="des")],
    )
    adaga = next(a for a in f_adaga.combate.ataques if a.nome == "Adaga")
    assert adaga.atributo_ataque_usado == "des"
    assert adaga.dano == "1d4+1"  # FOR (+1), não DES (+4)

    # Florete com Acuidade com Arma + atributo_ataque="des": DES no ataque E no dano
    f_ac = _ficha(
        forca=0,
        destreza=4,
        habilidades=[Habilidade(nome="Acuidade com Arma", tipo="Poder Geral (Combate)")],
        itens=[Item(nome="Florete", tipo="Arma", equipado=True, atributo_ataque="des")],
    )
    florete = next(a for a in f_ac.combate.ataques if a.nome == "Florete")
    assert florete.dano == "1d6+4"
    assert "Atributo (DES — Acuidade com Arma): +4" in florete.dano_fontes

    # Armeiro (Inventor) com atributo_ataque="int": INT no ataque E no dano
    f_arm = _ficha(
        classe="Inventor",
        forca=0,
        inteligencia=5,
        habilidades=[Habilidade(nome="Armeiro", tipo="Poder de Inventor", efeitos={"armeiro_int_corpo_a_corpo": True})],
        itens=[Item(nome="Espada longa", tipo="Arma", equipado=True, atributo_ataque="int")],
    )
    esp = next(a for a in f_arm.combate.ataques if a.nome == "Espada longa")
    assert esp.dano == "1d8+5"
    assert "Atributo (INT — Armeiro): +5" in esp.dano_fontes

    # Balística + Estilo de Disparo com atributo_ataque="int": INT no dano
    f_bal = _ficha(
        classe="Inventor",
        destreza=1,
        inteligencia=5,
        habilidades=[
            Habilidade(nome="Balística", tipo="Poder de Inventor", efeitos={"balistica_int_distancia": True}),
            Habilidade(nome="Estilo de Disparo", tipo="Poder Geral (Combate)", efeitos={"dano_atributo_extra": "des"}),
        ],
        itens=[Item(nome="Besta leve", tipo="Arma", equipado=True, atributo_ataque="int")],
    )
    besta = next(a for a in f_bal.combate.ataques if a.nome == "Besta leve")
    assert besta.dano == "1d8+5"
    assert "Estilo de Disparo (INT — Balística): +5" in besta.dano_fontes

    # Tradição de Ayrelynn + Estilo de Disparo com arma de fogo + atributo_ataque="sab": SAB no dano
    f_ayr = _ficha(
        raca="Anão",
        destreza=1,
        sabedoria=4,  # +1 racial Anão = +5
        habilidades=[
            Habilidade(nome="Tradição de Ayrelynn", tipo="Poder Geral (Raça)", efeitos={"proficiencia_add": ["Armas de Fogo"]}),
            Habilidade(nome="Estilo de Disparo", tipo="Poder Geral (Combate)", efeitos={"dano_atributo_extra": "des"}),
        ],
        itens=[Item(nome="Pistola", tipo="Arma", equipado=True, atributo_ataque="sab")],
    )
    pistola = next(a for a in f_ayr.combate.ataques if a.nome == "Pistola")
    assert pistola.dano == "2d6+5"
    assert "Estilo de Disparo (SAB — Tradição de Ayrelynn): +5" in pistola.dano_fontes

    # Arma Mágica (T20 JdA p.176): troca só o ataque, dano continua FOR
    f_am = _ficha(
        classe="Arcanista",
        forca=1,
        carisma=5,
        magias=[Magia(nome="Arma Mágica", circulo=1, escola="Transmutação", custo_pm=1, atributo_chave="carisma")],
        itens=[Item(nome="Bordão", tipo="Arma", equipado=True, atributo_ataque="car")],
    )
    bordao = next(a for a in f_am.combate.ataques if a.nome == "Bordão")
    assert bordao.atributo_ataque_usado == "car"
    assert bordao.dano == "1d6/1d6+1"


def test_armas_naturais_e_armas_sem_dano():
    # Minotauro (FOR +2 racial + 2 base = +4) -> Chifres 1d6+4
    f_min = _ficha(raca="Minotauro", forca=2)
    chifres = next(a for a in f_min.combate.ataques if a.nome == "Chifres")
    assert chifres.dano == "1d6+4"
    assert "Atributo (FOR): +4" in chifres.dano_fontes

    # Rede e Desmontador não têm dano e não devem virar "-+4"
    f_sem = _ficha(forca=4, itens=["Rede", "Desmontador"])
    por_sem = {a.nome: a for a in f_sem.combate.ataques}
    assert por_sem["Rede"].dano == "-"
    assert por_sem["Desmontador"].dano == "—"


def test_regressao_oric_metalbeard_forca_e_situacionais_consolidados():
    """Regressão direta do bug reportado na ficha do Oric Metalbeard (Anão Guerreiro 11, FOR 4, Machado de guerra Adamante)."""
    f = _ficha(
        raca="Anão",
        classe="Guerreiro",
        nivel=11,
        forca=4,
        habilidades=[
            Habilidade(nome="Estilo de Duas Mãos", tipo="Poder Geral (Combate)"),
            Habilidade(nome="Ataque Poderoso", tipo="Poder Geral (Combate)"),
            Habilidade(nome="Sanguinário", tipo="Poder Geral (Combate)"),
            Habilidade(nome="Executor", tipo="Poder de Guerreiro"),
        ],
        itens=[
            Item(
                nome="Machado de guerra",
                tipo="Arma",
                equipado=True,
                melhorias=["Material especial"],
                material_especial="Adamante",
            )
        ],
        condicoes=[
            id_toggle("Estilo de Duas Mãos", "duas_maos"),
            id_toggle("Ataque Poderoso", "ativo"),
            id_toggle("Sanguinário", "sede"),
            id_toggle("Executor", "ferido"),
        ],
    )
    machado = next(a for a in f.combate.ataques if a.nome == "Machado de guerra")
    # 1d12 -> Adamante 3d6; FOR (+4) + Duas Mãos (+5) + Ataque Poderoso (+5) + Sanguinário (+1) = +15; Executor (+1d6)
    assert machado.dano == "3d6+1d6+15"
    assert "Atributo (FOR): +4" in machado.dano_fontes
    assert machado.dano_fontes[-1] == "Total: 3d6+1d6+15"


def test_abencoar_arma_arremesso_potente_e_clava_grao():
    # Abençoar Arma (ativo + atributo_ataque="sab"): +1 passo e usa SAB no ataque e no dano
    f_ab = _ficha(
        classe="Clérigo",
        forca=1,
        sabedoria=5,
        habilidades=[Habilidade(nome="Abençoar Arma", tipo="Poder de Clérigo")],
        condicoes=[id_toggle("Abençoar Arma", "ativo")],
        itens=[Item(nome="Maça", tipo="Arma", equipado=True, atributo_ataque="sab")],
    )
    maca = next(a for a in f_ab.combate.ataques if a.nome == "Maça")
    assert maca.atributo_ataque_usado == "sab"
    assert maca.dano == "1d10+5"  # 1d8 -> +1 passo (1d10), SAB (+5)
    assert "Atributo (SAB — Abençoar Arma): +5" in maca.dano_fontes

    # Arremesso Potente libera FOR no ataque de arma de arremesso e mantém FOR no dano
    f_ap = _ficha(
        forca=4,
        destreza=1,
        habilidades=[Habilidade(nome="Arremesso Potente", tipo="Poder Geral (Combate)")],
        itens=[Item(nome="Azagaia", tipo="Arma", equipado=True, atributo_ataque="for")],
    )
    az = next(a for a in f_ap.combate.ataques if a.nome == "Azagaia")
    assert az.atributo_ataque_usado == "for"
    assert az.dano == "1d6+4"

    # Clava-grão (Heróis de Arton): soma SAB no dano; se já usa SAB (Abençoar Arma), recebe +2
    f_cg = _ficha(classe="Druida", forca=1, sabedoria=4, itens=["Clava-grão"])
    cg = next(a for a in f_cg.combate.ataques if a.nome == "Clava-grão")
    assert cg.dano == "1d6+5"  # FOR (+1) + Clava-grão SAB (+4)
    assert "Clava-grão (SAB): +4" in cg.dano_fontes

    f_cg_ab = _ficha(
        classe="Clérigo",
        forca=1,
        sabedoria=4,
        habilidades=[Habilidade(nome="Abençoar Arma", tipo="Poder de Clérigo")],
        condicoes=[id_toggle("Abençoar Arma", "ativo")],
        itens=[Item(nome="Clava-grão", tipo="Arma", equipado=True, atributo_ataque="sab")],
    )
    cg_ab = next(a for a in f_cg_ab.combate.ataques if a.nome == "Clava-grão")
    assert cg_ab.dano == "1d8+6"  # 1d6 -> 1d8 (+1 passo), SAB (+4) + Clava-grão (+2)
    assert "Clava-grão (já usa SAB): +2" in cg_ab.dano_fontes

