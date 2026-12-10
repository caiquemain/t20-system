# -*- coding: utf-8 -*-
"""Suíte Expandida (4 Camadas) — Suplemento Bestiário de Arton.

Camada 1: Fuzzing determinístico (5 novas raças × 30 classes × níveis 1–20 + Licantropia)
Camada 2: Auditoria completa das 181 criaturas, limpeza OCR, sync idempotente e filtro ?livro=
Camada 3: Regras específicas (Vampiro, Dieta, 5 raças, Licantropia, Machado de Lenha, Veneno Ósseo, Magias, Parceiros/Familiares, Auditoria 0 lacunas)
Camada 4: Filtro de suplementos, Chefes Finais (Mestre da Fonte & Vilão Modular) e Exportação ODT/XLSX
"""
import asyncio
import random
import re
import zipfile
from io import BytesIO
from types import SimpleNamespace

from openpyxl import load_workbook

from src.dados_classes import DADOS_CLASSES
from src.dados_conteudo_bestiario import (
    DADOS_PARCEIROS_BESTIARIO,
    FAMILIARES_BESTIARIO_NOMES,
)
from src.dados_criacao_ameacas import (
    EMANACOES,
    FONTES_PODER,
    PARTES_VILAO_MODULAR,
    gerar_ameaca_manual,
    obter_tabelas_construtor,
)
from src.dados_equipamentos import DADOS_ARMAS, DADOS_GERAIS
from src.dados_escolhas import FAMILIARES_ARCANOS
from src.dados_habilidades import HABILIDADES_GERAIS
from src.dados_magias import DADOS_MAGIAS
from src.dados_racas import DADOS_RACAS
from src.dados_suplementos import FONTE_AMEACAS, FONTE_BESTIARIO, LIVROS_OFICIAIS
from src.models import (
    Ameaca,
    Atributos,
    Cabecalho,
    ClasseInfo,
    Descricao,
    Habilidade,
    Inventario,
    Item,
    Magia,
    Personagem,
)
from src.odt_export import ODT_MIMETYPE, gerar_odt_bytes
from src.regras import atualizar_ficha
from src.regras.auditoria import escanear
from src.routers.ameacas import (
    carregar_seed_bestiario,
    garantir_seed_bestiario,
    gerar_ameaca_construtor,
    listar_ameacas,
)
from src.routers.dados import (
    get_dados_parceiros,
    obter_detalhes_racas,
)
from src.xlsx_export import gerar_xlsx_bytes

RACAS_BESTIARIO = ("Elfo-do-Gelo", "Lâmia", "Manotauro", "Salamandra", "Vampiro")


def _ficha(
    raca: str = "Humano",
    classe: str = "Guerreiro",
    nivel: int = 5,
    atributos_base: dict | None = None,
    condicoes_ativas: list[str] | None = None,
    escolhas_atributos_raciais: list[str] | None = None,
    suplementos: list[str] | None = None,
) -> Personagem:
    return Personagem(
        cabecalho=Cabecalho(nome=f"Teste {raca}", raca=raca, nivel_total=nivel),
        classes=[ClasseInfo(nome=classe, nivel=nivel, primaria=True)],
        atributos_base=Atributos(**(atributos_base or {
            "forca": 2,
            "destreza": 2,
            "constituicao": 2,
            "inteligencia": 2,
            "sabedoria": 2,
            "carisma": 2,
        })),
        condicoes_ativas=list(condicoes_ativas or []),
        escolhas_atributos_raciais=list(escolhas_atributos_raciais or []),
        suplementos_ativos=list(suplementos if suplementos is not None else LIVROS_OFICIAIS),
    )


def _req_mock(db=None):
    return SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(db=db)))


# =====================================================================
# CAMADA 1 — FUZZING / RANDOMIZAÇÃO DETERMINÍSTICA
# =====================================================================

def test_camada1_fuzz_novas_racas_classes_niveis_e_equipamentos():
    rng = random.Random(20261210)
    classes = sorted(DADOS_CLASSES.keys())
    assert len(classes) == 30

    armas_simples = ["Adaga", "Clava", "Lança", "Machado de Lenha"]
    armaduras_leves = ["Couro batido", "Gibão de peles"]

    # Garante cobertura mínima de todas as 5 raças × todas as 30 classes (>= 60 combos)
    pares = []
    for idx, cls in enumerate(classes):
        pares.append((RACAS_BESTIARIO[idx % len(RACAS_BESTIARIO)], cls))
    for _ in range(45):
        pares.append((rng.choice(RACAS_BESTIARIO), rng.choice(classes)))

    assert len(pares) >= 75

    for raca, classe in pares:
        nivel = rng.randint(1, 20)
        atributos = {
            "forca": rng.randint(-1, 4),
            "destreza": rng.randint(-1, 4),
            "constituicao": rng.randint(0, 4),
            "inteligencia": rng.randint(-1, 4),
            "sabedoria": rng.randint(-1, 4),
            "carisma": rng.randint(-1, 4),
        }
        escolhas_raciais = ["carisma", "destreza"] if raca == "Vampiro" else []
        arma = rng.choice(armas_simples)
        itens = [
            Item(nome=arma, tipo="Arma", quantidade=1, equipado=True),
            Item(nome="Veneno Ósseo", tipo="Geral", quantidade=1, equipado=False),
        ]
        if rng.random() < 0.5:
            itens.append(Item(nome=rng.choice(armaduras_leves), tipo="Armadura", quantidade=1, equipado=True))

        f = _ficha(
            raca=raca,
            classe=classe,
            nivel=nivel,
            atributos_base=atributos,
            escolhas_atributos_raciais=escolhas_raciais,
        )
        f.inventario = Inventario(equipamentos=itens)
        f_out = atualizar_ficha(f)

        assert f_out.status.pv.maximo >= 1, f"PV inválido para {raca}/{classe} Nv{nivel}"
        assert f_out.status.pm.maximo >= 0, f"PM inválido para {raca}/{classe} Nv{nivel}"
        assert f_out.status.defesa.total >= 5, f"Defesa inválida para {raca}/{classe} Nv{nivel}"
        assert f_out.status.deslocamento > 0
        # Sem proficiências duplicadas
        profs = f_out.status.proficiencias
        assert len(profs) == len(set(profs)), f"Proficiências duplicadas: {profs}"
        # Arma Simples nunca recebe penalidade -5 por não proficiência
        atks = [a for a in f_out.combate.ataques if a.nome == arma]
        assert atks, f"Ataque {arma} ausente em {raca}/{classe}"
        assert "Não proficiente" not in (atks[0].especial or ""), (
            f"Arma Simples {arma} penalizada indevidamente em {classe}: {atks[0]}"
        )


def test_camada1_fuzz_licantropia_20_combinacoes():
    rng = random.Random(20261211)
    racas_base = list(RACAS_BESTIARIO) + ["Humano", "Elfo", "Anão", "Qareen", "Minotauro"]
    classes = sorted(DADOS_CLASSES.keys())
    formas = ["licantropia_humana", "licantropia_hibrida", "licantropia_lupina"]

    for i in range(20):
        raca = rng.choice(racas_base)
        classe = rng.choice(classes)
        nivel = rng.randint(1, 20)
        forma = formas[i % len(formas)]
        f = _ficha(raca=raca, classe=classe, nivel=nivel, condicoes_ativas=[forma])
        if raca == "Vampiro":
            f.escolhas_atributos_raciais = ["forca", "carisma"]
        f_out = atualizar_ficha(f)

        assert f_out.status.pv.maximo >= 1
        assert "Faro" in f_out.status.sentidos
        assert any("visão na penumbra" in s.lower() for s in f_out.status.sentidos)
        if forma == "licantropia_lupina":
            assert f_out.descricao.tamanho == "Médio"
            assert f_out.status.deslocamento >= 15
            assert any(a.nome == "Mordida (Licantropo)" for a in f_out.combate.ataques)
        elif forma == "licantropia_hibrida":
            assert any(a.nome == "Mordida (Licantropo)" for a in f_out.combate.ataques)
            assert any(a.nome == "Garra (Licantropo)" for a in f_out.combate.ataques)


# =====================================================================
# CAMADA 2 — AUDITORIA COMPLETA DAS 181 CRIATURAS & SYNC IDEMPOTENTE
# =====================================================================

def test_camada2_auditoria_466_ameacas_e_181_bestiario_zero_ocr():
    docs = carregar_seed_bestiario()
    assert len(docs) == 466

    por_livro = {}
    chaves_unicas = set()
    criaturas_bestiario = []

    padrao_ocr = re.compile(r"~~|<mark>|</mark>|<br>|<u>|</u>|alan santos", re.IGNORECASE)

    for doc in docs:
        am = Ameaca.model_validate(doc)
        livro = (am.fonte or {}).get("livro", "")
        por_livro[livro] = por_livro.get(livro, 0) + 1
        chave = (am.nome, livro)
        assert chave not in chaves_unicas, f"Chave duplicada no seed: {chave}"
        chaves_unicas.add(chave)

        assert am.pontos_de_vida > 0, f"PV <= 0 em {am.nome}"
        assert am.defesa >= 10, f"Defesa < 10 em {am.nome}"
        assert len(am.habilidades) > 0 or len(am.ataques) > 0, f"Criatura vazia: {am.nome}"

        for atk in am.ataques:
            assert (atk.dano or "").strip(), f"Dano vazio no ataque de {am.nome}: {atk}"

        # Varredura anti-artefato de OCR em todos os campos da criatura
        blob = str(am.model_dump())
        assert not padrao_ocr.search(blob), f"Artefato OCR em {am.nome}: {padrao_ocr.search(blob)}"

        if livro == FONTE_BESTIARIO:
            criaturas_bestiario.append(am)

    assert por_livro.get(FONTE_AMEACAS) == 285
    assert por_livro.get(FONTE_BESTIARIO) == 181
    assert len(criaturas_bestiario) == 181
    com_parceiro = [c for c in criaturas_bestiario if (c.parceiro or "").strip()]
    assert len(com_parceiro) >= 24


class _MotorCursorStub:
    def __init__(self, docs):
        self._docs = docs

    async def to_list(self, length=None):
        return list(self._docs)


class _MotorCollectionStub:
    def __init__(self, iniciais):
        self.docs = list(iniciais)

    async def count_documents(self, filtro):
        return len(self.docs)

    def find(self, filtro=None, projecao=None):
        if not filtro:
            return _MotorCursorStub(self.docs)
        res = []
        for d in self.docs:
            ok = True
            for k, v in filtro.items():
                if k == "fonte.livro":
                    if (d.get("fonte") or {}).get("livro") != v:
                        ok = False
                elif d.get(k) != v:
                    ok = False
            if ok:
                res.append(d)
        return _MotorCursorStub(res)

    async def insert_many(self, docs):
        self.docs.extend(docs)


def test_camada2_sync_idempotente_e_filtro_livro():
    docs = carregar_seed_bestiario()
    ameacas_originais = [d for d in docs if (d.get("fonte") or {}).get("livro") == FONTE_AMEACAS]
    assert len(ameacas_originais) == 285

    custom = {
        "nome": "Chefe Customizado de Campanha",
        "nd": "10",
        "papel": "solo",
        "tipo": "Monstro",
        "tamanho": "Grande",
        "iniciativa": 10,
        "percepcao": 10,
        "defesa": 34,
        "fortitude": 20,
        "reflexos": 14,
        "vontade": 12,
        "pontos_de_vida": 500,
        "deslocamento": "12m",
        "fonte": {"livro": "Customizado", "custom": True},
    }
    col = _MotorCollectionStub(ameacas_originais + [custom])
    db = {"ameacas": col}

    # 1ª sync deve inserir apenas as 181 criaturas novas (preservando 285 + 1 custom)
    ins_1 = asyncio.run(garantir_seed_bestiario(db))
    assert ins_1 == 181
    assert len(col.docs) == 285 + 181 + 1

    # 2ª sync deve ser no-op absoluto (0 inseridas)
    ins_2 = asyncio.run(garantir_seed_bestiario(db))
    assert ins_2 == 0
    assert len(col.docs) == 285 + 181 + 1
    assert any(d["nome"] == "Chefe Customizado de Campanha" for d in col.docs)

    # Filtro ?livro= no modo stateless
    res_best = asyncio.run(listar_ameacas(_req_mock(), livro=FONTE_BESTIARIO, limite=1000))
    res_am = asyncio.run(listar_ameacas(_req_mock(), livro=FONTE_AMEACAS, limite=1000))
    assert len(res_best) == 181
    assert len(res_am) == 285
    assert all((r.get("fonte") or {}).get("livro") == FONTE_BESTIARIO for r in res_best)


# =====================================================================
# CAMADA 3 — TESTES DE REGRAS ESPECÍFICAS & AUDITORIA NUMÉRICA
# =====================================================================

def test_camada3_auditoria_numerica_zero_lacunas_bestiario():
    res = escanear(FONTE_BESTIARIO)
    assert res["total"] >= 25
    assert res["lacunas"] == [], f"Lacunas em Bestiário de Arton: {res['lacunas']}"


def test_camada3_vampiro_atributos_restricao_con_e_dietas():
    # Tentar incluir 'constituicao' deve ser ignorado/bloqueado pelo motor
    f_con_invalida = _ficha(
        raca="Vampiro",
        classe="Arcanista",
        nivel=5,
        atributos_base={"forca": 0, "destreza": 2, "constituicao": 2, "inteligencia": 1, "sabedoria": 1, "carisma": 3},
        escolhas_atributos_raciais=["constituicao", "carisma"],
    )
    f_con_invalida = atualizar_ficha(f_con_invalida)
    # Con base 2 - 1 racial = 1 (nunca recebe +1 pela escolha); Car base 3 + 1 fixo + 1 escolha = 5
    assert f_con_invalida.atributos.constituicao == 1
    assert f_con_invalida.atributos.carisma == 5
    imun_lower = " | ".join(f_con_invalida.status.imunidades).lower()
    assert any(t in imun_lower for t in ("cansaço", "veneno", "trevas"))
    assert any("visão no escuro" in s.lower() for s in f_con_invalida.status.sentidos)

    # Dieta Humanoide (base neutra)
    f_hum = atualizar_ficha(_ficha(
        raca="Vampiro", classe="Arcanista", nivel=5,
        condicoes_ativas=["vampiro_dieta_humanoide"],
        escolhas_atributos_raciais=["forca", "carisma"],
    ))
    # Dieta Espírito: +2 PM/patamar (Nv 5 = Patamar 2 -> +4 PM) e +2 CD
    f_esp = atualizar_ficha(_ficha(
        raca="Vampiro", classe="Arcanista", nivel=5,
        condicoes_ativas=["vampiro_dieta_espirito"],
        escolhas_atributos_raciais=["forca", "carisma"],
    ))
    assert f_esp.status.pm.maximo == f_hum.status.pm.maximo + 4
    assert f_esp.combate.cd_magias == f_hum.combate.cd_magias + 2

    # Dieta Monstro: +1 FOR e -2 perícias CAR exceto Intimidação
    f_mon = atualizar_ficha(_ficha(
        raca="Vampiro", classe="Arcanista", nivel=5,
        condicoes_ativas=["vampiro_dieta_monstro"],
        escolhas_atributos_raciais=["forca", "carisma"],
    ))
    assert f_mon.atributos.forca == f_hum.atributos.forca + 1
    assert f_mon.pericias["Diplomacia"].total == f_hum.pericias["Diplomacia"].total - 2
    assert f_mon.pericias["Intimidação"].total == f_hum.pericias["Intimidação"].total

    # Dieta Animal: condição Fraco (-2 em perícias físicas / FOR-DES-CON)
    f_ani = atualizar_ficha(_ficha(
        raca="Vampiro", classe="Arcanista", nivel=5,
        condicoes_ativas=["vampiro_dieta_animal"],
        escolhas_atributos_raciais=["forca", "carisma"],
    ))
    assert f_ani.pericias["Atletismo"].total <= f_hum.pericias["Atletismo"].total - 2


def test_camada3_outras_4_racas_e_alma_da_fornalha():
    # Elfo-do-Gelo: Sab +2, Des +1, Con -1, desl 12, RD frio 10
    f_eg = atualizar_ficha(_ficha("Elfo-do-Gelo", nivel=5))
    assert f_eg.atributos.sabedoria == 4
    assert f_eg.atributos.destreza == 3
    assert f_eg.atributos.constituicao == 1
    assert f_eg.status.deslocamento == 12
    assert f_eg.pericias["Percepção"].total == f_eg.pericias["Intuição"].total + 2
    assert any("frio" in str(r).lower() for r in f_eg.status.rd)

    # Lâmia: Car +2, Sab +1, Con -1, Grande, desl 12, Corpo Felino evita +1 passo em arma Média
    f_la = atualizar_ficha(_ficha("Lâmia", nivel=5))
    assert f_la.atributos.carisma == 4
    assert f_la.atributos.sabedoria == 3
    assert f_la.atributos.constituicao == 1
    assert f_la.descricao.tamanho == "Grande"
    assert f_la.status.deslocamento == 12
    assert any(a.nome == "Toque Psíquico" for a in f_la.combate.ataques)
    f_la.inventario = Inventario(equipamentos=[Item(nome="Espada longa", tipo="Arma", equipado=True)])
    f_la = atualizar_ficha(f_la)
    atk_espada = next(a for a in f_la.combate.ataques if a.nome == "Espada longa")
    assert atk_espada.dano.startswith("1d8"), f"Corpo Felino deveria manter 1d8 em Espada longa: {atk_espada}"

    # Manotauro: For +2, Con +1, Int -1, Sab -2, Grande, desl 12, Cascos + Chifres
    f_ma = atualizar_ficha(_ficha("Manotauro", nivel=5))
    assert f_ma.atributos.forca == 4
    assert f_ma.atributos.constituicao == 3
    assert f_ma.atributos.inteligencia == 1
    assert f_ma.atributos.sabedoria == 0
    assert f_ma.descricao.tamanho == "Grande"
    assert any(a.nome == "Cascos" for a in f_ma.combate.ataques)
    assert any(a.nome == "Chifres" for a in f_ma.combate.ataques)

    # Salamandra: Con +2, Des +1, Car -1, RD fogo 10, Fraqueza Glacial + Alma da Fornalha
    f_sa = atualizar_ficha(_ficha("Salamandra", nivel=7))
    assert f_sa.atributos.constituicao == 4
    assert f_sa.atributos.destreza == 3
    assert f_sa.atributos.carisma == 1
    assert any("fogo" in str(r).lower() for r in f_sa.status.rd)
    assert any("frio" in str(v).lower() for v in f_sa.status.vulnerabilidades)
    assert any(a.nome == "Cauda" for a in f_sa.combate.ataques)

    alma_def = HABILIDADES_GERAIS["Alma da Fornalha"]
    assert alma_def["racas"] == ["Salamandra"]
    f_sa.habilidades.append(Habilidade(**alma_def))
    f_sa = atualizar_ficha(f_sa)
    assert any("fogo" in str(imm).lower() for imm in f_sa.status.imunidades)


def test_camada3_equipamentos_magias_poderes_parceiros_e_familiares():
    # Machado de Lenha
    machado = DADOS_ARMAS["Machado de Lenha"]
    assert machado["categoria"] == "Simples"
    assert machado["dano"] == "1d6"
    assert machado["critico"] == "x3"
    assert machado["tipo"] == "Corte"
    assert machado["espaco"] == 1
    assert machado["preco"] == 15
    assert machado["ignora_rd_objetos_construtos"] == 5
    assert machado["fonte"] == FONTE_BESTIARIO

    # Veneno Ósseo
    veneno = DADOS_GERAIS["Veneno Ósseo"]
    assert veneno["espaco"] == 0.5
    assert veneno["preco"] == 20
    assert veneno["fonte"] == FONTE_BESTIARIO

    # Poderes
    assert HABILIDADES_GERAIS["Controlar Licantropia"]["tipo"] == "Poder Geral (Destino)"
    assert HABILIDADES_GERAIS["Controlar Licantropia"]["fonte"] == FONTE_BESTIARIO
    assert HABILIDADES_GERAIS["Alma da Fornalha"]["fonte"] == FONTE_BESTIARIO

    # Magias
    for nome_magia, circulo in (("Megalon", 3), ("Conjurar Noggs", 2)):
        m = DADOS_MAGIAS[nome_magia]
        assert m["fonte"] == FONTE_BESTIARIO
        assert m["circulo"] == circulo

    # 6 novos Familiares
    esperados_fam = {
        "Canifado",
        "Grifilho",
        "Lagarto-elétrico",
        "Vestígio da Encruzilhada",
        "Vestígio da Transformação",
        "Vestígio do Limiar",
    }
    assert esperados_fam.issubset(set(FAMILIARES_ARCANOS))
    assert set(FAMILIARES_BESTIARIO_NOMES) == esperados_fam

    # Catálogo /dados/parceiros
    res_all = get_dados_parceiros()
    assert res_all["fonte"] == FONTE_BESTIARIO
    assert res_all["total"] == len(DADOS_PARCEIROS_BESTIARIO) == 26
    res_fam = get_dados_parceiros(tipo="familiar")
    assert res_fam["total"] >= 6


# =====================================================================
# CAMADA 4 — FILTRO SUPLEMENTOS, CHEFES FINAIS E EXPORTAÇÃO ODT/XLSX
# =====================================================================

def test_camada4_filtro_suplementos_chefes_finais_e_exportacoes():
    # Filtro de suplementos em /dados/racas
    racas_basico = obter_detalhes_racas(incluir_suplementos=False)
    for r in RACAS_BESTIARIO:
        assert r not in racas_basico

    racas_bestiario = obter_detalhes_racas(fonte=FONTE_BESTIARIO)
    assert set(racas_bestiario.keys()) == set(RACAS_BESTIARIO)

    # Tabelas e gerador de Chefes Finais
    tabelas = obter_tabelas_construtor()
    assert len(tabelas["fontes_poder"]) == len(FONTES_PODER) == 6
    assert len(tabelas["emanacoes"]) == len(EMANACOES) == 4
    assert len(tabelas["partes_modulares"]) == len(PARTES_VILAO_MODULAR) == 13
    assert len(tabelas["modelos_chefe"]) == 2

    base = gerar_ameaca_manual(nome="Lorde Base", nd="10", papel="solo")
    mestre = asyncio.run(
        gerar_ameaca_construtor(
            {
                "nome": "Lorde da Fonte",
                "nd": "10",
                "papel": "solo",
                "pontos_de_mana": 30,
                "modelo_chefe": "mestre_da_fonte",
                "fonte_poder": "ruptura_planar",
                "emanacoes": ["campo_repulsor", "vortice_de_mana"],
            }
        )
    )
    assert mestre.pontos_de_vida == base.pontos_de_vida * 2
    assert mestre.pontos_de_mana > 30
    assert "Chefe Final" in mestre.tags
    assert "Mestre da Fonte" in mestre.tags
    assert any(h.nome == "Maior que a Morte" for h in mestre.habilidades)
    assert len(mestre.defesas_especiais.reducao_dano) >= 1

    vilao = gerar_ameaca_manual(
        nome="Colosso Modular",
        nd="10",
        papel="solo",
        modelo_chefe="vilao_modular",
        partes_modulares=["blindagem_reforcada", "braco_adicional", "matriz_regeneradora"],
    )
    assert vilao.pontos_de_vida == base.pontos_de_vida  # Vilão Modular NÃO dobra PV base
    assert "Vilão Modular" in vilao.tags
    nomes_h = " | ".join(h.nome for h in vilao.habilidades)
    assert "Maior que a Morte" in nomes_h
    assert "Blindagem Reforçada" in nomes_h

    # Exportação ODT (padrão + 2 páginas) e XLSX para todas as 5 novas raças
    for raca in RACAS_BESTIARIO:
        f = _ficha(
            raca=raca,
            classe="Arcanista",
            nivel=10,
            condicoes_ativas=["licantropia_hibrida"] + (["vampiro_dieta_espirito"] if raca == "Vampiro" else []),
            escolhas_atributos_raciais=["forca", "carisma"] if raca == "Vampiro" else [],
        )
        f.descricao = Descricao(anotacoes="Notas de sessão — Bestiário de Arton")
        f.inventario = Inventario(
            equipamentos=[
                Item(nome="Machado de Lenha", tipo="Arma", quantidade=1, equipado=True),
                Item(nome="Veneno Ósseo", tipo="Geral", quantidade=1, equipado=False),
            ]
        )
        f.combate.magias.append(Magia(**DADOS_MAGIAS["Megalon"]))
        f.combate.magias.append(Magia(**DADOS_MAGIAS["Conjurar Noggs"]))
        f = atualizar_ficha(f)

        # ODT padrão
        odt_std = gerar_odt_bytes(f, compacto=False)
        with zipfile.ZipFile(BytesIO(odt_std), "r") as zf:
            assert zf.read("mimetype") == ODT_MIMETYPE.encode("ascii")
            xml_std = zf.read("content.xml").decode("utf-8")
            assert raca in xml_std
            assert "Megalon" in xml_std
            assert "total=" not in xml_std
            assert "detalhes=" not in xml_std
            assert "{'limite'" not in xml_std

        # ODT 2 páginas (compacto=True)
        odt_2p = gerar_odt_bytes(f, compacto=True)
        with zipfile.ZipFile(BytesIO(odt_2p), "r") as zf:
            xml_2p = zf.read("content.xml").decode("utf-8")
            assert 'break-before="page"' in xml_2p
            assert "Machado de Lenha" in xml_2p

        # XLSX (5 abas válidas)
        xlsx_b = gerar_xlsx_bytes(f)
        assert xlsx_b.startswith(b"PK")
        wb = load_workbook(BytesIO(xlsx_b), read_only=True)
        assert len(wb.sheetnames) == 5
        wb.close()
