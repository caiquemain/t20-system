# -*- coding: utf-8 -*-
"""Testes do seed automático do Bestiário (466 ameaças: 285 Ameaças + 181 Bestiário)."""
import asyncio
from src.models import Ameaca
from src.routers.ameacas import carregar_seed_bestiario, garantir_seed_bestiario


class _FakeCursor:
    def __init__(self, docs):
        self._docs = docs

    async def to_list(self, length=None):
        return list(self._docs)


class _FakeCollection:
    def __init__(self):
        self.docs = []

    async def count_documents(self, filtro):
        return len(self.docs)

    def find(self, filtro=None, projecao=None):
        return _FakeCursor(self.docs)

    async def insert_many(self, docs):
        self.docs.extend(docs)


def test_seed_bestiario_valido_e_idempotente():
    docs = carregar_seed_bestiario()
    assert len(docs) == 466
    # Amostra de validação Pydantic
    for d in (docs[0], docs[len(docs) // 2], docs[-1]):
        am = Ameaca.model_validate(d)
        assert am.nome and am.nd

    fake_db = {"ameacas": _FakeCollection()}
    inseridos_1 = asyncio.run(garantir_seed_bestiario(fake_db))
    assert inseridos_1 == 466
    assert len(fake_db["ameacas"].docs) == 466

    # Segunda execução não duplica
    inseridos_2 = asyncio.run(garantir_seed_bestiario(fake_db))
    assert inseridos_2 == 0
    assert len(fake_db["ameacas"].docs) == 466
