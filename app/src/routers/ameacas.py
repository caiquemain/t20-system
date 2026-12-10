import json
import uuid
from pathlib import Path
from fastapi import APIRouter, Body, HTTPException, Query, Request, status
from pymongo import ReturnDocument
from bson import ObjectId
from typing import Any, Dict, List, Optional
from src.models import Ameaca
from src.dependencies import get_db
from src.dados_criacao_ameacas import gerar_ameaca_manual, obter_tabelas_construtor

router = APIRouter(prefix="/ameacas", tags=["Ameaças"])

_SEED_PATH = Path(__file__).resolve().parent.parent / "data" / "bestiario_seed.json"


def carregar_seed_bestiario() -> List[dict]:
    if not _SEED_PATH.exists():
        return []
    return json.loads(_SEED_PATH.read_text(encoding="utf-8"))


_LIVROS_OFICIAIS_BESTIARIO = ("Ameaças de Arton", "Bestiário de Arton")


def _chave_ameaca(doc: Dict[str, Any]) -> tuple[str, str]:
    nome = str(doc.get("nome") or "").strip()
    fonte = doc.get("fonte")
    livro = str(fonte.get("livro") or "").strip() if isinstance(fonte, dict) else ""
    return (nome, livro)


async def garantir_seed_bestiario(db) -> int:
    """Sincroniza de forma idempotente a collection `ameacas` por `(nome, fonte.livro)`."""
    docs = carregar_seed_bestiario()
    if not docs:
        return 0
    col = db["ameacas"]
    if hasattr(col, "find"):
        existing_docs = await col.find({}, {"nome": 1, "fonte": 1}).to_list(None)
    else:
        existing_docs = list(getattr(col, "docs", []))

    chaves_existentes = {_chave_ameaca(d) for d in existing_docs}
    faltantes: List[dict] = []
    for d in docs:
        chave = _chave_ameaca(d)
        if chave not in chaves_existentes:
            faltantes.append(d)
            chaves_existentes.add(chave)

    if not faltantes:
        return 0
    await col.insert_many(faltantes)
    print(f"🐉 Bestiário sincronizado com +{len(faltantes)} ameaças (total no seed: {len(docs)})!")
    return len(faltantes)


def _parse_id(ameaca_id: str):
    """Tenta converter para ObjectId; se falhar, usa string (fixtures de teste)."""
    try:
        return ObjectId(ameaca_id)
    except Exception:
        return ameaca_id


@router.get("/construtor/tabelas")
async def get_tabelas_construtor():
    """Tabelas oficiais do Manual de Criação de Ameaças (Ameaças de Arton, p. 378–390)."""
    return obter_tabelas_construtor()


@router.post("/construtor/gerar", response_model=Ameaca)
async def gerar_ameaca_construtor(payload: Dict[str, Any] = Body(...)):
    """Gera uma ficha de Ameaça balanceada seguindo as Tabelas 2-3 A/B/C oficiais."""
    extra_chef = {
        k: payload[k]
        for k in ("modelo_chefe", "fonte_poder", "emanacoes", "partes_modulares")
        if k in payload and payload[k] is not None
    }
    return gerar_ameaca_manual(
        nome=payload.get("nome", "Nova Ameaça"),
        nd=str(payload.get("nd", "1")),
        papel=payload.get("papel", "solo"),
        tipo=payload.get("tipo", "Monstro"),
        tamanho=payload.get("tamanho", "Médio"),
        res_forte=payload.get("res_forte", "fortitude"),
        res_media=payload.get("res_media", "reflexos"),
        res_fraca=payload.get("res_fraca", "vontade"),
        deslocamento=payload.get("deslocamento"),
        pontos_de_mana=payload.get("pontos_de_mana"),
        sentidos=payload.get("sentidos"),
        ataques=payload.get("ataques"),
        habilidades=payload.get("habilidades"),
        atributos=payload.get("atributos"),
        equipamento=payload.get("equipamento"),
        tesouro=payload.get("tesouro", "Padrão"),
        ajustes=payload.get("ajustes"),
        **extra_chef,
    )


@router.post("/", response_model=Ameaca, status_code=status.HTTP_201_CREATED)
async def criar_ameaca(ameaca: Ameaca, request: Request):
    db = get_db(request)
    ameaca_dict = ameaca.model_dump(by_alias=True, mode="json", exclude={"id"})
    if db is None:
        ameaca_dict["_id"] = f"custom-{uuid.uuid4().hex[:10]}"
        return Ameaca.model_validate(ameaca_dict)
    nova = await db["ameacas"].insert_one(ameaca_dict)
    criada = await db["ameacas"].find_one({"_id": nova.inserted_id})
    return criada


@router.get("/", response_model=List[Ameaca])
async def listar_ameacas(
    request: Request,
    nd: Optional[str] = Query(None, description="Filtra por ND exato (ex: '3', '1/2', 'S+')"),
    tipo: Optional[str] = Query(None, description="Filtra por tipo (ex: 'Monstro', 'Morto-vivo')"),
    papel: Optional[str] = Query(None, description="solo | lacaio | especial"),
    livro: Optional[str] = Query(
        None,
        description="Filtra por livro em fonte.livro (ex: 'Ameaças de Arton', 'Bestiário de Arton', 'Customizada')",
    ),
    limite: int = Query(1000, ge=1, le=2000),
):
    if not isinstance(nd, str):
        nd = None
    if not isinstance(tipo, str):
        tipo = None
    if not isinstance(papel, str):
        papel = None
    if not isinstance(livro, str) or not livro.strip():
        livro = None
    else:
        livro = livro.strip()
    if not isinstance(limite, int):
        limite = 1000

    is_custom_filter = bool(livro and livro.lower() in {"customizada", "customizado", "custom"})

    db = get_db(request)
    if db is None:
        docs = carregar_seed_bestiario()
        out = []
        for idx, d in enumerate(docs):
            if nd is not None and str(d.get("nd")) != str(nd):
                continue
            if tipo is not None and d.get("tipo") != tipo:
                continue
            if papel is not None and d.get("papel") != papel:
                continue
            if livro is not None:
                doc_livro = (d.get("fonte") or {}).get("livro") if isinstance(d.get("fonte"), dict) else None
                if is_custom_filter:
                    if doc_livro in _LIVROS_OFICIAIS_BESTIARIO:
                        continue
                elif doc_livro != livro:
                    continue
            item = dict(d)
            item["_id"] = f"seed-{idx}"
            out.append(item)
            if len(out) >= limite:
                break
        return out

    filtro: dict = {}
    if nd is not None:
        filtro["nd"] = nd
    if tipo is not None:
        filtro["tipo"] = tipo
    if papel is not None:
        filtro["papel"] = papel
    if livro is not None:
        if is_custom_filter:
            filtro["$or"] = [
                {"fonte": None},
                {"fonte": {"$exists": False}},
                {"fonte.livro": None},
                {"fonte.livro": {"$exists": False}},
                {"fonte.livro": ""},
                {"fonte.livro": {"$nin": list(_LIVROS_OFICIAIS_BESTIARIO)}},
            ]
        else:
            filtro["fonte.livro"] = livro
    return await db["ameacas"].find(filtro).to_list(limite)


@router.get("/{ameaca_id}", response_model=Ameaca)
async def obter_ameaca(ameaca_id: str, request: Request):
    db = get_db(request)
    if db is None:
        docs = carregar_seed_bestiario()
        if ameaca_id.startswith("seed-"):
            try:
                idx = int(ameaca_id.split("-", 1)[1])
                if 0 <= idx < len(docs):
                    item = dict(docs[idx])
                    item["_id"] = ameaca_id
                    return Ameaca.model_validate(item)
            except ValueError:
                pass
        raise HTTPException(status_code=404, detail="Ameaça não encontrada")
    ameaca = await db["ameacas"].find_one({"_id": _parse_id(ameaca_id)})
    if ameaca is None:
        raise HTTPException(status_code=404, detail="Ameaça não encontrada")
    return Ameaca.model_validate(ameaca)


@router.put("/{ameaca_id}", response_model=Ameaca)
async def atualizar_ameaca(ameaca_id: str, ameaca: Ameaca, request: Request):
    db = get_db(request)
    ameaca_dict = ameaca.model_dump(by_alias=True, mode="json", exclude={"id"})
    result = await db["ameacas"].find_one_and_update(
        {"_id": _parse_id(ameaca_id)},
        {"$set": ameaca_dict},
        return_document=ReturnDocument.AFTER,
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Ameaça não encontrada")
    return result


@router.delete("/{ameaca_id}", status_code=204)
async def deletar_ameaca(ameaca_id: str, request: Request):
    db = get_db(request)
    resultado = await db["ameacas"].delete_one({"_id": _parse_id(ameaca_id)})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Ameaça não encontrada")
    return None
