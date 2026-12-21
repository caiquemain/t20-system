from fastapi import APIRouter, HTTPException, Request, status
from pymongo import ReturnDocument
from bson import ObjectId
from typing import List
from src.models import Personagem
from src.regras import atualizar_ficha
from src.dados_variantes_herois import validar_multiclasse_variante
from src.dependencies import get_db

router = APIRouter(prefix="/personagens", tags=["Personagens"])


def _validar_multiclasse(personagem: Personagem) -> None:
    if len(personagem.classes or []) > 1:
        check = validar_multiclasse_variante([c.nome for c in personagem.classes])
        if not check.get("valido", True):
            raise HTTPException(status_code=400, detail=check.get("motivo", "Multiclasse inválida"))


@router.post("/calcular", response_model=Personagem)
async def calcular_personagem_stateless(personagem: Personagem):
    """Recalcula a ficha inteira no motor de regras sem precisar de banco de dados (modo localStorage)."""
    _validar_multiclasse(personagem)
    return atualizar_ficha(personagem)


@router.post("/ativar-stateless")
async def ativar_habilidade_stateless(payload: dict):
    """Executa uma habilidade ativável sem banco de dados, retornando resultado + ficha recalculada."""
    from src.regras.ativaveis import ativar_habilidade
    raw_p = payload.get("personagem")
    if not isinstance(raw_p, dict):
        raise HTTPException(status_code=400, detail="Campo 'personagem' obrigatório")
    ficha = atualizar_ficha(Personagem.model_validate(raw_p))
    nome = str(payload.get("nome") or "").strip()
    pm_extra = int(payload.get("pm_extra") or 0)
    res = ativar_habilidade(ficha, nome, pm_extra=pm_extra)
    if not res.get("sucesso"):
        raise HTTPException(status_code=400, detail=res.get("erro", "Falha ao ativar habilidade"))
    pm_apos = ficha.status.pm.atual
    ficha = atualizar_ficha(ficha)
    ficha.status.pm.atual = min(pm_apos, ficha.status.pm.maximo)
    return {"resultado": res, "personagem": ficha}


@router.post("/", response_model=Personagem, status_code=status.HTTP_201_CREATED)
async def criar_personagem(personagem: Personagem, request: Request):
    db = get_db(request)
    _validar_multiclasse(personagem)
    personagem_calculado = atualizar_ficha(personagem)
    personagem_dict = personagem_calculado.model_dump(by_alias=True, mode='json', exclude={"id"})
    novo_personagem = await db["personagens"].insert_one(personagem_dict)
    criado = await db["personagens"].find_one({"_id": novo_personagem.inserted_id})
    return criado

@router.get("/", response_model=List[Personagem])
async def listar_personagens(request: Request):
    db = get_db(request)
    return await db["personagens"].find().to_list(100)

@router.get("/{personagem_id}", response_model=Personagem)
async def obter_personagem(personagem_id: str, request: Request):
    db = get_db(request)
    try:
        query_id = ObjectId(personagem_id)
    except:
        query_id = personagem_id
    personagem = await db["personagens"].find_one({"_id": query_id})
    if personagem is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    personagem_obj = Personagem.model_validate(personagem)
    return atualizar_ficha(personagem_obj)

@router.put("/{personagem_id}", response_model=Personagem)
async def atualizar_personagem(personagem_id: str, personagem: Personagem, request: Request):
    db = get_db(request)
    _validar_multiclasse(personagem)
    personagem_calculado = atualizar_ficha(personagem)
    personagem_dict = personagem_calculado.model_dump(by_alias=True, mode='json', exclude={"id"})
    try:
        query_id = ObjectId(personagem_id)
    except:
        query_id = personagem_id
    
    result = await db["personagens"].find_one_and_update(
        {"_id": query_id}, 
        {"$set": personagem_dict}, 
        return_document=ReturnDocument.AFTER
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    return result

@router.delete("/{personagem_id}", status_code=204)
async def deletar_personagem(personagem_id: str, request: Request):
    db = get_db(request)
    try:
        query_id = ObjectId(personagem_id)
    except:
        query_id = personagem_id
    resultado = await db["personagens"].delete_one({"_id": query_id})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    return None


@router.get("/{personagem_id}/ativaveis")
async def listar_ativaveis_personagem(personagem_id: str, request: Request):
    """Lista todas as habilidades ativáveis do personagem com custo PM, ação, duração e disponibilidade."""
    from src.regras.ativaveis import listar_habilidades_ativaveis
    db = get_db(request)
    try:
        query_id = ObjectId(personagem_id)
    except Exception:
        query_id = personagem_id
    doc = await db["personagens"].find_one({"_id": query_id})
    if doc is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    ficha = atualizar_ficha(Personagem.model_validate(doc))
    return {"personagem_id": personagem_id, "ativaveis": listar_habilidades_ativaveis(ficha)}


@router.post("/{personagem_id}/ativar")
async def executar_habilidade_personagem(personagem_id: str, payload: dict, request: Request):
    """Executa uma habilidade ativável no motor (desconta PM e aplica buff temporário quando aplicável)."""
    from src.regras.ativaveis import ativar_habilidade
    db = get_db(request)
    try:
        query_id = ObjectId(personagem_id)
    except Exception:
        query_id = personagem_id
    doc = await db["personagens"].find_one({"_id": query_id})
    if doc is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    ficha = atualizar_ficha(Personagem.model_validate(doc))
    nome = str(payload.get("nome") or "").strip()
    pm_extra = int(payload.get("pm_extra") or 0)
    res = ativar_habilidade(ficha, nome, pm_extra=pm_extra)
    if not res.get("sucesso"):
        raise HTTPException(status_code=400, detail=res.get("erro", "Falha ao ativar habilidade"))
    pm_apos = ficha.status.pm.atual
    ficha = atualizar_ficha(ficha)
    ficha.status.pm.atual = min(pm_apos, ficha.status.pm.maximo)
    ficha_dict = ficha.model_dump(by_alias=True, mode="json", exclude={"id"})
    await db["personagens"].find_one_and_update(
        {"_id": query_id},
        {"$set": ficha_dict},
        return_document=ReturnDocument.AFTER,
    )
    return {"resultado": res, "personagem": ficha}