"""Rotas de Backup e Restauração de Fichas (Local .json & Google Drive).

Funciona nos dois modos do T20 System:
- Stateless (`POST /backup/validar` valida e recalcula fichas sem MongoDB)
- MongoDB (`GET /backup/exportar` e `POST /backup/restaurar`)
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional, Tuple
from uuid import uuid4

from bson import ObjectId
from fastapi import APIRouter, Body, HTTPException, Request
from pydantic import BaseModel, Field

from src.dependencies import get_db
from src.models import Ameaca, Personagem
from src.regras import atualizar_ficha

router = APIRouter(prefix="/backup", tags=["Backup"])

FORMATO_BACKUP = "t20-system-backup"
SCHEMA_VERSION = 1
APP_VERSION = "v2.11.0"
LIVROS_OFICIAIS_SEED = ["Ameaças de Arton", "Bestiário de Arton"]


class OpcoesRestauracaoRequest(BaseModel):
    dados: Dict[str, Any] = Field(default_factory=dict)
    estrategia: Literal["mesclar_copia", "atualizar", "substituir"] = "mesclar_copia"
    incluir_personagens: bool = True
    incluir_historicos: bool = True
    incluir_ameacas: bool = True


def _serializar_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Converte ObjectId e datetime de um documento MongoDB para JSON seguro."""
    out: Dict[str, Any] = {}
    for k, v in doc.items():
        if isinstance(v, ObjectId):
            out[k] = str(v)
        elif isinstance(v, datetime):
            out[k] = v.isoformat()
        elif isinstance(v, dict):
            out[k] = _serializar_doc(v)
        elif isinstance(v, list):
            out[k] = [
                _serializar_doc(x)
                if isinstance(x, dict)
                else (str(x) if isinstance(x, ObjectId) else (x.isoformat() if isinstance(x, datetime) else x))
                for x in v
            ]
        else:
            out[k] = v
    return out


def _id_consulta_mongo(raw_id: Any) -> Any:
    """Converte string hexadecimal válida em ObjectId, mantendo string caso contrário."""
    if isinstance(raw_id, ObjectId):
        return raw_id
    if isinstance(raw_id, str) and ObjectId.is_valid(raw_id):
        try:
            return ObjectId(raw_id)
        except Exception:
            return raw_id
    return raw_id


def _recalcular_seguro(ficha: Personagem) -> Personagem:
    resultado = atualizar_ficha(ficha)
    return resultado if isinstance(resultado, Personagem) else ficha


def _normalizar_pacote(payload: Any) -> Tuple[str, Optional[str], List[Any], Dict[str, Any], List[Any], List[str]]:
    """Normaliza diferentes formatos de entrada em (tipo, exportado_em, personagens, historicos, ameacas, avisos)."""
    avisos: List[str] = []

    if isinstance(payload, list):
        avisos.append("Formato detectado: lista direta de fichas (sem histórico ou ameaças).")
        return "completo", None, payload, {}, [], avisos

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Arquivo de backup inválido: esperado um objeto ou lista JSON.")

    # Formato canônico T20BackupV1
    if payload.get("formato") == FORMATO_BACKUP or (
        isinstance(payload.get("dados"), dict)
        and any(k in payload["dados"] for k in ("personagens", "historicos", "ameacas_custom"))
    ):
        dados = payload.get("dados") if isinstance(payload.get("dados"), dict) else {}
        tipo = str(payload.get("tipo") or "completo")
        exportado_em = payload.get("exportado_em")
        personagens = dados.get("personagens") if isinstance(dados.get("personagens"), list) else []
        historicos = dados.get("historicos") if isinstance(dados.get("historicos"), dict) else {}
        ameacas = dados.get("ameacas_custom") if isinstance(dados.get("ameacas_custom"), list) else []
        return tipo, exportado_em, personagens, historicos, ameacas, avisos

    # Formato ficha individual explícito: { ficha, historico }
    if isinstance(payload.get("ficha"), dict):
        ficha_raw = payload["ficha"]
        hist_raw = payload.get("historico") if isinstance(payload.get("historico"), list) else []
        pid = str(ficha_raw.get("_id") or ficha_raw.get("id") or "import-0")
        historicos = {pid: hist_raw} if hist_raw else {}
        avisos.append("Formato detectado: ficha individual exportada.")
        return "ficha_individual", payload.get("exportado_em"), [ficha_raw], historicos, [], avisos

    # JSON cru de uma única ficha (ex.: GET /personagens/{id})
    if "cabecalho" in payload and isinstance(payload.get("cabecalho"), dict):
        avisos.append("Formato detectado: JSON cru de personagem único (compatibilidade retroativa).")
        return "ficha_individual", None, [payload], {}, [], avisos

    raise HTTPException(
        status_code=400,
        detail="Estrutura JSON não reconhecida como backup do T20 System nem como ficha de personagem.",
    )


def _validar_e_recalcular_dados(
    personagens_raw: List[Any],
    historicos_raw: Dict[str, Any],
    ameacas_raw: List[Any],
) -> Tuple[List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]], List[Dict[str, Any]], List[str], List[str]]:
    personagens_ok: List[Dict[str, Any]] = []
    historicos_ok: Dict[str, List[Dict[str, Any]]] = {}
    ameacas_ok: List[Dict[str, Any]] = []
    avisos: List[str] = []
    erros: List[str] = []

    for idx, p_raw in enumerate(personagens_raw):
        if not isinstance(p_raw, dict):
            erros.append(f"Personagem #{idx + 1}: entrada não é um objeto JSON válido.")
            continue
        nome_hint = ((p_raw.get("cabecalho") or {}).get("nome") if isinstance(p_raw.get("cabecalho"), dict) else None) or f"#{idx + 1}"
        original_id = p_raw.get("_id") or p_raw.get("id") or f"import-{idx}-{uuid4().hex[:8]}"
        original_id_str = str(original_id)

        try:
            limpo = dict(p_raw)
            if "_id" not in limpo and "id" in limpo:
                limpo["_id"] = str(limpo.pop("id"))
            elif "_id" in limpo and limpo["_id"] is not None:
                limpo["_id"] = str(limpo["_id"])

            modelo = Personagem.model_validate(limpo)
            recalculado = _recalcular_seguro(modelo)
            dumped = recalculado.model_dump(by_alias=True, mode="json")
            dumped["_id"] = original_id_str
            personagens_ok.append(dumped)
        except Exception as exc:
            erros.append(f"Personagem '{nome_hint}': falha na validação ({exc}).")

    for pid, evs in (historicos_raw or {}).items():
        if not isinstance(evs, list):
            avisos.append(f"Histórico de '{pid}' ignorado: formato inesperado (esperada lista).")
            continue
        lista_ok: List[Dict[str, Any]] = []
        for ev in evs:
            if isinstance(ev, dict):
                ev_copy = _serializar_doc(ev)
                ev_copy.setdefault("personagem_id", str(pid))
                lista_ok.append(ev_copy)
        if lista_ok:
            historicos_ok[str(pid)] = lista_ok

    for idx, a_raw in enumerate(ameacas_raw):
        if not isinstance(a_raw, dict):
            erros.append(f"Ameaça #{idx + 1}: entrada não é um objeto JSON válido.")
            continue
        nome_hint = a_raw.get("nome") or f"#{idx + 1}"
        original_id = a_raw.get("_id") or a_raw.get("id")
        try:
            limpo = dict(a_raw)
            raw_id_str = str(original_id) if original_id else f"custom-import-{idx}-{uuid4().hex[:8]}"
            limpo.pop("_id", None)
            limpo.pop("id", None)
            modelo_am = Ameaca.model_validate(limpo)
            dumped_am = modelo_am.model_dump(by_alias=True, mode="json")
            dumped_am["_id"] = raw_id_str
            fonte = dumped_am.get("fonte") if isinstance(dumped_am.get("fonte"), dict) else {}
            fonte["custom"] = True
            if not fonte.get("livro"):
                fonte["livro"] = "Customizada"
            dumped_am["fonte"] = fonte
            ameacas_ok.append(dumped_am)
        except Exception as exc:
            erros.append(f"Ameaça '{nome_hint}': falha na validação ({exc}).")

    return personagens_ok, historicos_ok, ameacas_ok, avisos, erros


@router.post("/validar")
async def validar_backup(payload: Any = Body(...)):
    """Valida e recalcula qualquer pacote de backup (.json) ou ficha crua (stateless e MongoDB)."""
    tipo, exportado_em, p_raw, h_raw, a_raw, avisos_norm = _normalizar_pacote(payload)
    personagens_ok, historicos_ok, ameacas_ok, avisos_val, erros = _validar_e_recalcular_dados(
        p_raw, h_raw, a_raw
    )
    avisos = avisos_norm + avisos_val

    return {
        "valido": len(personagens_ok) > 0 or len(ameacas_ok) > 0 or sum(len(v) for v in historicos_ok.values()) > 0,
        "formato": FORMATO_BACKUP,
        "schema_version": SCHEMA_VERSION,
        "tipo": tipo,
        "exportado_em": exportado_em,
        "resumo": {
            "personagens": len(personagens_ok),
            "historicos": sum(len(v) for v in historicos_ok.values()),
            "ameacas_custom": len(ameacas_ok),
        },
        "avisos": avisos,
        "erros": erros,
        "dados": {
            "personagens": personagens_ok,
            "historicos": historicos_ok,
            "ameacas_custom": ameacas_ok,
        },
    }


def _exigir_db(request: Request):
    db = get_db(request)
    if db is None:
        raise HTTPException(
            status_code=400,
            detail="Operação exclusiva do modo MongoDB. No modo stateless/localStorage, use o backup direto pelo navegador.",
        )
    return db


@router.get("/exportar")
async def exportar_backup_mongo(request: Request):
    """Exporta todos os personagens, históricos de level-up e ameaças customizadas do MongoDB."""
    db = _exigir_db(request)

    personagens_docs = await db["personagens"].find({}).to_list(1000)
    personagens = [_serializar_doc(d) for d in personagens_docs]

    historicos_docs = await db["historico"].find({}).to_list(5000)
    historicos: Dict[str, List[Dict[str, Any]]] = {}
    for h in historicos_docs:
        h_ser = _serializar_doc(h)
        pid = str(h_ser.get("personagem_id") or "")
        if not pid:
            continue
        historicos.setdefault(pid, []).append(h_ser)

    filtro_custom = {
        "$or": [
            {"fonte.custom": True},
            {"fonte.livro": {"$nin": LIVROS_OFICIAIS_SEED}},
        ]
    }
    ameacas_docs = await db["ameacas"].find(filtro_custom).to_list(2000)
    ameacas_custom = [_serializar_doc(a) for a in ameacas_docs]

    return {
        "formato": FORMATO_BACKUP,
        "schema_version": SCHEMA_VERSION,
        "tipo": "completo",
        "app_version": APP_VERSION,
        "exportado_em": datetime.now(timezone.utc).isoformat(),
        "dados": {
            "personagens": personagens,
            "historicos": historicos,
            "ameacas_custom": ameacas_custom,
        },
    }


@router.post("/restaurar")
async def restaurar_backup_mongo(payload: OpcoesRestauracaoRequest, request: Request):
    """Restaura um pacote validado no MongoDB usando mesclar_copia, atualizar ou substituir."""
    db = _exigir_db(request)

    dados = payload.dados or {}
    personagens_raw = dados.get("personagens") if isinstance(dados.get("personagens"), list) else []
    historicos_raw = dados.get("historicos") if isinstance(dados.get("historicos"), dict) else {}
    ameacas_raw = dados.get("ameacas_custom") if isinstance(dados.get("ameacas_custom"), list) else []

    personagens_ok, historicos_ok, ameacas_ok, avisos, erros = _validar_e_recalcular_dados(
        personagens_raw, historicos_raw, ameacas_raw
    )

    estrategia = payload.estrategia
    restaurados_p = 0
    restaurados_h = 0
    restaurados_a = 0
    mapa_ids_personagens: Dict[str, str] = {}

    if estrategia == "substituir":
        if payload.incluir_personagens:
            await db["personagens"].delete_many({})
        if payload.incluir_historicos:
            await db["historico"].delete_many({})
        if payload.incluir_ameacas:
            await db["ameacas"].delete_many({
                "$or": [
                    {"fonte.custom": True},
                    {"fonte.livro": {"$nin": LIVROS_OFICIAIS_SEED}},
                ]
            })

    # 1. Personagens
    if payload.incluir_personagens:
        for p_doc in personagens_ok:
            old_id = str(p_doc.get("_id") or "")
            doc_sem_id = {k: v for k, v in p_doc.items() if k != "_id"}

            if estrategia == "mesclar_copia":
                res = await db["personagens"].insert_one(doc_sem_id)
                new_id = str(res.inserted_id)
                if old_id:
                    mapa_ids_personagens[old_id] = new_id
                restaurados_p += 1
            elif estrategia == "atualizar":
                qid = _id_consulta_mongo(old_id) if old_id else None
                existente = await db["personagens"].find_one({"_id": qid}) if qid is not None else None
                if existente is not None:
                    await db["personagens"].update_one({"_id": qid}, {"$set": doc_sem_id})
                    mapa_ids_personagens[old_id] = str(existente["_id"])
                else:
                    if qid is not None and isinstance(qid, ObjectId):
                        doc_inserir = {"_id": qid, **doc_sem_id}
                        res = await db["personagens"].insert_one(doc_inserir)
                    else:
                        res = await db["personagens"].insert_one(doc_sem_id)
                    if old_id:
                        mapa_ids_personagens[old_id] = str(res.inserted_id)
                restaurados_p += 1
            else:  # substituir
                qid = _id_consulta_mongo(old_id) if old_id else None
                if qid is not None and isinstance(qid, ObjectId):
                    res = await db["personagens"].insert_one({"_id": qid, **doc_sem_id})
                else:
                    res = await db["personagens"].insert_one(doc_sem_id)
                if old_id:
                    mapa_ids_personagens[old_id] = str(res.inserted_id)
                restaurados_p += 1

    # 2. Históricos de Level-Up
    if payload.incluir_historicos:
        for old_pid, eventos in historicos_ok.items():
            target_pid = mapa_ids_personagens.get(old_pid, old_pid)
            if estrategia == "atualizar":
                await db["historico"].delete_many({"personagem_id": target_pid})
            for ev in eventos:
                ev_doc = {k: v for k, v in ev.items() if k not in ("_id", "id")}
                ev_doc["personagem_id"] = target_pid
                await db["historico"].insert_one(ev_doc)
                restaurados_h += 1

    # 3. Ameaças Customizadas (nunca remove ameaças oficiais do seed)
    if payload.incluir_ameacas:
        for a_doc in ameacas_ok:
            old_aid = str(a_doc.get("_id") or "")
            doc_sem_id = {k: v for k, v in a_doc.items() if k != "_id"}
            fonte = dict(doc_sem_id.get("fonte") or {})
            fonte["custom"] = True
            doc_sem_id["fonte"] = fonte

            if estrategia == "mesclar_copia":
                await db["ameacas"].insert_one(doc_sem_id)
                restaurados_a += 1
            elif estrategia == "atualizar":
                qid = _id_consulta_mongo(old_aid) if old_aid else None
                existente = await db["ameacas"].find_one({"_id": qid}) if qid is not None else None
                if existente is not None:
                    await db["ameacas"].update_one({"_id": qid}, {"$set": doc_sem_id})
                else:
                    if qid is not None and isinstance(qid, ObjectId):
                        await db["ameacas"].insert_one({"_id": qid, **doc_sem_id})
                    else:
                        await db["ameacas"].insert_one(doc_sem_id)
                restaurados_a += 1
            else:  # substituir
                qid = _id_consulta_mongo(old_aid) if old_aid else None
                if qid is not None and isinstance(qid, ObjectId):
                    await db["ameacas"].insert_one({"_id": qid, **doc_sem_id})
                else:
                    await db["ameacas"].insert_one(doc_sem_id)
                restaurados_a += 1

    return {
        "sucesso": True,
        "estrategia": estrategia,
        "restaurados": {
            "personagens": restaurados_p,
            "historicos": restaurados_h,
            "ameacas_custom": restaurados_a,
        },
        "avisos": avisos,
        "erros": erros,
    }
