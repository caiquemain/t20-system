# -*- coding: utf-8 -*-
"""Testes de regressão da Revisão do Livro Básico (T20 JdA v1.3) — Fase 1."""

from src.dados_escolhas import PODERES_COM_ESCOLHA, montar_catalogo_escolhas
from src.dados_habilidades import HABILIDADES_GERAIS
from src.dados_habilidades_classe import DADOS_HABILIDADES_CLASSE
from src.dados_poderes_concedidos import DADOS_PODERES_CONCEDIDOS
from src.dados_poderes_tormenta import DADOS_PODERES_TORMENTA
from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Item, Magia, Personagem
from src.regras import atualizar_ficha
from src.regras.custo_magia import calcular_custo_magia
from src.regras.situacionais import id_toggle


def _ficha(classe="Guerreiro", nivel=5, raca="Humano", **attrs):
    base = dict(forca=3, destreza=2, constituicao=3, inteligencia=2, sabedoria=3, carisma=2)
    base.update(attrs)
    return Personagem(
        cabecalho=Cabecalho(nome="Teste JdA", raca=raca, nivel_total=nivel),
        atributos_base=Atributos(**base),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
    )


def _hab_classe(chave, escolhas=None):
    d = DADOS_HABILIDADES_CLASSE[chave]
    return Habilidade(
        nome=d["nome"],
        tipo=d.get("tipo", "Poder de Classe"),
        descricao=d.get("descricao", ""),
        fonte=d.get("classe", "Classe"),
        efeitos=dict(d.get("efeitos") or {}),
        escolhas_aplicadas=dict(escolhas or {}),
    )


def _hab_geral(chave, escolhas=None):
    d = HABILIDADES_GERAIS[chave]
    return Habilidade(
        nome=d["nome"],
        tipo=d.get("tipo", "Poder Geral"),
        descricao=d.get("descricao", ""),
        fonte="Geral",
        efeitos=dict(d.get("efeitos") or {}),
        escolhas_aplicadas=dict(escolhas or {}),
    )


def _hab_concedido(nome, escolhas=None):
    d = DADOS_PODERES_CONCEDIDOS[nome]
    return Habilidade(
        nome=d["nome"],
        tipo="Poder Concedido",
        descricao=d.get("descricao", ""),
        fonte="Devoção: Teste",
        efeitos=dict(d.get("efeitos") or {}),
        escolhas_aplicadas=dict(escolhas or {}),
    )


def _hab_tormenta(chave):
    d = DADOS_PODERES_TORMENTA[chave]
    return Habilidade(
        nome=d["nome"],
        tipo="Poder da Tormenta",
        descricao=d.get("descricao", ""),
        fonte="Tormenta",
        efeitos=dict(d.get("efeitos") or {}),
    )


# ─── BLOCO 1: COMBATE, CONCEDIDOS E FILTROS SITUACIONAIS ──────────────────────


def test_en_garde_e_bravata_imprudente_alteram_ataque_e_critico():
    f = _ficha(classe="Bucaneiro", nivel=5, destreza=3, forca=1)
    f.inventario.equipamentos.append(Item(nome="Florete", quantidade=1, equipado=True))
    f.habilidades.extend([
        _hab_classe("BUCANEIRO_EN_GARDE"),
        _hab_classe("BUCANEIRO_BRAVATA_IMPRUDENTE"),
    ])
    atualizar_ficha(f)
    atk_off = next(a for a in f.combate.ataques if a.nome == "Florete")
    atq_base = int(atk_off.bonus_ataque)
    assert atk_off.critico == "18"  # Florete base 18/x2

    f.condicoes_ativas.extend(["en_garde", "bravata_imprudente"])
    atualizar_ficha(f)
    atk_on = next(a for a in f.combate.ataques if a.nome == "Florete")
    # Bravata Imprudente (+2 ataque) + En Garde (+2 margem) + Bravata (+2 margem) -> 18 - 4 = 14/x2
    assert int(atk_on.bonus_ataque) == atq_base + 2
    assert atk_on.critico == "14/x2"
    assert any("En Garde" in x for x in atk_on.critico_fontes)
    assert any("Bravata Imprudente" in x for x in atk_on.critico_fontes)
    assert any("Bravata Imprudente" in x for x in atk_on.cd_fontes)


def test_escaramuca_e_superior_adicionam_dado_real_no_dano():
    f = _ficha(classe="Caçador", nivel=8, forca=2, destreza=3)
    f.inventario.equipamentos.append(Item(nome="Espada curta", quantidade=1, equipado=True))
    f.habilidades.append(_hab_classe("CACADOR_ESCARAMUCA"))
    f.condicoes_ativas.append("escaramuca")
    atualizar_ficha(f)
    atk = next(a for a in f.combate.ataques if a.nome == "Espada curta")
    assert "+1d8" in atk.dano
    assert any("Escaramuça" in x and "+1d8" in x for x in atk.dano_fontes)

    f.habilidades.append(_hab_classe("CACADOR_ESCARAMUCA_SUPERIOR"))
    atualizar_ficha(f)
    atk_sup = next(a for a in f.combate.ataques if a.nome == "Espada curta")
    assert "+1d12" in atk_sup.dano
    assert "+1d8" not in atk_sup.dano


def test_concedidos_passivos_por_arma_armas_ambicao_arsenal_e_linwu():
    # Arcanista (só armas simples) com Armas da Ambição: aplica na Adaga (simples), NÃO aplica na Espada longa (marcial)
    f_arc = _ficha(classe="Arcanista", nivel=3, forca=1)
    f_arc.inventario.equipamentos.extend([
        Item(nome="Adaga", quantidade=1, equipado=True),
        Item(nome="Espada longa", quantidade=1, equipado=True),
    ])
    atualizar_ficha(f_arc)
    atq_adaga_sem = int(next(a for a in f_arc.combate.ataques if a.nome == "Adaga").bonus_ataque)
    atq_esp_sem = int(next(a for a in f_arc.combate.ataques if a.nome == "Espada longa").bonus_ataque)

    f_arc.habilidades.append(_hab_concedido("Armas da Ambição"))
    atualizar_ficha(f_arc)
    adaga = next(a for a in f_arc.combate.ataques if a.nome == "Adaga")
    esp = next(a for a in f_arc.combate.ataques if a.nome == "Espada longa")
    assert int(adaga.bonus_ataque) == atq_adaga_sem + 1
    assert adaga.critico == "18/x2"  # Adaga 19 -> 18/x2
    assert int(esp.bonus_ataque) == atq_esp_sem  # não proficiente: sem bônus
    assert esp.critico == "19"

    # Guerreiro com Arsenal das Profundezas + Tradição de Lin-Wu
    f_g = _ficha(classe="Guerreiro", nivel=5, forca=3)
    f_g.inventario.equipamentos.extend([
        Item(nome="Tridente", quantidade=1, equipado=True),
        Item(nome="Katana", quantidade=1, equipado=True),
        Item(nome="Espada longa", quantidade=1, equipado=True),
    ])
    f_g.habilidades.extend([
        _hab_concedido("Arsenal das Profundezas"),
        _hab_concedido("Tradição de Lin-Wu"),
    ])
    atualizar_ficha(f_g)
    tridente = next(a for a in f_g.combate.ataques if a.nome == "Tridente")
    katana = next(a for a in f_g.combate.ataques if a.nome == "Katana")
    esp_g = next(a for a in f_g.combate.ataques if a.nome == "Espada longa")
    assert tridente.critico == "x3"  # Tridente base x2 -> +1 mult = x3
    assert katana.critico == "18/x2"  # Katana base 19 -> +1 margem = 18/x2 (proficiente em marciais)
    assert esp_g.critico == "19"  # NÃO afetada por Arsenal nem por Lin-Wu!


def test_urro_divino_espada_justiceira_e_percepcao_temporal():
    f = _ficha(classe="Guerreiro", nivel=3, forca=2, constituicao=4, sabedoria=5, destreza=1)
    f.inventario.equipamentos.extend([
        Item(nome="Espada longa", quantidade=1, equipado=True),  # corte
        Item(nome="Maça", quantidade=1, equipado=True),          # impacto
        Item(nome="Arco curto", quantidade=1, equipado=True),    # perfuração, distância
    ])
    f.habilidades.extend([
        _hab_concedido("Urro Divino"),
        _hab_concedido("Espada Justiceira"),
        _hab_concedido("Percepção Temporal"),
    ])
    atualizar_ficha(f)
    def_base = f.status.defesa.total
    ref_base = f.pericias["Reflexos"].total
    esp_off = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    atq_esp_base = int(esp_off.bonus_ataque)

    # Liga Urro Divino (+CON = +4 dano), Espada Justiceira (+1 passo só em corte CaC), Percepção Temporal (+min(nv=3, SAB=5) = +3)
    f.condicoes_ativas.extend([
        id_toggle("Urro Divino", "ativo"),
        id_toggle("Espada Justiceira", "ativo"),
        id_toggle("Percepção Temporal", "ativo"),
    ])
    atualizar_ficha(f)
    assert f.status.defesa.total == def_base + 3
    assert f.pericias["Reflexos"].total == ref_base + 3

    esp_on = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    maca_on = next(a for a in f.combate.ataques if a.nome == "Maça")
    arco_on = next(a for a in f.combate.ataques if a.nome == "Arco curto")

    assert int(esp_on.bonus_ataque) == atq_esp_base + 3
    # Espada longa: 1d8 -> +1 passo (Espada Justiceira) = 1d10; FOR (+2) + Urro Divino (+4) = +6
    assert esp_on.dano == "1d10+6"
    # Maça (impacto): NÃO recebe Espada Justiceira, mas recebe Urro Divino (+4) -> 1d8+6
    assert maca_on.dano == "1d8+6"
    # Arco curto (perfuração, distância): NÃO recebe Espada Justiceira, recebe Urro Divino (+4) -> 1d6+4
    assert arco_on.dano == "1d6+4"


def test_filtros_situacionais_nao_vazam_para_armas_incompativeis():
    f = _ficha(classe="Guerreiro", nivel=5, forca=3, destreza=3)
    f.inventario.equipamentos.extend([
        Item(nome="Montante", quantidade=1, equipado=True),     # 2 mãos, corte, CaC
        Item(nome="Adaga", quantidade=1, equipado=True),        # leve, perfuração, CaC/arremesso
        Item(nome="Arco curto", quantidade=1, equipado=True),   # distância (disparo)
        Item(nome="Azagaia", quantidade=1, equipado=True),      # arremesso
    ])
    f.habilidades.extend([
        _hab_geral("Ataque_Poderoso"),
        _hab_geral("Estilo_Duas_Maos"),
        _hab_geral("Mira_Apurada"),
        _hab_geral("Estilo_Arremesso"),
    ])
    f.condicoes_ativas.extend([
        id_toggle("Ataque Poderoso", "ativo"),
        id_toggle("Estilo de Duas Mãos", "duas_maos"),
        id_toggle("Mira Apurada", "mirar"),
        id_toggle("Estilo de Arremesso", "dano"),
    ])
    atualizar_ficha(f)

    montante = next(a for a in f.combate.ataques if a.nome == "Montante")
    adaga = next(a for a in f.combate.ataques if a.nome == "Adaga")
    arco = next(a for a in f.combate.ataques if a.nome == "Arco curto")
    azagaia = next(a for a in f.combate.ataques if a.nome == "Azagaia")

    # Montante: recebe Ataque Poderoso (+5) + Estilo Duas Mãos (+5) + FOR (+3) = +13; NÃO recebe Mira Apurada nem Estilo Arremesso
    assert montante.dano == "2d6+13"
    assert montante.critico == "19"  # sem +2 margem da Mira Apurada!
    # Adaga (leve CaC + arremesso): recebe Ataque Poderoso (+5), Estilo Arremesso (+2), FOR (+3) = +10; NÃO recebe Estilo de Duas Mãos!
    assert adaga.dano == "1d4+10"
    assert adaga.critico == "19"
    # Arco curto (disparo): recebe Mira Apurada (+2 margem -> 18/x3); NÃO recebe Ataque Poderoso, Estilo Duas Mãos nem Arremesso!
    assert arco.dano == "1d6"
    assert arco.critico == "18/x3"
    # Azagaia (arremesso, sem Arremesso Potente): recebe Estilo Arremesso (+2) + FOR (+3) = +5; NÃO recebe Ataque Poderoso nem Duas Mãos!
    assert azagaia.dano == "1d6+5"


# ─── BLOCO 2: SELETORES AUSENTES E MÚLTIPLOS SLOTS ────────────────────────────


def test_seletores_livro_basico_registrados_e_funcionais():
    cat = montar_catalogo_escolhas()
    poderes_ui = cat["PODERES_COM_ESCOLHA"]
    for esperado in (
        "Foco em Magia",
        "Foco em Perícia",
        "Treinamento em Perícia",
        "Amigo Especial",
        "Conhecimento Enciclopédico",
        "Centelha Mágica",
        "Explorador",
        "Inimigo de (Criatura)",
        "Aspecto da Primavera",
    ):
        assert esperado in PODERES_COM_ESCOLHA
        assert esperado in poderes_ui

    # ARMAS_ESCOLHA inclui Ataque Desarmado e armas naturais
    valores_armas = {x["valor"] for x in cat["ARMAS_ESCOLHA"]}
    for arma_esp in ("Ataque Desarmado", "Mordida", "Chifres", "Garras", "Patas Insetoides"):
        assert arma_esp in valores_armas


def test_centelha_magica_conhecimento_enciclopedico_amigo_especial_e_treinamento():
    f = _ficha(classe="Guerreiro", nivel=5, inteligencia=2, carisma=2)
    f.cabecalho.origem = "Amigo dos Animais"
    f.escolhas_origem = ["Amigo Especial"]
    f.habilidades.extend([
        _hab_concedido("Centelha Mágica", {"magia_1": "Curar Ferimentos"}),
        _hab_concedido("Conhecimento Enciclopédico", {"pericia_1": "Conhecimento", "pericia_2": "Misticismo"}),
        _hab_geral("Treinamento_Pericia", {"pericia_escolha": "Diplomacia"}),
        Habilidade(
            nome="Amigo Especial", tipo="Origem", fonte="Origem: Amigo dos Animais",
            efeitos={"bonus_pericia": {"Adestramento": 5}},
            escolhas_aplicadas={"pericia_amigo_especial": "Percepção"},
        ),
    ])
    atualizar_ficha(f)

    # Centelha Mágica injeta Curar Ferimentos no Grimório
    magia_cm = next((m for m in f.combate.magias if m.nome == "Curar Ferimentos"), None)
    assert magia_cm is not None
    assert magia_cm.fonte_origem == "Poder: Centelha Mágica"

    # Trocar a escolha de Centelha Mágica substitui a magia anterior
    cm_hab = next(h for h in f.habilidades if h.nome == "Centelha Mágica")
    cm_hab.escolhas_aplicadas = {"magia_1": "Armadura Arcana"}
    atualizar_ficha(f)
    nomes_mag = {m.nome for m in f.combate.magias}
    assert "Armadura Arcana" in nomes_mag
    assert "Curar Ferimentos" not in nomes_mag

    # Conhecimento Enciclopédico + Treinamento em Perícia treinam as perícias
    assert f.pericias["Conhecimento"].treino > 0
    assert f.pericias["Misticismo"].treino > 0
    assert f.pericias["Diplomacia"].treino > 0

    # Amigo Especial soma +2 em Percepção
    assert any("Amigo Especial" in s and "+2" in s for s in f.pericias["Percepção"].fontes_bonus)


def test_poderes_repetiveis_foco_em_arma_e_foco_em_magia_independentes():
    f = _ficha(classe="Arcanista", nivel=6, inteligencia=4, forca=2)
    f.classes.append(ClasseInfo(nome="Druida", nivel=2))
    f.inventario.equipamentos.extend([
        Item(nome="Adaga", quantidade=1, equipado=True),
        Item(nome="Bordão", quantidade=1, equipado=True),
    ])
    f.combate.magias.extend([
        Magia(nome="Bola de Fogo", circulo=2, custo_pm=3, escola="Evocação"),
        Magia(nome="Seta Infalível de Talude", circulo=1, custo_pm=1, escola="Evocação"),
    ])
    f.habilidades.extend([
        _hab_geral("Foco_Arma", {"arma": "Adaga"}),
        _hab_geral("Foco_Arma", {"arma": "Bordão"}),
        _hab_geral("Foco_Magia", {"magia": "Bola de Fogo"}),
        _hab_geral("Foco_Magia", {"magia": "Bola de Fogo"}),  # cumulativo (-2 PM)
        _hab_classe("DRUIDA_ASPECTO_PRIMAVERA", {"magia_1": "Bola de Fogo"}),
    ])
    atualizar_ficha(f)
    assert f.combate.bonus_ataque_arma.get("adaga") == 2
    assert f.combate.bonus_ataque_arma.get("bordão") == 2

    # 2x Foco em Magia (-2) + Aspecto da Primavera (-1) na Bola de Fogo (base 3 -> mín 1)
    custo = calcular_custo_magia(f, f.combate.magias[0])
    assert custo.total == 1
    assert sum(1 for src in custo.fontes if "Foco em Magia" in src.fonte) == 2
    assert any("Aspecto da Primavera" in src.fonte for src in custo.fontes)


# ─── BLOCO 3: ATAQUE DESARMADO E ARMAS NATURAIS DE PODERES ────────────────────


def test_ataque_desarmado_sob_demanda_briga_trincado_corpo_aberrante_e_foco():
    # Sem poderes desarmados: não gera Ataque Desarmado
    f_sem = _ficha(classe="Guerreiro", nivel=5)
    atualizar_ficha(f_sem)
    assert not any(a.nome == "Ataque Desarmado" for a in f_sem.combate.ataques)

    # Lutador nv.5 / Guerreiro nv.12 (Briga 1d8) + Trincado (+CON=3) + Corpo Aberrante (+1 passo -> 1d10) + Foco/Especialização/Mestre (Ataque Desarmado)
    f_lut = _ficha(classe="Lutador", nivel=5, forca=4, constituicao=3)
    f_lut.classes.append(ClasseInfo(nome="Guerreiro", nivel=12))
    f_lut.habilidades.extend([
        _hab_classe("LUTADOR_TRINCADO"),
        _hab_tormenta("Corpo_Aberrante"),
        _hab_geral("Foco_Arma", {"arma": "Ataque Desarmado"}),
        _hab_classe("GUERREIRO_ESPECIALIZACAO_ARMA", {"arma": "Ataque Desarmado"}),
        _hab_classe("GUERREIRO_MESTRE_ARMA", {"arma": "Ataque Desarmado"}),
    ])
    atualizar_ficha(f_lut)
    des = next(a for a in f_lut.combate.ataques if a.nome == "Ataque Desarmado")
    luta_tot = f_lut.pericias["Luta"].total
    assert int(des.bonus_ataque) == luta_tot + 2  # Foco em Arma
    # Briga nv.5 (1d8) -> Corpo Aberrante (+1 -> 1d10) -> Mestre em Arma (+1 -> 1d12); FOR(4) + CON(3) + Especialização(2) = +9
    assert des.dano == "1d12+9"
    assert "Letal ou não letal" in des.especial
    assert f_lut.combate.briga_calc["dado"] == "1d10"


def test_armas_naturais_poderes_dentes_membros_presas_primordiais_e_presas_afiadas():
    f = _ficha(classe="Druida", nivel=5, forca=3)
    f.habilidades.extend([
        _hab_tormenta("Dentes_Afiados"),
        _hab_tormenta("Membros_Extras"),
        _hab_classe("DRUIDA_PRESAS_AFIADAS"),
        _hab_concedido("Presas Primordiais"),
        _hab_geral("Foco_Arma", {"arma": "Mordida"}),
    ])
    atualizar_ficha(f)
    mordida = next(a for a in f.combate.ataques if a.nome == "Mordida (Dentes Afiados)")
    patas = next(a for a in f.combate.ataques if a.nome == "Patas Insetoides (Membros Extras)")
    luta_tot = f.pericias["Luta"].total

    assert mordida.dano == "1d4+3"
    assert int(mordida.bonus_ataque) == luta_tot + 2  # Foco em Arma ("Mordida") casou!
    assert mordida.critico == "18/x2"  # Presas Afiadas (+2 margem)
    assert patas.dano == "1d4+3"
    assert patas.critico == "18/x2"

    # Liga Presas Primordiais: como já tem mordida (1d4), sobe +2 passos (1d4 -> 1d6 -> 1d8)
    f.condicoes_ativas.append(id_toggle("Presas Primordiais", "mordida"))
    atualizar_ficha(f)
    mordida_pp = next(a for a in f.combate.ataques if a.nome == "Mordida (Dentes Afiados)")
    assert mordida_pp.dano == "1d8+3"

    # Sem Dentes Afiados, Presas Primordiais ativo gera Mordida (Presas Primordiais) 1d6+FOR
    f2 = _ficha(classe="Guerreiro", nivel=3, forca=2)
    f2.habilidades.append(_hab_concedido("Presas Primordiais"))
    f2.condicoes_ativas.append(id_toggle("Presas Primordiais", "mordida"))
    atualizar_ficha(f2)
    m2 = next(a for a in f2.combate.ataques if a.nome == "Mordida (Presas Primordiais)")
    assert m2.dano == "1d6+2"
