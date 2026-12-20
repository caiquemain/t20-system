# -*- coding: utf-8 -*-
"""Testes de regressão do Lote 5 do Pente-Fino (v2.19.0):
- Zero descrições truncadas ou com marcas d'água/OCR nos 5 catálogos limpos:
  dados_equipamentos_herois, dados_deuses_menores, dados_equipamentos_deuses,
  dados_distincoes_herois e dados_itens_magicos_herois
- Spot-checks de itens/poderes restaurados
- Zero lacunas na auditoria para todos os 6 livros
"""
import importlib

import pytest

from src.dados_deuses_menores import DADOS_PODERES_CONCEDIDOS_MENORES
from src.dados_equipamentos_deuses import (
    DADOS_GERAIS_DEUSES,
    DADOS_ITENS_LITURGICOS_DEUSES,
)
from src.dados_equipamentos_herois import DADOS_ARMAS_HEROIS
from src.dados_itens_magicos_herois import (
    DADOS_ENCANTOS_ARMAS_HEROIS,
    DADOS_ENCANTOS_ESOTERICOS_HEROIS,
)
from src.regras.auditoria import escanear


def _is_trunc(s: str) -> bool:
    if not isinstance(s, str) or len(s.strip()) < 25:
        return False
    s = s.strip()
    if s.endswith(("...", "…")):
        return False
    return not s.endswith((".", "!", "?", ")", '"', "”", "’", "'"))


def _scan(obj, path="", out=None):
    if out is None:
        out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("descricao", "crencas", "obrigacoes", "admissao") and isinstance(v, str):
                if _is_trunc(v):
                    out.append(("TRUNC", f"{path}.{k}", v[-80:]))
                for bad in ("Arsenal dos Heróis", "Itens Superiores", "ALAN SANTOS VIEIRA", "\\_", "\\*", "######"):
                    if bad in v:
                        out.append(("BAD", f"{path}.{k}", bad))
            elif isinstance(v, (dict, list)):
                _scan(v, f"{path}.{k}" if path else str(k), out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, (dict, list)):
                _scan(v, f"{path}[{i}]", out)
    return out


@pytest.mark.parametrize(
    "modname",
    [
        "src.dados_equipamentos_herois",
        "src.dados_deuses_menores",
        "src.dados_equipamentos_deuses",
        "src.dados_distincoes_herois",
        "src.dados_itens_magicos_herois",
    ],
)
def test_zero_truncacoes_e_marcas_ocr(modname):
    m = importlib.import_module(modname)
    issues = []
    for name, val in vars(m).items():
        if name.isupper() and isinstance(val, (dict, list)):
            _scan(val, name, issues)
    assert issues == [], f"Problemas de OCR em {modname}: {issues[:10]}"


def test_spot_checks_descricoes_restauradas():
    assert "evita o ataque." in DADOS_ARMAS_HEROIS["Bastão lúdico"]["descricao"]
    assert "ação de movimento." in DADOS_ARMAS_HEROIS["Besta de mão"]["descricao"]
    assert "cegar uma criatura" in DADOS_ENCANTOS_ARMAS_HEROIS["Alvorada"]["descricao"]
    assert "Arsenal dos Heróis" not in DADOS_ENCANTOS_ESOTERICOS_HEROIS["Verdugo"]["descricao"]
    assert "em +1,5m" not in DADOS_ENCANTOS_ARMAS_HEROIS["Infestada"]["descricao"]
    assert "+1 nas rolagens de dano" in DADOS_PODERES_CONCEDIDOS_MENORES["Espadachim Divino"]["descricao"]
    assert "+2 na rolagem de dano" in DADOS_PODERES_CONCEDIDOS_MENORES["Espírito da Alcateia"]["descricao"]
    assert "crédulos" in DADOS_GERAIS_DEUSES["Amuleto de Nimb"]["descricao"]
    assert "Acessório maior" in DADOS_ITENS_LITURGICOS_DEUSES["Coração Corrompido"]["descricao"]
    assert "######" not in DADOS_GERAIS_DEUSES["Contas de oração"]["descricao"]


@pytest.mark.parametrize(
    "livro",
    [
        "T20 JdA",
        "Ameaças de Arton",
        "Heróis de Arton",
        "Deuses de Arton",
        "Atlas de Arton",
        "Bestiário de Arton",
    ],
)
def test_auditoria_todos_os_livros_zero_lacunas(livro):
    res = escanear(livro)
    assert res["lacunas"] == [], f"Lacunas em {livro}: {res['lacunas']}"
