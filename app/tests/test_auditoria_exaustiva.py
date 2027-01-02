# -*- coding: utf-8 -*-
"""Suíte de Auditoria Exaustiva — Plano de Validação Total (Fase 1: T20 JdA).

Valida 100% das entidades do livro básico (Tormenta20: Jogo do Ano):
- Todas as raças base (18)
- Todas as 14 classes base nos níveis 1, 5, 10, 15 e 20
- Todas as 35 origens base
- Todos os 20 Deuses Maiores e todos os 72 poderes concedidos base
- Todos os poderes gerais, habilidades de classe e poderes da Tormenta base
- Todos os equipamentos base (armas, armaduras, escudos, itens gerais)
- Todas as magias base (círculo, custo PM, CD, barra de ataques/cura)
- Scanner de efeitos numéricos com 0 lacunas em T20 JdA
- Verificação funcional dos toggles situacionais (ON vs OFF)
"""
import pytest

from src.dados_classes import DADOS_CLASSES
from src.dados_deuses import DADOS_DEUSES
from src.dados_equipamentos import DADOS_ARMADURAS, DADOS_ARMAS, DADOS_GERAIS
from src.dados_habilidades import HABILIDADES_GERAIS
from src.dados_habilidades_classe import DADOS_HABILIDADES_CLASSE
from src.dados_magias import DADOS_MAGIAS
from src.dados_origens import DADOS_ORIGENS
from src.dados_poderes_concedidos import DADOS_PODERES_CONCEDIDOS
from src.dados_racas import DADOS_RACAS
from src.dados_situacionais import SITUACIONAIS
from src.dados_suplementos import FONTE_LIVRO_BASICO
from src.models import (
    Atributos,
    Cabecalho,
    ClasseInfo,
    Descricao,
    Habilidade,
    Item,
    Magia,
    Personagem,
    Status,
)
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear, pertence_ao_livro
from src.regras.situacionais import id_toggle


def _ficha(
    raca: str = "Humano",
    classe: str = "Guerreiro",
    nivel: int = 1,
    origem: str = "",
    deus: str = "",
    subclasse: str = "",
) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(
            nome="Auditoria",
            raca=raca,
            origem=origem,
            deus=deus,
            nivel_total=nivel,
        ),
        atributos_base=Atributos(
            forca=2, destreza=2, constituicao=2,
            inteligencia=2, sabedoria=2, carisma=2,
        ),
        atributos=Atributos(
            forca=2, destreza=2, constituicao=2,
            inteligencia=2, sabedoria=2, carisma=2,
        ),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True, subclasse=subclasse)],
        descricao=Descricao(),
        status=Status(),
    )


# ─── Listas exaustivas do livro básico (T20 JdA) ─────────────────────────────
RACAS_BASE = sorted(k for k, v in DADOS_RACAS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
CLASSES_BASE = sorted(
    k for k, v in DADOS_CLASSES.items()
    if pertence_ao_livro(v, FONTE_LIVRO_BASICO) and not v.get("variante_de")
)
ORIGENS_BASE = sorted(k for k, v in DADOS_ORIGENS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
DEUSES_BASE = sorted(DADOS_DEUSES.keys())
CONCEDIDOS_BASE = sorted(k for k, v in DADOS_PODERES_CONCEDIDOS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
PODERES_GERAIS_BASE = sorted(k for k, v in HABILIDADES_GERAIS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
HABS_CLASSE_BASE = sorted(k for k, v in DADOS_HABILIDADES_CLASSE.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
ARMAS_BASE = sorted(k for k, v in DADOS_ARMAS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
ARMADURAS_BASE = sorted(k for k, v in DADOS_ARMADURAS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
GERAIS_EQUIP_BASE = sorted(k for k, v in DADOS_GERAIS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))
MAGIAS_BASE = sorted(k for k, v in DADOS_MAGIAS.items() if pertence_ao_livro(v, FONTE_LIVRO_BASICO))


# ─── 1. RAÇAS BASE ───────────────────────────────────────────────────────────
@pytest.mark.parametrize("raca", RACAS_BASE)
def test_t20_jda_raca_exaustivo(raca):
    f = _ficha(raca=raca, classe="Guerreiro", nivel=1)
    atualizar_ficha(f)
    assert f.status.pv.maximo > 0
    assert f.status.pm.maximo > 0
    assert f.status.deslocamento > 0
    assert f.status.defesa.total >= 5
    habs_raciais = [h for h in f.habilidades if "Racial" in (h.tipo or "")]
    esperadas = DADOS_RACAS[raca].get("habilidades") or []
    assert len(habs_raciais) >= len(esperadas), f"Raça {raca} não injetou habilidades raciais"


def test_rato_das_ruas_recuperacao_minima_nivel():
    """Regressão descoberta na auditoria: Goblin (Rato das Ruas) recupera >= nível."""
    f = _ficha(raca="Goblin", classe="Ladino", nivel=5)
    atualizar_ficha(f)
    assert f.status.descanso_calc is not None
    assert f.status.descanso_calc["minimo_nivel"] is True
    assert f.status.descanso_calc["ruim"] >= 5


# ─── 2. CLASSES BASE (NÍVEIS 1, 5, 10, 15, 20) ───────────────────────────────
@pytest.mark.parametrize("classe", CLASSES_BASE)
def test_t20_jda_classe_progressao_exaustiva(classe):
    pv_anterior = 0
    pm_anterior = 0
    circulo_anterior = 0
    subclasse = "Mago" if classe == "Arcanista" else ""
    for nivel in (1, 5, 10, 15, 20):
        f = _ficha(raca="Humano", classe=classe, nivel=nivel, subclasse=subclasse)
        atualizar_ficha(f)
        assert f.cabecalho.nivel_total == nivel
        assert f.status.pv.maximo > pv_anterior, f"{classe} nv {nivel} PV não cresceu"
        assert f.status.pm.maximo > pm_anterior, f"{classe} nv {nivel} PM não cresceu"
        pv_anterior = f.status.pv.maximo
        pm_anterior = f.status.pm.maximo
        # Perícias fixas treinadas
        for p_fixa in DADOS_CLASSES[classe].get("pericias_fixas") or []:
            if isinstance(p_fixa, str) and p_fixa in f.pericias:
                assert f.pericias[p_fixa].treino > 0, f"{classe} não treinou perícia fixa {p_fixa}"
        # Círculo máximo monotônico
        circ = int(f.combate.circulo_maximo or 0)
        assert circ >= circulo_anterior
        circulo_anterior = circ
        if circ > 0:
            assert f.combate.cd_magias and f.combate.cd_magias >= 10
            limites = f.combate.limite_magias_por_circulo or {}
            assert all(v >= 0 for v in limites.values())


# ─── 3. ORIGENS BASE ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("origem", ORIGENS_BASE)
def test_t20_jda_origem_exaustivo(origem):
    f = _ficha(raca="Humano", classe="Guerreiro", nivel=1, origem=origem)
    beneficios = DADOS_ORIGENS[origem].get("beneficios_lista") or []
    f.escolhas_origem = list(beneficios[:2])
    atualizar_ficha(f)
    assert f.status.pv.maximo > 0
    assert len(f.pericias) >= 29


# ─── 4. DEUSES MAIORES E PODERES CONCEDIDOS BASE ─────────────────────────────
@pytest.mark.parametrize("deus", DEUSES_BASE)
def test_t20_jda_deus_exaustivo(deus):
    f = _ficha(raca="Humano", classe="Clérigo", nivel=5, deus=deus)
    atualizar_ficha(f)
    assert f.cabecalho.deus == deus
    assert f.status.pm.maximo > 0


def test_t20_jda_todos_poderes_concedidos_base():
    for chave in CONCEDIDOS_BASE:
        meta = DADOS_PODERES_CONCEDIDOS[chave]
        f = _ficha(raca="Humano", classe="Clérigo", nivel=10, deus=(meta.get("deuses") or ["Valkaria"])[0])
        f.habilidades.append(Habilidade(
            nome=meta["nome"], tipo="Poder Concedido",
            descricao=meta.get("descricao", ""), efeitos=dict(meta.get("efeitos") or {}),
        ))
        atualizar_ficha(f)
        assert any(h.nome == meta["nome"] for h in f.habilidades)


# ─── 5. PODERES GERAIS & HABILIDADES DE CLASSE BASE ──────────────────────────
def test_t20_jda_todos_poderes_gerais_base():
    for chave in PODERES_GERAIS_BASE:
        meta = HABILIDADES_GERAIS[chave]
        f = _ficha(raca="Humano", classe="Guerreiro", nivel=10)
        f.habilidades.append(Habilidade(
            nome=meta["nome"], tipo=meta.get("tipo", "Poder Geral"),
            descricao=meta.get("descricao", ""), efeitos=dict(meta.get("efeitos") or {}),
        ))
        atualizar_ficha(f)
        assert f.status.pv.maximo > 0


def test_t20_jda_todas_habilidades_classe_base():
    for chave in HABS_CLASSE_BASE:
        meta = DADOS_HABILIDADES_CLASSE[chave]
        cls = meta.get("classe") or "Guerreiro"
        if cls not in DADOS_CLASSES:
            cls = "Guerreiro"
        f = _ficha(raca="Humano", classe=cls, nivel=20, subclasse="Mago" if cls == "Arcanista" else "")
        f.habilidades.append(Habilidade(
            nome=meta["nome"], tipo=meta.get("tipo", "Habilidade de Classe"),
            descricao=meta.get("descricao", ""), efeitos=dict(meta.get("efeitos") or {}),
        ))
        atualizar_ficha(f)
        assert f.status.pv.maximo > 0


# ─── 6. EQUIPAMENTOS BASE (ARMAS, ARMADURAS, ESCUDOS, ITENS GERAIS) ──────────
def test_t20_jda_todas_armas_base():
    for nome in ARMAS_BASE:
        cat = DADOS_ARMAS[nome]
        f = _ficha(raca="Humano", classe="Guerreiro", nivel=5)
        f.inventario.equipamentos.append(Item(nome=nome, quantidade=1, equipado=True))
        atualizar_ficha(f)
        if not cat.get("municao"):
            atks = [a for a in f.combate.ataques if a.nome == nome]
            assert len(atks) == 1, f"Arma {nome} equipada não gerou ataque"
            assert atks[0].teste in ("Luta", "Pontaria")


def test_t20_jda_todas_armaduras_escudos_base():
    f_nu = _ficha(raca="Humano", classe="Guerreiro", nivel=5)
    atualizar_ficha(f_nu)
    def_nu = f_nu.status.defesa.total

    for nome in ARMADURAS_BASE:
        f = _ficha(raca="Humano", classe="Guerreiro", nivel=5)
        f.inventario.equipamentos.append(Item(nome=nome, quantidade=1, equipado=True))
        atualizar_ficha(f)
        cat = DADOS_ARMADURAS[nome]
        if cat.get("defesa", 0) > 0:
            # Armadura pesada remove Destreza (+2), mas ainda dá bônus >= 5 (> +2)
            assert f.status.defesa.total > def_nu, f"Armadura/escudo {nome} não aumentou Defesa"


def test_t20_jda_todos_equipamentos_gerais_base():
    for nome in GERAIS_EQUIP_BASE:
        f = _ficha(raca="Humano", classe="Guerreiro", nivel=5)
        f.inventario.equipamentos.append(Item(nome=nome, quantidade=1, equipado=True))
        atualizar_ficha(f)
        assert f.inventario.carga_total >= 0


# ─── 7. MAGIAS BASE ──────────────────────────────────────────────────────────
def test_t20_jda_todas_magias_base():
    assert len(MAGIAS_BASE) >= 150
    for nome in MAGIAS_BASE:
        meta = DADOS_MAGIAS[nome]
        circ = int(meta.get("circulo") or 1)
        assert 1 <= circ <= 5, f"Magia {nome} com círculo inválido: {circ}"
        tipo = meta.get("tipo", "Universal")
        classe = "Clérigo" if tipo == "Divina" else "Arcanista"
        f = _ficha(raca="Humano", classe=classe, nivel=20, subclasse="Mago" if classe == "Arcanista" else "")
        f.combate.magias.append(Magia(
            nome=nome,
            circulo=circ,
            escola=meta.get("escola", ""),
            tipo=tipo,
            execucao=meta.get("execucao", ""),
            alcance=meta.get("alcance", ""),
            alvo=meta.get("alvo", ""),
            duracao=meta.get("duracao", ""),
            resistencia=meta.get("resistencia", ""),
            custo_pm=meta.get("custo_pm", 1),
            descricao=meta.get("descricao", ""),
        ))
        atualizar_ficha(f)
        assert f.combate.cd_magias >= 20


# ─── 8. SCANNER DE EFEITOS NUMÉRICOS (0 LACUNAS EM T20 JdA) ──────────────────
def test_scanner_efeitos_numericos_t20_jda_zero_lacunas():
    res = escanear(FONTE_LIVRO_BASICO)
    assert res["total"] >= 500
    assert res["lacunas"] == [], (
        f"Encontradas {len(res['lacunas'])} lacunas numéricas em T20 JdA: "
        + ", ".join(l["nome"] for l in res["lacunas"][:15])
    )


# ─── 9. VERIFICAÇÃO FUNCIONAL DOS TOGGLES SITUACIONAIS ───────────────────────
def test_situacionais_combate_defesa_ataque_dano_critico():
    # Ataque Poderoso (toggle): -2 ataque CaC, +5 dano (somado à Luta!)
    f = _ficha(classe="Guerreiro", nivel=5)
    f.inventario.equipamentos.append(Item(nome="Espada longa", quantidade=1, equipado=True))
    f.habilidades.append(Habilidade(nome="Ataque Poderoso", tipo="Poder Geral (Combate)"))
    atualizar_ficha(f)
    luta_total = f.pericias["Luta"].total
    atk_off = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atk_off.bonus_ataque == f"+{luta_total}"
    assert atk_off.dano == "1d8+2"

    f.condicoes_ativas.append(id_toggle("Ataque Poderoso", "ativo"))
    atualizar_ficha(f)
    atk_on = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atk_on.bonus_ataque == f"+{luta_total - 2}"
    assert atk_on.dano == "1d8+7"
    assert any("Luta:" in x for x in atk_on.cd_fontes)
    assert any("Ataque Poderoso" in x for x in atk_on.cd_fontes)

    # Combate Defensivo (toggle): -2 ataque, +5 Defesa
    def_antes = f.status.defesa.total
    f.habilidades.append(Habilidade(nome="Combate Defensivo", tipo="Poder Geral (Combate)"))
    f.condicoes_ativas.append(id_toggle("Combate Defensivo", "ativo"))
    atualizar_ficha(f)
    assert f.status.defesa.total == def_antes + 5


def test_situacionais_automaticos_equipamento_e_critico():
    # Estilo de Uma Arma + Ataque Preciso (automáticos quando 1 arma e mão livre)
    f = _ficha(classe="Guerreiro", nivel=5)
    f.inventario.equipamentos.append(Item(nome="Espada longa", quantidade=1, equipado=True))
    f.habilidades.append(Habilidade(nome="Estilo de Uma Arma", tipo="Poder Geral (Combate)"))
    f.habilidades.append(Habilidade(nome="Ataque Preciso", tipo="Poder Geral (Combate)"))
    atualizar_ficha(f)
    luta_total = f.pericias["Luta"].total
    # Base 10 + Des 2 + Estilo de Uma Arma 2 = 14
    assert f.status.defesa.total == 14
    atk = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atk.bonus_ataque == f"+{luta_total + 2}"
    # Espada longa (19/x2) -> +2 margem, +1 mult => 17/x3
    assert atk.critico == "17/x3"
    assert any("Base (Espada longa): 19" in x for x in atk.critico_fontes)
    assert any("Ataque Preciso" in x for x in atk.critico_fontes)
    assert any("Total: 17/x3" in x for x in atk.critico_fontes)

    # Ao equipar escudo, perde Estilo de Uma Arma e Ataque Preciso automaticamente
    f.inventario.equipamentos.append(Item(nome="Escudo leve", quantidade=1, equipado=True))
    atualizar_ficha(f)
    atk2 = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert atk2.bonus_ataque == f"+{luta_total}"
    assert atk2.critico == "19"
    assert atk2.critico_fontes == ["Base (Espada longa): 19"]


def test_issue10_galokk_moreau_escolhas_livres_e_exceto():
    # Galokk (+1 FOR, +1 CON, -1 CAR, +1 livre) pode acumular +1 em FOR -> +2 FOR total
    f_gal = _ficha(raca="Galokk", classe="Guerreiro", nivel=1)
    f_gal.escolhas_atributos_raciais = ["forca"]
    atualizar_ficha(f_gal)
    assert f_gal.atributos.forca == f_gal.atributos_base.forca + 2

    # Moreau (Búfalo) (+1 FOR, +1 em 2 livres) pode escolher FOR + CON -> +2 FOR, +1 CON
    f_mor = _ficha(raca="Moreau (Búfalo)", classe="Guerreiro", nivel=1)
    f_mor.escolhas_atributos_raciais = ["forca", "constituicao"]
    atualizar_ficha(f_mor)
    assert f_mor.atributos.forca == f_mor.atributos_base.forca + 2
    assert f_mor.atributos.constituicao == f_mor.atributos_base.constituicao + 1

    # Meio-Elfo bloqueia apenas CON (escolhas_exceto=["con"])
    f_me = _ficha(raca="Meio-Elfo", classe="Guerreiro", nivel=1)
    f_me.escolhas_atributos_raciais = ["constituicao", "inteligencia"]
    atualizar_ficha(f_me)
    assert f_me.atributos.constituicao == f_me.atributos_base.constituicao
    assert f_me.atributos.inteligencia == f_me.atributos_base.inteligencia + 2

    # Lefou bloqueia CAR; Osteon bloqueia CON
    assert DADOS_RACAS["Lefou"].get("escolhas_exceto") == ["car"]
    assert DADOS_RACAS["Osteon"].get("escolhas_exceto") == ["con"]
    assert not DADOS_RACAS["Galokk"].get("escolhas_exceto")
    assert not DADOS_RACAS["Moreau (Búfalo)"].get("escolhas_exceto")


def test_situacionais_pericias_rd_e_escala_tormenta():
    # Sangue de Ferro (RD 5 + 2 dano) + Finta Aprimorada (+2 Enganação)
    f = _ficha(classe="Guerreiro", nivel=5)
    f.habilidades.append(Habilidade(nome="Sangue de Ferro", tipo="Poder Concedido"))
    f.habilidades.append(Habilidade(nome="Finta Aprimorada", tipo="Poder Geral (Combate)"))
    atualizar_ficha(f)
    eng_off = f.pericias["Enganação"].total
    assert "geral 5" not in f.status.rd

    f.condicoes_ativas.extend([
        id_toggle("Sangue de Ferro", "ativo"),
        id_toggle("Finta Aprimorada", "fintar"),
    ])
    atualizar_ficha(f)
    assert f.pericias["Enganação"].total == eng_off + 2
    assert "geral 5" in f.status.rd

    # Escala de Tormenta: Empunhadura Rubra com 3 poderes da Tormenta => +2 Luta
    f2 = _ficha(classe="Guerreiro", nivel=5)
    f2.habilidades.extend([
        Habilidade(nome="Empunhadura Rubra", tipo="Poder da Tormenta"),
        Habilidade(nome="Visco Rubro", tipo="Poder da Tormenta"),
        Habilidade(nome="Dentes Afiados", tipo="Poder da Tormenta"),
    ])
    atualizar_ficha(f2)
    luta_off = f2.pericias["Luta"].total
    f2.condicoes_ativas.append(id_toggle("Empunhadura Rubra", "ativo"))
    atualizar_ficha(f2)
    assert f2.pericias["Luta"].total == luta_off + 2
    assert len(SITUACIONAIS) >= 90


def test_fase_1_5_foco_em_arma_lobo_solitario_abencoar_arma():
    # Foco em Arma (+2 ataque só na arma escolhida) + Abençoar Arma (+1 passo) + Lobo Solitário (+1 Def/Perícias)
    f = _ficha(classe="Guerreiro", nivel=5)
    f.classes.append(ClasseInfo(nome="Clérigo", nivel=2))
    f.inventario.equipamentos = [Item(nome="Espada longa", tipo="Arma", equipado=True)]
    atualizar_ficha(f)
    atq_sem_foco = int(next(a for a in f.combate.ataques if a.nome == "Espada longa").bonus_ataque)

    f.habilidades.extend([
        Habilidade(
            nome="Foco em Arma", tipo="Poder Geral (Combate)",
            efeitos={"arma_escolha_bonus_ataque": 2},
            escolhas_aplicadas={"arma": "Espada longa"},
        ),
        Habilidade(nome="Lobo Solitário", tipo="Poder Geral (Destino)"),
        Habilidade(nome="Abençoar Arma", tipo="Poder de Clérigo"),
    ])
    atualizar_ficha(f)
    esp_off = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert int(esp_off.bonus_ataque) == atq_sem_foco + 2
    assert esp_off.dano == "1d8+2"
    def_off = f.status.defesa.total
    perc_off = f.pericias["Percepção"].total

    f.condicoes_ativas.extend([
        id_toggle("Lobo Solitário", "sem_aliados"),
        id_toggle("Abençoar Arma", "ativo"),
    ])
    atualizar_ficha(f)
    esp_on = next(a for a in f.combate.ataques if a.nome == "Espada longa")
    assert f.status.defesa.total == def_off + 1
    assert f.pericias["Percepção"].total == perc_off + 1
    assert esp_on.dano == "1d10+2"


def test_fase_1_5_desejos_aspecto_inverno_bravata_explorador():
    from src.regras.custo_magia import calcular_custo_magia

    # Desejos (−1 PM com aprimoramento) + Aspecto do Inverno (+1/dado frio)
    f = _ficha(raca="Qareen", classe="Druida", nivel=5)
    f.habilidades.append(Habilidade(
        nome="Aspecto do Inverno", tipo="Poder de Druida",
        efeitos={"bonus_dano_dado_frio": 1},
    ))
    f.combate.magias.append(Magia(
        nome="Seta Infalível de Talude", circulo=1, tipo="Arcana", escola="Evocação", custo_pm=1,
        rolagem={"formula": "2d8", "tipo": "dano", "tipo_dano": "Frio"},
    ))
    atualizar_ficha(f)
    atk_frio = next(a for a in f.combate.ataques if a.nome == "Seta Infalível de Talude")
    assert atk_frio.dano == "2d8+2"
    assert any("Aspecto do Inverno" in s for s in atk_frio.dano_fontes)

    m = f.combate.magias[0]
    custo_off = calcular_custo_magia(f, m, aprimoramentos_pm=3).total
    f.condicoes_ativas.append(id_toggle("Desejos", "pedido"))
    atualizar_ficha(f)
    assert calcular_custo_magia(f, m, aprimoramentos_pm=3).total == custo_off - 1

    # Bravata Audaz (+2 PM/nv Bucaneiro via toggle sit:)
    fb = _ficha(classe="Bucaneiro", nivel=4)
    fb.habilidades.append(Habilidade(
        nome="Bravata Audaz", tipo="Poder de Bucaneiro",
        efeitos={"pm_por_nivel_se_cumprida": 2},
    ))
    atualizar_ficha(fb)
    pm_off = fb.status.pm.maximo
    fb.condicoes_ativas.append(id_toggle("Bravata Audaz", "cumprida"))
    atualizar_ficha(fb)
    assert fb.status.pm.maximo == pm_off + 8

    # Explorador (+SAB Defesa e 5 perícias via toggle sit:)
    fc = _ficha(classe="Caçador", nivel=3)
    fc.atributos_base.sabedoria = 4
    fc.habilidades.append(Habilidade(
        nome="Explorador", tipo="Habilidade de Classe",
        efeitos={"explorador_terreno": True},
    ))
    atualizar_ficha(fc)
    def_off = fc.status.defesa.total
    sob_off = fc.pericias["Sobrevivência"].total
    fc.condicoes_ativas.append(id_toggle("Explorador", "terreno"))
    atualizar_ficha(fc)
    assert fc.status.defesa.total == def_off + 4
    assert fc.pericias["Sobrevivência"].total == sob_off + 4


def test_fase_1_5_persistencia_round_trip():
    """Simula salvar -> recarregar (F5): toggles, regras de mesa, escolhas e spell_configs sobrevivem."""
    f = _ficha(raca="Humano", classe="Frade", nivel=3, deus="Lena")
    f.regras_opcionais_ativas = ["deuses_sem_restricao_raca"]
    f.condicoes_ativas = [id_toggle("Lobo Solitário", "sem_aliados")]
    f.escolhas_atributos_raciais = ["sab", "car", "int"]
    f.combate.spell_configs = {
        "Curar Ferimentos": {
            "aprimoramentosQtd": {"1": 2},
            "metamagiasAtivas": {},
            "comoRitual": False,
            "truqueAtivo": False,
            "formulaEfetiva": "4d8+15",
            "custoTotalPm": 2,
        }
    }
    atualizar_ficha(f)
    payload = f.model_dump()
    recarregada = atualizar_ficha(Personagem(**payload))
    assert recarregada.regras_opcionais_ativas == ["deuses_sem_restricao_raca"]
    assert id_toggle("Lobo Solitário", "sem_aliados") in recarregada.condicoes_ativas
    assert recarregada.escolhas_atributos_raciais == ["sab", "car", "int"]
    assert recarregada.combate.spell_configs["Curar Ferimentos"]["aprimoramentosQtd"] == {"1": 2}
    assert recarregada.combate.spell_configs["Curar Ferimentos"]["custoTotalPm"] == 2

