# -*- coding: utf-8 -*-
"""Testes automatizados do Sistema de Backup & Restauração (Local .json & Google Drive)."""
import asyncio
from types import SimpleNamespace

from bson import ObjectId
from fastapi import HTTPException

from src.models import Atributos, Cabecalho, ClasseInfo, Personagem
from src.routers.backup import (
    FORMATO_BACKUP,
    OpcoesRestauracaoRequest,
    exportar_backup_mongo,
    restaurar_backup_mongo,
    validar_backup,
)


class _FakeResult:
    def __init__(self, inserted_id=None, deleted_count=0):
        self.inserted_id = inserted_id
        self.deleted_count = deleted_count


class _FakeCursor:
    def __init__(self, docs):
        self._docs = list(docs)

    async def to_list(self, length=None):
        return self._docs[:length] if length else list(self._docs)


def _match(doc, filtro):
    if not filtro:
        return True
    for k, v in filtro.items():
        if k == "$or":
            if not any(_match(doc, sub) for sub in v):
                return False
        elif k == "fonte.custom":
            if (doc.get("fonte") or {}).get("custom") != v:
                return False
        elif k == "fonte.livro":
            livro = (doc.get("fonte") or {}).get("livro")
            if isinstance(v, dict) and "$nin" in v:
                if livro in v["$nin"]:
                    return False
            elif livro != v:
                return False
        else:
            if doc.get(k) != v:
                return False
    return True


class _FakeCollection:
    def __init__(self, docs=None):
        self.docs = [dict(d) for d in (docs or [])]

    def find(self, filtro=None, projecao=None):
        return _FakeCursor([d for d in self.docs if _match(d, filtro)])

    async def find_one(self, filtro):
        for d in self.docs:
            if _match(d, filtro):
                return dict(d)
        return None

    async def insert_one(self, doc):
        novo = dict(doc)
        if "_id" not in novo or novo["_id"] is None:
            novo["_id"] = ObjectId()
        self.docs.append(novo)
        return _FakeResult(inserted_id=novo["_id"])

    async def update_one(self, filtro, update):
        for i, d in enumerate(self.docs):
            if _match(d, filtro):
                if "$set" in update:
                    self.docs[i] = {**d, **update["$set"]}
                return _FakeResult()
        return _FakeResult()

    async def delete_many(self, filtro):
        antes = len(self.docs)
        self.docs = [d for d in self.docs if not _match(d, filtro)]
        return _FakeResult(deleted_count=antes - len(self.docs))


class _FakeDB:
    def __init__(self, personagens=None, historico=None, ameacas=None):
        self.cols = {
            "personagens": _FakeCollection(personagens),
            "historico": _FakeCollection(historico),
            "ameacas": _FakeCollection(ameacas),
        }

    def __getitem__(self, name):
        return self.cols[name]


def _req(db=None):
    return SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(db=db)))


def _ameaca_custom_dict(nome="Boss Custom"):
    return {
        "nome": nome,
        "nd": "5",
        "tipo": "Monstro",
        "tamanho": "Grande",
        "papel": "solo",
        "iniciativa": 6,
        "percepcao": 6,
        "defesa": 24,
        "fortitude": 14,
        "reflexos": 10,
        "vontade": 8,
        "pontos_de_vida": 200,
        "deslocamento": "12m",
        "fonte": {"livro": "Customizada", "custom": True},
    }


def _ameaca_oficial_dict(nome="Goblin Oficial", livro="Ameaças de Arton"):
    d = _ameaca_custom_dict(nome=nome)
    d["fonte"] = {"livro": livro}
    return d


def test_validar_backup_completo_recalcula_fichas():
    p_vampiro = {
        "_id": "orig-1",
        "cabecalho": {"nome": "Vlad", "raca": "Vampiro", "nivel_total": 5},
        "classes": [{"nome": "Arcanista", "nivel": 5, "primaria": True}],
        "atributos_base": {"forca": 0, "destreza": 2, "constituicao": 2, "inteligencia": 1, "sabedoria": 1, "carisma": 3},
        "escolhas_atributos_raciais": ["forca", "carisma"],
        # Status intencionalmente zerado para garantir que o motor recalcula
        "status": {"pv": {"atual": 1, "maximo": 1}, "pm": {"atual": 1, "maximo": 1}},
    }
    p_guerreiro = {
        "_id": "orig-2",
        "cabecalho": {"nome": "Tarek", "raca": "Humano", "nivel_total": 3},
        "classes": [{"nome": "Guerreiro", "nivel": 3, "primaria": True}],
    }
    payload = {
        "formato": FORMATO_BACKUP,
        "schema_version": 1,
        "tipo": "completo",
        "exportado_em": "2026-12-20T00:00:00Z",
        "dados": {
            "personagens": [p_vampiro, p_guerreiro],
            "historicos": {
                "orig-1": [{"nivel": 5, "tipo": "level_up", "resumo": ["Subiu para 5"]}],
            },
            "ameacas_custom": [_ameaca_custom_dict("Dracolich da Campanha")],
        },
    }
    res = asyncio.run(validar_backup(payload))
    assert res["valido"] is True
    assert res["resumo"] == {"personagens": 2, "historicos": 1, "ameacas_custom": 1}
    assert res["erros"] == []
    # Vampiro recalculado pelo motor: PV > 1 e PM > 1
    vlad = next(p for p in res["dados"]["personagens"] if p["cabecalho"]["nome"] == "Vlad")
    assert vlad["status"]["pv"]["maximo"] > 10
    assert vlad["status"]["pm"]["maximo"] > 10
    assert vlad["atributos"]["carisma"] == 5
    assert vlad["atributos"]["constituicao"] == 1


def test_validar_ficha_individual_e_json_cru_e_malformado():
    f_cru = Personagem(
        cabecalho=Cabecalho(nome="Lyra", raca="Elfo", nivel_total=2),
        classes=[ClasseInfo(nome="Bardo", nivel=2, primaria=True)],
        atributos_base=Atributos(carisma=3),
    ).model_dump(by_alias=True, mode="json")

    res_cru = asyncio.run(validar_backup(f_cru))
    assert res_cru["valido"] is True
    assert res_cru["tipo"] == "ficha_individual"
    assert res_cru["resumo"]["personagens"] == 1

    res_ind = asyncio.run(
        validar_backup({
            "ficha": f_cru,
            "historico": [{"nivel": 2, "tipo": "level_up"}],
        })
    )
    assert res_ind["valido"] is True
    assert res_ind["resumo"] == {"personagens": 1, "historicos": 1, "ameacas_custom": 0}

    try:
        asyncio.run(validar_backup({"nao_reconhecido": True}))
        assert False, "Deveria lançar HTTPException 400"
    except HTTPException as exc:
        assert exc.status_code == 400


def test_exportar_e_restaurar_mongodb_3_estrategias():
    oid_existente = ObjectId()
    db = _FakeDB(
        personagens=[{
            "_id": oid_existente,
            "cabecalho": {"nome": "Existente", "raca": "Humano", "nivel_total": 1},
            "classes": [{"nome": "Guerreiro", "nivel": 1, "primaria": True}],
        }],
        historico=[{
            "_id": ObjectId(),
            "personagem_id": str(oid_existente),
            "nivel": 1,
            "tipo": "criacao",
        }],
        ameacas=[
            _ameaca_oficial_dict("Goblin Oficial", "Ameaças de Arton"),
            _ameaca_oficial_dict("Dragão-de-Aço", "Bestiário de Arton"),
            _ameaca_custom_dict("Vilão Custom Antigo"),
        ],
    )

    # Exportação não deve incluir ameaças oficiais do seed
    exp = asyncio.run(exportar_backup_mongo(_req(db)))
    assert exp["formato"] == FORMATO_BACKUP
    assert len(exp["dados"]["personagens"]) == 1
    assert len(exp["dados"]["ameacas_custom"]) == 1
    assert exp["dados"]["ameacas_custom"][0]["nome"] == "Vilão Custom Antigo"

    # 1. mesclar_copia: cria novo _id e remapeia histórico sem apagar existente
    old_id = str(oid_existente)
    pacote_merge = {
        "personagens": [{
            "_id": old_id,
            "cabecalho": {"nome": "Cópia Importada", "raca": "Humano", "nivel_total": 4},
            "classes": [{"nome": "Guerreiro", "nivel": 4, "primaria": True}],
        }],
        "historicos": {old_id: [{"nivel": 4, "tipo": "level_up"}]},
        "ameacas_custom": [_ameaca_custom_dict("Vilão Importado")],
    }
    r_merge = asyncio.run(
        restaurar_backup_mongo(
            OpcoesRestauracaoRequest(dados=pacote_merge, estrategia="mesclar_copia"),
            _req(db),
        )
    )
    assert r_merge["restaurados"] == {"personagens": 1, "historicos": 1, "ameacas_custom": 1}
    assert len(db["personagens"].docs) == 2
    copia = next(d for d in db["personagens"].docs if d["cabecalho"]["nome"] == "Cópia Importada")
    assert str(copia["_id"]) != old_id
    hist_copia = [h for h in db["historico"].docs if h["personagem_id"] == str(copia["_id"])]
    assert len(hist_copia) == 1 and hist_copia[0]["nivel"] == 4

    # 2. atualizar: sobrescreve oid_existente in-place
    pacote_upd = {
        "personagens": [{
            "_id": old_id,
            "cabecalho": {"nome": "Existente Atualizado", "raca": "Humano", "nivel_total": 7},
            "classes": [{"nome": "Guerreiro", "nivel": 7, "primaria": True}],
        }],
        "historicos": {},
        "ameacas_custom": [],
    }
    asyncio.run(
        restaurar_backup_mongo(
            OpcoesRestauracaoRequest(
                dados=pacote_upd,
                estrategia="atualizar",
                incluir_historicos=False,
                incluir_ameacas=False,
            ),
            _req(db),
        )
    )
    atualizado = next(d for d in db["personagens"].docs if d["_id"] == oid_existente)
    assert atualizado["cabecalho"]["nome"] == "Existente Atualizado"
    assert atualizado["cabecalho"]["nivel_total"] == 7

    # 3. substituir: limpa fichas/ameaças customizadas, mas PRESERVA seed oficial!
    pacote_sub = {
        "personagens": [{
            "_id": str(ObjectId()),
            "cabecalho": {"nome": "Único Pós-Restore", "raca": "Elfo", "nivel_total": 2},
            "classes": [{"nome": "Mago", "nivel": 2, "primaria": True}],
        }],
        "historicos": {},
        "ameacas_custom": [_ameaca_custom_dict("Novo Boss Custom")],
    }
    r_sub = asyncio.run(
        restaurar_backup_mongo(
            OpcoesRestauracaoRequest(dados=pacote_sub, estrategia="substituir"),
            _req(db),
        )
    )
    assert r_sub["restaurados"] == {"personagens": 1, "historicos": 0, "ameacas_custom": 1}
    assert len(db["personagens"].docs) == 1
    assert db["personagens"].docs[0]["cabecalho"]["nome"] == "Único Pós-Restore"
    nomes_ameacas = {a["nome"] for a in db["ameacas"].docs}
    assert "Goblin Oficial" in nomes_ameacas
    assert "Dragão-de-Aço" in nomes_ameacas
    assert "Vilão Custom Antigo" not in nomes_ameacas
    assert "Novo Boss Custom" in nomes_ameacas
