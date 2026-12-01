# -*- coding: utf-8 -*-
"""Auditoria exaustiva do catálogo (Plano de Validação Total).

Scanner de efeitos numéricos: para cada habilidade de um livro, verifica se
TODO número presente na descrição está coberto pelo motor de regras por:

1. ``passivo``      – todas as chaves de ``efeitos`` são lidas pelo motor/frontend;
2. ``nome``         – a habilidade é tratada nominalmente no motor (``h.nome == "X"``);
3. ``situacional``  – possui toggles/automáticos em ``dados_situacionais``/``efeitos.situacional``;
4. ``narrativo``    – número puramente descritivo (alcance, tempo, gatilho), justificado
                      em ``dados_situacionais.NARRATIVOS``.

Itens sem nenhuma cobertura são *lacunas* e quebram o teste do livro.
"""
from __future__ import annotations

import functools
import glob
import os
import re
from typing import Any, Dict, Iterator, List, Optional, Tuple

from ..dados_suplementos import FONTE_LIVRO_BASICO

_RAIZ_APP = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_RAIZ_REPO = os.path.abspath(os.path.join(_RAIZ_APP, ".."))

NUMERO = re.compile(r"[+\-–]\s?\d+|\b\d+d\d+|\bRD\s?\d+|\b\d+\s?(?:PM|PV)\b", re.I)

CHAVES_META = {
    "nota", "multiplo", "multipla_escolha", "pre_requisito", "magico",
    "requisitos", "fonte", "situacional",
}

_ALIASES_BASICO = {None, "", FONTE_LIVRO_BASICO, "Tormenta20 JdA", "T20"}


def _fonte_do_item(v: Dict[str, Any]) -> Optional[str]:
    f = v.get("fonte")
    return None if f in _ALIASES_BASICO else f


def pertence_ao_livro(v: Dict[str, Any], livro: str) -> bool:
    f = _fonte_do_item(v)
    if livro == FONTE_LIVRO_BASICO:
        return f is None
    return f == livro


COBERTURA_UI_MOTOR = frozenset({
    "Magia Acelerada",
    "Magia Ampliada",
    "Magia Discreta",
})


@functools.lru_cache(maxsize=1)
def _literais_motor() -> frozenset:
    """Strings literais exclusivamente do motor de regras (app/src/regras/)."""
    arquivos = [
        f for f in glob.glob(os.path.join(_RAIZ_APP, "src", "regras", "*.py"))
        if os.path.basename(f) not in ("auditoria.py", "situacionais.py")
    ]
    lits = set(COBERTURA_UI_MOTOR)
    for f in arquivos:
        try:
            txt = open(f, encoding="utf-8").read()
        except OSError:
            continue
        lits.update(re.findall(r"\"([^\"\n]{0,120})\"", txt))
        lits.update(re.findall(r"'([^'\n]{0,120})'", txt))
    return frozenset(lits)


@functools.lru_cache(maxsize=1)
def _literais_lower() -> frozenset:
    return frozenset(x.lower() for x in _literais_motor())


def _situacional_valido(entradas: Any) -> Optional[str]:
    """Classifica lista de entradas situacionais, rejeitando só-texto sem marcação explícita."""
    if not isinstance(entradas, list) or not entradas:
        return None
    tem_mecanico = False
    for e in entradas:
        if not isinstance(e, dict):
            continue
        mods = e.get("mods") or {}
        chaves_reais = [k for k in mods if k != "texto"]
        if chaves_reais or e.get("vinculado_motor"):
            tem_mecanico = True
        elif not e.get("apenas_lembrete"):
            # Entrada só com {"texto": ...} sem justificativa explícita é LACUNA!
            return None
    return "situacional" if tem_mecanico else "situacional_lembrete"


def catalogos_habilidades() -> Iterator[Tuple[str, Dict[str, Dict[str, Any]]]]:
    from .. import dados_habilidades, dados_habilidades_classe, dados_poderes_concedidos
    from .. import dados_habilidades_raciais, dados_poderes_origem
    yield "Poder Geral", dados_habilidades.HABILIDADES_GERAIS
    yield "Habilidade de Classe", dados_habilidades_classe.DADOS_HABILIDADES_CLASSE
    yield "Poder Concedido", dados_poderes_concedidos.DADOS_PODERES_CONCEDIDOS
    for mod, rot in ((dados_habilidades_raciais, "Racial"), (dados_poderes_origem, "Poder de Origem")):
        for n in dir(mod):
            o = getattr(mod, n)
            if n.isupper() and isinstance(o, dict) and o and isinstance(next(iter(o.values())), dict):
                yield rot, o
    try:
        from .. import dados_poderes_classe_herois, dados_poderes_gerais_herois, dados_poderes_tormenta
        from ..dados_suplementos import FONTE_HEROIS
        for mod, fonte_def in (
            (dados_poderes_classe_herois, FONTE_HEROIS),
            (dados_poderes_gerais_herois, FONTE_HEROIS),
            (dados_poderes_tormenta, FONTE_LIVRO_BASICO),
        ):
            for n in dir(mod):
                o = getattr(mod, n)
                if n.isupper() and isinstance(o, dict) and o and isinstance(next(iter(o.values())), dict):
                    if fonte_def != FONTE_LIVRO_BASICO:
                        o = {k: (v if v.get("fonte") else {**v, "fonte": fonte_def}) for k, v in o.items() if isinstance(v, dict)}
                    yield "Suplemento", o
    except ImportError:  # pragma: no cover
        pass


def itens_do_livro(livro: str) -> List[Tuple[str, str, Dict[str, Any]]]:
    vistos = set()
    out = []
    for cat, d in catalogos_habilidades():
        for k, v in d.items():
            if not isinstance(v, dict) or not pertence_ao_livro(v, livro):
                continue
            nome = v.get("nome") or k
            chave = (nome, (v.get("descricao") or "")[:60])
            if chave in vistos:
                continue
            vistos.add(chave)
            out.append((cat, nome, v))
    return out


def cobertura(nome: str, v: Dict[str, Any]) -> Optional[str]:
    from ..dados_situacionais import NARRATIVOS, SITUACIONAIS
    desc = v.get("descricao") or ""
    if not NUMERO.search(desc):
        return "sem_numero"
    ef = v.get("efeitos") or {}
    sit_raw = ef.get("situacional") or SITUACIONAIS.get(nome)
    if sit_raw:
        res_sit = _situacional_valido(sit_raw)
        if res_sit:
            return res_sit
        return None
    if nome in NARRATIVOS:
        return "narrativo"
    from ..dados_escolhas import PODERES_COM_ESCOLHA
    if nome in PODERES_COM_ESCOLHA:
        return "escolha"
    lits = _literais_motor()
    if nome in lits or nome.lower() in _literais_lower():
        return "nome"
    chaves = [k for k in ef if k not in CHAVES_META]
    if chaves and all(k in lits for k in chaves):
        return "passivo"
    # Habilidades ativáveis: custo em PM é executado por regras/ativaveis.py
    from ..models import Habilidade
    from .ativaveis import extrair_especificacao_ativavel
    try:
        spec = extrair_especificacao_ativavel(Habilidade(nome=nome, descricao=desc, efeitos=ef, tipo=v.get("tipo") or ""))
    except Exception:  # pragma: no cover
        spec = {"ativavel": False}
    if spec.get("ativavel"):
        resto = re.sub(r"[+]?\s?\b\d+\s*PM\b", "", desc, flags=re.I)
        if not NUMERO.search(resto):
            return "ativavel"
    return None


def escanear(livro: str) -> Dict[str, Any]:
    itens = itens_do_livro(livro)
    lacunas = []
    resumo: Dict[str, int] = {}
    for cat, nome, v in itens:
        c = cobertura(nome, v)
        resumo[c or "LACUNA"] = resumo.get(c or "LACUNA", 0) + 1
        if c is None:
            lacunas.append({"categoria": cat, "nome": nome, "descricao": v.get("descricao") or "",
                            "efeitos": list((v.get("efeitos") or {}).keys())})
    return {"livro": livro, "total": len(itens), "resumo": resumo, "lacunas": lacunas}
