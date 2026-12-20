from fastapi import APIRouter
from typing import Dict, Optional
from src.models import Magia
from src.dados_racas import DADOS_RACAS
from src.dados_classes import DADOS_CLASSES
from src.dados_itens import DADOS_ITENS
from src.dados_origens import DADOS_ORIGENS
from src.dados_pericias import DADOS_PERICIAS
from src.dados_habilidades import HABILIDADES_GERAIS
from src.dados_habilidades_classe import DADOS_HABILIDADES_CLASSE
from src.dados_magias import DADOS_MAGIAS
from src.dados_deuses import DADOS_DEUSES
from src.dados_poderes_concedidos import DADOS_PODERES_CONCEDIDOS
from src.dados_habilidades_raciais import DADOS_HABILIDADES_RACIAIS
from src.dados_poderes_tormenta import DADOS_PODERES_TORMENTA
from src.dados_equipamentos import DADOS_ARMAS, DADOS_ARMADURAS, DADOS_GERAIS
from src.dados_suplementos import (
    FONTE_LIVRO_BASICO,
    SUPLEMENTOS_CATALOGO,
    enriquecer_catalogo_com_fonte,
    inferir_fonte,
)

router = APIRouter(tags=["Dados"])


@router.get("/dados/suplementos", tags=["Dados Estáticos"])
def listar_suplementos():
    """Catálogo oficial de livros e suplementos suportados."""
    return SUPLEMENTOS_CATALOGO


def _filtrar_racas(incluir_suplementos: bool = False, fonte: Optional[str] = None) -> Dict:
    enriquecidas = enriquecer_catalogo_com_fonte(DADOS_RACAS, "raca")
    if fonte:
        return {k: v for k, v in enriquecidas.items() if v.get("fonte") == fonte}
    if incluir_suplementos:
        return enriquecidas
    return {k: v for k, v in enriquecidas.items() if v.get("fonte") == FONTE_LIVRO_BASICO}


@router.get("/racas")
def listar_nomes_racas(incluir_suplementos: bool = False, fonte: Optional[str] = None):
    return sorted(list(_filtrar_racas(incluir_suplementos=incluir_suplementos, fonte=fonte).keys()))

@router.get("/dados/racas", tags=["Dados Estáticos"])
def obter_detalhes_racas(incluir_suplementos: bool = False, fonte: Optional[str] = None):
    return _filtrar_racas(incluir_suplementos=incluir_suplementos, fonte=fonte)

@router.get("/classes")
def listar_nomes_classes():
    return sorted(list(DADOS_CLASSES.keys()))

@router.get("/dados/classes", tags=["Dados Estáticos"])
def obter_detalhes_classes():
    return enriquecer_catalogo_com_fonte(DADOS_CLASSES, "classe")

@router.get("/origens")
def listar_nomes_origens():
    return sorted(list(DADOS_ORIGENS.keys()))

@router.get("/dados/origens", tags=["Dados Estáticos"])
def listar_detalhes_origens():
    return enriquecer_catalogo_com_fonte(DADOS_ORIGENS, "origem")

@router.get("/pericias")
def listar_nomes_pericias():
    return sorted(list(DADOS_PERICIAS.keys()))

@router.get("/dados/habilidades", tags=["Dados Estáticos"])
def listar_detalhes_habilidades():
    return enriquecer_catalogo_com_fonte(HABILIDADES_GERAIS, "habilidade")

@router.get("/dados/habilidades-classe", tags=["Dados Estáticos"])
def listar_habilidades_classe():
    return enriquecer_catalogo_com_fonte(DADOS_HABILIDADES_CLASSE, "habilidade_classe")

@router.get("/dados/magias", response_model=Dict[str, Magia], tags=["Dados Estáticos"])
def get_magias():
    return DADOS_MAGIAS

@router.get("/dados/itens", tags=["Dados Estáticos"])
def listar_itens():
    return DADOS_ITENS

@router.get("/deuses")
def listar_nomes_deuses():
    from src.dados_deuses_menores import DADOS_DEUSES_MENORES
    return sorted(list(DADOS_DEUSES.keys()) + list(DADOS_DEUSES_MENORES.keys()))

@router.get("/dados/deuses", tags=["Dados Estáticos"])
def obter_detalhes_deuses():
    from src.dados_deuses_menores import DADOS_DEUSES_MENORES
    menores = {k: {**v, "eh_deus_menor": True} for k, v in DADOS_DEUSES_MENORES.items()}
    return enriquecer_catalogo_com_fonte({**DADOS_DEUSES, **menores}, "deus")

@router.get("/dados/poderes-concedidos", tags=["Dados Estáticos"])
def listar_poderes_concedidos():
    from src.dados_deuses_menores import DADOS_PODERES_CONCEDIDOS_MENORES
    return enriquecer_catalogo_com_fonte({**DADOS_PODERES_CONCEDIDOS, **DADOS_PODERES_CONCEDIDOS_MENORES}, "poder_concedido")

@router.get("/poderes")
def listar_poderes_categorizados():
    lista_poderes = []
    nomes_adicionados = set()

    for chave, dados in HABILIDADES_GERAIS.items():
        tipo = dados.get("tipo", "")
        if "Poder" in tipo:
            categoria = "Geral"
            if "Combate" in tipo:
                categoria = "Combate"
            elif "Destino" in tipo:
                categoria = "Destino"
            elif "Magia" in tipo:
                categoria = "Magia"
            elif "Tormenta" in tipo:
                categoria = "Tormenta"
            elif "Raça" in tipo:
                categoria = "Raça"
            elif "Grupo" in tipo:
                categoria = "Grupo"
            lista_poderes.append({
                "nome": dados["nome"],
                "categoria": categoria,
                "descricao": dados.get("descricao", ""),
                "requisitos": dados.get("requisitos", []),
                "is_general": True,
                "fonte": inferir_fonte("habilidade", chave, dados),
            })
            nomes_adicionados.add(dados["nome"])

    for nome, dados in DADOS_PODERES_CONCEDIDOS.items():
        if dados["nome"] not in nomes_adicionados:
            lista_poderes.append({
                "nome": dados["nome"],
                "categoria": "Poder Concedido",
                "descricao": dados.get("descricao", ""),
                "requisitos": [],
                "is_general": False,
                "fonte": inferir_fonte("poder_concedido", nome, dados),
            })
            nomes_adicionados.add(dados["nome"])

    for nome, dados in DADOS_PODERES_TORMENTA.items():
        if dados["nome"] not in nomes_adicionados:
            lista_poderes.append({
                "nome": dados["nome"],
                "categoria": "Tormenta",
                "descricao": dados.get("descricao", ""),
                "requisitos": dados.get("requisitos", []),
                "is_general": True,
                "fonte": inferir_fonte("poder_tormenta", nome, dados),
            })
            nomes_adicionados.add(dados["nome"])

    for raca_nome, raca_dados in DADOS_RACAS.items():
        if raca_nome == "Osteon":
            continue
        fonte_raca = inferir_fonte("raca", raca_nome, raca_dados)
        habilidades_keys = raca_dados.get("habilidades", [])
        for hab_key in habilidades_keys:
            dados = DADOS_HABILIDADES_RACIAIS.get(hab_key) or HABILIDADES_GERAIS.get(hab_key)
            if dados:
                nome_hab = dados["nome"]
                lista_poderes.append({
                    "nome": nome_hab,
                    "categoria": f"Raça: {raca_nome}",
                    "descricao": dados.get("descricao", ""),
                    "requisitos": [],
                    "is_general": False,
                    "fonte": fonte_raca,
                })
    return sorted(lista_poderes, key=lambda x: x["nome"])

@router.get("/dados/habilidades-raciais", tags=["Dados Estáticos"])
def get_dados_habilidades_raciais():
    resposta = {}
    for chave, dados in DADOS_HABILIDADES_RACIAIS.items():
        item = dados.copy()
        item["id"] = chave
        resposta[chave] = item
    return resposta

@router.get("/dados/progressao-circulos", tags=["Dados Estáticos"])
def get_progressao_circulos():
    """Tabela oficial de círculos de magia por classe/nível (T20)."""
    from src.dados_progressao_magias import PROGRESSAO_CIRCULOS_POR_CLASSE
    return PROGRESSAO_CIRCULOS_POR_CLASSE


@router.get("/dados/escolhas", tags=["Dados Estáticos"])
def get_dados_escolhas():
    """Catálogo único de opções de escolha (fonte de verdade p/ frontend)."""
    from src.dados_escolhas import montar_catalogo_escolhas
    return montar_catalogo_escolhas()


@router.get("/dados/equipamentos", tags=["Dados Estáticos"])
async def get_equipamentos():
    """Catálogo de armas (T3-3), armaduras/escudos (T3-5), itens gerais, melhorias (T3-8), materiais (T3-9) e dinheiro inicial (T3-1)."""
    from src.dados_equipamentos import (
        DADOS_MATERIAIS_ESPECIAIS,
        DADOS_MELHORIAS,
        DINHEIRO_INICIAL_POR_NIVEL,
        PRECO_MELHORIAS,
    )
    from src.dados_equipamentos_herois import DADOS_ITENS_MAGICOS_HEROIS
    from src.dados_equipamentos_deuses import DADOS_ITENS_LITURGICOS_DEUSES
    from src.dados_recompensas import (
        ARTEFATOS,
        ENCANTOS_ARMADURAS_ESCUDOS,
        ENCANTOS_ARMAS,
        PRECO_ENCANTOS,
    )
    from src.dados_itens_magicos_herois import (
        DADOS_ENCANTOS_ACESSORIOS_HEROIS,
        DADOS_ENCANTOS_ARMADURAS_HEROIS,
        DADOS_ENCANTOS_ARMAS_HEROIS,
        DADOS_ENCANTOS_ESOTERICOS_HEROIS,
    )

    def _norm_encantos(base_dict: dict, herois_dict: dict, categoria: str) -> dict:
        out = {}
        for k, v in (base_dict or {}).items():
            out[k] = {
                "nome": k,
                "categoria": categoria,
                "conta_como": int(v.get("conta_como", 1) or 1),
                "prerequisito": v.get("prerequisito"),
                "incompativel": v.get("incompativel"),
                "apenas_escudo": bool(v.get("apenas_escudo", False)),
                "efeito": v.get("efeito") or "",
                "descricao": v.get("descricao") or "",
                "fonte": v.get("fonte") or "T20 JdA",
            }
        # Regras conhecidas de pré-requisitos / incompatibilidades nos encantos do Heróis de Arton
        _PREREQ_HEROIS = {
            "Cronal": "Formidável",
            "Manáfaga": "Formidável",
            "Reflexiva": "Cristalina",
            "Sepulcral": "Tumular",
            "Anulador": "Abascanto",
            "Estígio": "Abençoado",
            "Implacável": "Outro encanto",
            "Majestoso": "Outro encanto",
            "Pulverizante": "Outro encanto",
        }
        _INCOMP_HEROIS = {
            "Khalmyrita": "Nímbico",
            "Nímbico": "Khalmyrita",
            "Pulverizante": "Contido",
            "Contido": "Pulverizante",
        }
        for k, v in (herois_dict or {}).items():
            if k in out:
                continue
            desc = v.get("descricao") or ""
            out[k] = {
                "nome": k,
                "categoria": categoria,
                "conta_como": int(v.get("conta_como", 1) or 1),
                "prerequisito": v.get("prerequisito") or _PREREQ_HEROIS.get(k),
                "incompativel": v.get("incompativel") or _INCOMP_HEROIS.get(k),
                "apenas_escudo": bool(v.get("apenas_escudo", False)),
                "efeito": v.get("efeito") or (desc.split(".")[0] if desc else ""),
                "descricao": desc,
                "fonte": v.get("fonte") or "Heróis de Arton",
            }
        return out

    encantos_unificados = {
        "armas": _norm_encantos(ENCANTOS_ARMAS, DADOS_ENCANTOS_ARMAS_HEROIS, "Arma"),
        "armaduras_escudos": _norm_encantos(ENCANTOS_ARMADURAS_ESCUDOS, DADOS_ENCANTOS_ARMADURAS_HEROIS, "Armadura/Escudo"),
        "esotericos": _norm_encantos({}, DADOS_ENCANTOS_ESOTERICOS_HEROIS, "Esotérico"),
        "acessorios": _norm_encantos({}, DADOS_ENCANTOS_ACESSORIOS_HEROIS, "Acessório"),
    }

    def _norm_melhorias(raw: dict) -> dict:
        out = {}
        for k, v in (raw or {}).items():
            d = dict(v)
            cats = list(d.get("categorias") or [])
            if not cats:
                ap_em = d.get("aplica_em")
                ap_a = str(d.get("aplica_a") or "")
                if isinstance(ap_em, list):
                    cats = list(ap_em)
                elif ap_a:
                    low = ap_a.lower()
                    if "qualquer" in low:
                        cats = ["Arma", "Armadura", "Escudo", "Esotérico", "Ferramenta", "Vestuário"]
                    else:
                        if "arma" in low and not low.startswith("armadura"):
                            cats.append("Arma")
                        if "armadura" in low:
                            cats.append("Armadura")
                        if "escudo" in low:
                            cats.append("Escudo")
                        if "esotérico" in low or "esoterico" in low:
                            cats.append("Esotérico")
                        if "ferramenta" in low:
                            cats.append("Ferramenta")
                        if "vestuário" in low or "vestuario" in low:
                            cats.append("Vestuário")
            reqs = list(d.get("requisitos") or [])
            if not reqs and d.get("requisito"):
                reqs = [str(d["requisito"])]
            elif not reqs:
                ef_low = str(d.get("efeito") or "").lower()
                if "pré-requisito: inscrito" in ef_low:
                    reqs = ["Inscrito"]
                elif "pré-requisito: canalizador" in ef_low:
                    reqs = ["Canalizador"]
            d["categorias"] = cats
            d["requisitos"] = reqs
            d.setdefault("fonte", "T20 JdA")
            out[k] = d
        return out

    def _norm_materiais(mats: dict) -> dict:
        key_map = {
            "arma": "Arma",
            "armadura_leve": "Armadura Leve",
            "armadura_pesada": "Armadura Pesada",
            "escudo": "Escudo",
            "esoterico": "Esotérico",
        }
        out = {}
        for nome, info in (mats or {}).items():
            d = dict(info) if isinstance(info, dict) else {}
            precos = d.get("precos")
            if isinstance(precos, dict):
                precos_norm = dict(precos)
                for lk, tk in key_map.items():
                    if lk in precos_norm and tk not in precos_norm:
                        precos_norm[tk] = precos_norm[lk]
                d["precos"] = precos_norm
            out[nome] = d
        return out

    return {
        "armas": DADOS_ARMAS,
        "armaduras": DADOS_ARMADURAS,
        "gerais": DADOS_GERAIS,
        "itens_magicos_herois": DADOS_ITENS_MAGICOS_HEROIS,
        "itens_liturgicos_deuses": DADOS_ITENS_LITURGICOS_DEUSES,
        "artefatos": ARTEFATOS,
        "melhorias": _norm_melhorias(DADOS_MELHORIAS),
        "materiais_especiais": _norm_materiais(DADOS_MATERIAIS_ESPECIAIS),
        "preco_melhorias": PRECO_MELHORIAS,
        "encantos": encantos_unificados,
        "preco_encantos": PRECO_ENCANTOS,
        "dinheiro_inicial": DINHEIRO_INICIAL_POR_NIVEL,
    }


@router.get("/dados/artefatos", tags=["Dados Estáticos"])
def get_dados_artefatos():
    """Catálogo oficial de Artefatos (T20 JdA, Ameaças, Deuses e Heróis de Arton — 20 artefatos)."""
    from src.dados_recompensas import ARTEFATOS
    return {
        "total": len(ARTEFATOS),
        "artefatos": ARTEFATOS,
    }


@router.get("/dados/regras-opcionais", tags=["Dados Estáticos"])
def get_regras_opcionais():
    """Catálogo oficial de Regras Opcionais (Heróis de Arton, Cap. 4)."""
    from src.dados_regras_opcionais_herois import obter_catalogo_regras_opcionais
    return obter_catalogo_regras_opcionais()


@router.get("/dados/capangas-veiculos-bases", tags=["Dados Estáticos"])
def get_capangas_veiculos_bases():
    """Catálogo oficial de Capangas, Veículos e Bases (Heróis de Arton v1.1, pp. 240–244)."""
    from src.dados_capangas_veiculos_bases_herois import obter_catalogo_capangas_veiculos_bases
    return obter_catalogo_capangas_veiculos_bases()


@router.get("/dados/duende/sonhos-malucos", tags=["Dados Estáticos"])
def rolar_duende_sonhos_malucos(seed: Optional[int] = None):
    """Gera um Duende aleatório oficial (1d3, 1d4, 2d6, 3d12 + 2 PM — Heróis de Arton, p. 9)."""
    from src.regras.duende import gerar_duende_aleatorio
    return gerar_duende_aleatorio(seed=seed)


@router.get("/dados/treinador", tags=["Dados Estáticos"])
def get_dados_treinador():
    """Catálogo oficial da classe Treinador: habilidades, mascotes, tipos e truques do Melhor Amigo."""
    from src.dados_treinador_herois import obter_catalogo_treinador
    return obter_catalogo_treinador()


@router.get("/dados/distincoes", tags=["Dados Estáticos"])
def get_dados_distincoes():
    """Catálogo oficial das 59 Distinções — Heróis de Arton (36) + Deuses de Arton (23)."""
    from src.dados_distincoes_herois import (
        DADOS_DISTINCOES_HEROIS,
        REGRAS_DISTINCOES_GERAIS,
    )
    from src.dados_distincoes_deuses import DADOS_DISTINCOES_DEUSES
    return {
        "regras": REGRAS_DISTINCOES_GERAIS,
        "distincoes": {**DADOS_DISTINCOES_HEROIS, **DADOS_DISTINCOES_DEUSES},
    }


@router.get("/dados/itens-magicos-herois", tags=["Dados Estáticos"])
def get_itens_magicos_herois():
    """Encantos, Itens Mágicos Específicos, Artefatos, Itens Inteligentes e Amaldiçoados — Heróis de Arton (Cap. 3)."""
    from src.dados_equipamentos_herois import DADOS_ITENS_MAGICOS_HEROIS
    from src.dados_recompensas import ARTEFATOS
    from src.dados_itens_magicos_herois import (
        DADOS_ENCANTOS_ACESSORIOS_HEROIS,
        DADOS_ENCANTOS_ARMADURAS_HEROIS,
        DADOS_ENCANTOS_ARMAS_HEROIS,
        DADOS_ENCANTOS_ESOTERICOS_HEROIS,
        REGRAS_ITENS_AMALDICOADOS_HEROIS,
        REGRAS_ITENS_INTELIGENTES_HEROIS,
    )
    return {
        "encantos": {
            "armas": DADOS_ENCANTOS_ARMAS_HEROIS,
            "armaduras_escudos": DADOS_ENCANTOS_ARMADURAS_HEROIS,
            "esotericos": DADOS_ENCANTOS_ESOTERICOS_HEROIS,
            "acessorios": DADOS_ENCANTOS_ACESSORIOS_HEROIS,
        },
        "itens_especificos": DADOS_ITENS_MAGICOS_HEROIS,
        "artefatos": {k: v for k, v in ARTEFATOS.items() if v.get("fonte") == "Heróis de Arton"},
        "itens_inteligentes": REGRAS_ITENS_INTELIGENTES_HEROIS,
        "itens_amaldicoados": REGRAS_ITENS_AMALDICOADOS_HEROIS,
    }


@router.get("/dados/deuses-menores", tags=["Dados Estáticos"])
def get_deuses_menores():
    """Catálogo oficial dos 60 Deuses Menores e seus Poderes Concedidos (Guia de Deuses Menores)."""
    from src.dados_deuses_menores import (
        DADOS_DEUSES_MENORES,
        DADOS_PODERES_CONCEDIDOS_MENORES,
        FONTE_DEUSES_MENORES,
    )
    return {
        "fonte": FONTE_DEUSES_MENORES,
        "deuses": DADOS_DEUSES_MENORES,
        "poderes": DADOS_PODERES_CONCEDIDOS_MENORES,
    }


@router.get("/dados/parceiros", tags=["Dados Estáticos"])
def get_dados_parceiros(categoria: Optional[str] = None, tipo: Optional[str] = None):
    """Catálogo oficial de Parceiros e Familiares do Bestiário de Arton (Tabela A-2)."""
    from src.dados_conteudo_bestiario import (
        DADOS_PARCEIROS_BESTIARIO,
        FAMILIARES_BESTIARIO_NOMES,
        FONTE_BESTIARIO,
    )

    itens = list(DADOS_PARCEIROS_BESTIARIO)
    if categoria:
        cat_low = categoria.strip().lower()
        itens = [
            p for p in itens
            if cat_low in (p.get("categoria") or "").lower()
            or cat_low in (p.get("tipo") or "").lower()
        ]
    if tipo:
        tipo_low = tipo.strip().lower()
        itens = [
            p for p in itens
            if tipo_low in (p.get("tipo") or "").lower()
            or (tipo_low == "familiar" and bool(p.get("familiar")))
        ]
    return {
        "fonte": FONTE_BESTIARIO,
        "total": len(itens),
        "parceiros": itens,
        "familiares": FAMILIARES_BESTIARIO_NOMES,
    }


@router.get("/dados/familiares", tags=["Dados Estáticos"])
def get_dados_familiares():
    """Catálogo oficial de 26 Familiares Arcanos (T20 JdA: 10, Ameaças: 10, Bestiário: 6)."""
    from src.dados_familiares import FAMILIARES_ARCANOS
    return {
        "total": len(FAMILIARES_ARCANOS),
        "familiares": FAMILIARES_ARCANOS,
    }


@router.get("/dados/parceiros-ameacas", tags=["Dados Estáticos"])
def get_dados_parceiros_ameacas():
    """Mascotes, Dragão Jovem Montaria, Poderes de Montaria e Treinamento Selvagem (Ameaças de Arton v1.0)."""
    from src.dados_ameacas_extras import (
        DADOS_PARCEIROS_AMEACAS,
        DADOS_PODERES_MONTARIA_AMEACAS,
        FONTE_AMEACAS,
        REGRA_TREINANDO_MONTARIAS_SELVAGENS,
    )
    return {
        "fonte": FONTE_AMEACAS,
        "total": len(DADOS_PARCEIROS_AMEACAS),
        "parceiros": DADOS_PARCEIROS_AMEACAS,
        "poderes_montaria": DADOS_PODERES_MONTARIA_AMEACAS,
        "regra_treinamento": REGRA_TREINANDO_MONTARIAS_SELVAGENS,
    }


@router.get("/dados/golem-desperto", tags=["Dados Estáticos"])
def get_dados_golem_desperto():
    """Catálogo oficial do Golem Desperto: 9 Chassis (incl. Mashin), 4 Fontes de Energia e 3 Tamanhos."""
    from src.dados_golem_desperto import obter_catalogo_golem_desperto
    return obter_catalogo_golem_desperto()


@router.get("/dados/suraggel-variantes", tags=["Dados Estáticos"])
def get_dados_suraggel_variantes():
    """Catálogo oficial das 22 Heranças Planares de Suraggel (Deuses de Arton 1.1, pp. 32, 36–37)."""
    from src.dados_suraggel_variantes import obter_catalogo_suraggel_variantes
    return obter_catalogo_suraggel_variantes()
