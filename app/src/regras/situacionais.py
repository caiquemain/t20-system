# -*- coding: utf-8 -*-
"""Motor de Modificadores Situacionais (toggles) — Plano de Validação Total.

Critério do plano: *tudo que tem número na descrição precisa virar efeito
automático ou toggle/condição no motor de regras*.

Cada habilidade (poder geral, de classe, concedido, racial ou de origem) pode
declarar uma lista de **modificadores situacionais** — em ``efeitos["situacional"]``
ou no catálogo curado ``dados_situacionais.SITUACIONAIS`` (chaveado pelo nome).

Formato de uma entrada::

    {
        "id": "investida",                 # único dentro da habilidade
        "rotulo": "Investida montada",     # texto do toggle
        "mods": {"dano_dados": "2d8"},     # modificadores aplicados quando ON
        "custo_pm": 0,                     # opcional (frontend desconta ao ligar)
        "automatico": False,               # True = sempre aplicado (sem toggle)
        "rolagem": "3d6",                  # opcional: botão de rolagem
    }

Alvos suportados em ``mods`` (aplicados de verdade pelo motor):
``defesa``, ``deslocamento``, ``ataque``, ``ataque_cac``, ``ataque_dist``,
``dano``, ``dano_dados``, ``margem_ameaca``, ``multiplicador_critico``,
``pericias`` (dict nome→valor), ``pericias_todas``, ``resistencias``
(Fortitude/Reflexos/Vontade), ``rd``, ``cd_magias``.

Alvos *lembrete* (exibidos no toggle, sem pilha numérica própria na ficha):
``custo_pm_magias``, ``pv_temp``, ``pm_temp``, ``cd`` (CD de habilidade não
mágica), ``texto``.

O estado ON/OFF é persistido em ``ficha.condicoes_ativas`` com o prefixo
``sit:`` (mesmo mecanismo das condições raciais existentes), de modo que o
frontend só precisa alternar strings nessa lista.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, Iterable, List, Optional, Tuple

PREFIXO = "sit:"

ALVOS_APLICADOS = {
    "defesa", "deslocamento", "ataque", "ataque_cac", "ataque_dist", "dano",
    "dano_dados", "margem_ameaca", "multiplicador_critico", "pericias",
    "pericias_todas", "resistencias", "rd", "cd_magias", "pericia_atributo_opcao",
}
ALVOS_LEMBRETE = {"custo_pm_magias", "pv_temp", "pm_temp", "cd", "texto"}
RESISTENCIAS = ("Fortitude", "Reflexos", "Vontade")

SITUACIONAIS_EQUIPAMENTO: Dict[str, List[Dict[str, Any]]] = {
    "leque": [{
        "id": "vontade_car",
        "rotulo": "Abanar-se com Leque (1×/cena: Carisma em Vontade)",
        "mods": {"pericia_atributo_opcao": {"Vontade": "car"}},
    }],
}


# ─────────────────────────────────────────────────────────────────────────────
# Utilidades
# ─────────────────────────────────────────────────────────────────────────────
def _slug(txt: str) -> str:
    s = unicodedata.normalize("NFD", (txt or "").strip().lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def id_toggle(nome_habilidade: str, id_entrada: str) -> str:
    return f"{PREFIXO}{_slug(nome_habilidade)}:{_slug(str(id_entrada))}"


def _catalogo() -> Dict[str, List[Dict[str, Any]]]:
    from ..dados_situacionais import SITUACIONAIS
    return SITUACIONAIS


def entradas_da_habilidade(hab: Any) -> List[Dict[str, Any]]:
    """Entradas situacionais normalizadas de uma habilidade (dict ou Habilidade)."""
    if isinstance(hab, dict):
        nome = hab.get("nome") or ""
        ef = hab.get("efeitos") or {}
    else:
        nome = getattr(hab, "nome", "") or ""
        ef = getattr(hab, "efeitos", None) or {}
    brutas = ef.get("situacional") if isinstance(ef, dict) else None
    if not brutas:
        brutas = _catalogo().get(nome) or []
    saida: List[Dict[str, Any]] = []
    for i, e in enumerate(brutas):
        if not isinstance(e, dict):
            continue
        ent_id = e.get("id") or str(i + 1)
        saida.append({
            "id": id_toggle(nome, ent_id),
            "habilidade": nome,
            "rotulo": e.get("rotulo") or nome,
            "mods": dict(e.get("mods") or {}),
            "custo_pm": int(e.get("custo_pm") or 0),
            "automatico": bool(e.get("automatico")),
            "rolagem": e.get("rolagem") or None,
            "requer": e.get("requer") or None,
        })
    return saida


# ─────────────────────────────────────────────────────────────────────────────
# Requisitos automáticos (equipamento) — permitem "automatico": True seguro
# ─────────────────────────────────────────────────────────────────────────────
def _equipados(ficha) -> List[Dict[str, Any]]:
    from .inventario import catalogo_do_item
    out = []
    for it in (getattr(ficha.inventario, "equipamentos", None) or []):
        if not it.equipado:
            continue
        cat = catalogo_do_item(it.nome) or {}
        out.append({"nome": it.nome, **cat})
    return out


def requisito_atendido(ficha, requer: Optional[str]) -> bool:
    """Requisitos de equipamento avaliados automaticamente pelo motor."""
    if not requer:
        return True
    eq = _equipados(ficha)
    armas = [c for c in eq if c.get("_categoria") == "Arma"]
    tem_escudo = any(c.get("_categoria") == "Escudo" for c in eq)
    if requer == "armadura_pesada":
        return any(c.get("tipo_armadura") == "Pesada" for c in eq)
    if requer == "sem_armadura_pesada":
        return not any(c.get("tipo_armadura") == "Pesada" for c in eq)
    if requer == "escudo":
        return tem_escudo
    if requer == "uma_arma_outra_mao_livre":
        return len(armas) == 1 and not tem_escudo and armas[0].get("empunhadura") != "Duas Mãos"
    if requer == "duas_armas":
        return len(armas) >= 2
    return True


def _toggle_ligado(ficha, ent: Dict[str, Any], ativas: Iterable[str]) -> bool:
    if not requisito_atendido(ficha, ent.get("requer")):
        return False
    if ent["automatico"]:
        return True
    return ent["id"] in set(ativas)


# ─────────────────────────────────────────────────────────────────────────────
# API do motor
# ─────────────────────────────────────────────────────────────────────────────
def listar_situacionais(ficha) -> List[Dict[str, Any]]:
    """Todos os toggles disponíveis na ficha, com estado (ativo/requisito)."""
    ativas = list(getattr(ficha, "condicoes_ativas", None) or [])
    qtd_tormenta = sum(1 for h in ficha.habilidades if h.tipo and "Tormenta" in h.tipo)
    bonus_torm = 1 + max(0, qtd_tormenta - 1) // 2
    vistos = set()
    out: List[Dict[str, Any]] = []
    for hab in ficha.habilidades:
        for ent in entradas_da_habilidade(hab):
            if ent["id"] in vistos:
                continue
            vistos.add(ent["id"])
            ent = dict(ent)
            mods = dict(ent["mods"])
            if mods.pop("_escala_tormenta", False):
                for k, v in list(mods.items()):
                    if isinstance(v, int) and v > 0:
                        mods[k] = v + max(0, bonus_torm - 1)
                    elif k == "pericias" and isinstance(v, dict):
                        mods[k] = {pk: pv + max(0, bonus_torm - 1) for pk, pv in v.items()}
            escala_attr = mods.pop("_escala_attr", None)
            if isinstance(escala_attr, dict):
                from .inventario import mod_atributo
                nivel_tot = int(getattr(getattr(ficha, "cabecalho", None), "nivel_total", 1) or 1)
                for alvo_ea, cfg_ea in escala_attr.items():
                    if not isinstance(cfg_ea, dict):
                        continue
                    val_ea = mod_atributo(ficha, str(cfg_ea.get("attr") or ""))
                    if cfg_ea.get("limite_nivel"):
                        val_ea = min(val_ea, nivel_tot)
                    if "min" in cfg_ea and cfg_ea["min"] is not None:
                        val_ea = max(int(cfg_ea["min"]), val_ea)
                    if alvo_ea == "_all":
                        for k_m, v_m in list(mods.items()):
                            if k_m.startswith("_"):
                                continue
                            if isinstance(v_m, int):
                                mods[k_m] = val_ea
                            elif k_m == "pericias" and isinstance(v_m, dict):
                                mods[k_m] = {pk: val_ea for pk in v_m}
                    else:
                        mods[alvo_ea] = val_ea
            ent["mods"] = mods
            ent["requisito_ok"] = requisito_atendido(ficha, ent.get("requer"))
            ent["ativo"] = _toggle_ligado(ficha, ent, ativas)
            out.append(ent)
    for it in (getattr(ficha.inventario, "equipamentos", None) or []):
        if not it.equipado:
            continue
        itens_eq = SITUACIONAIS_EQUIPAMENTO.get((it.nome or "").strip().lower()) or []
        for i, e in enumerate(itens_eq):
            ent_id = id_toggle(it.nome, e.get("id") or str(i + 1))
            if ent_id in vistos:
                continue
            vistos.add(ent_id)
            ent_norm = {
                "id": ent_id,
                "habilidade": it.nome,
                "rotulo": e.get("rotulo") or it.nome,
                "mods": dict(e.get("mods") or {}),
                "custo_pm": int(e.get("custo_pm") or 0),
                "automatico": bool(e.get("automatico")),
                "rolagem": e.get("rolagem") or None,
                "requer": e.get("requer") or None,
            }
            ent_norm["requisito_ok"] = requisito_atendido(ficha, ent_norm.get("requer"))
            ent_norm["ativo"] = _toggle_ligado(ficha, ent_norm, ativas)
            out.append(ent_norm)
    return out


def opcoes_atributo_pericias(ficha) -> List[Tuple[str, str, str]]:
    """Retorna [(nome_pericia, attr_cod, fonte)] dos toggles ativos com troca de atributo."""
    from ..dados_pericias import DADOS_PERICIAS
    oficios_ficha = [
        k for k in (getattr(ficha, "pericias", None) or {}).keys()
        if isinstance(k, str) and k.startswith("Ofício")
    ]
    todas_pericias = sorted(set(DADOS_PERICIAS.keys()) | set(oficios_ficha))
    saida: List[Tuple[str, str, str]] = []
    for e in listar_situacionais(ficha):
        if not e["ativo"]:
            continue
        pao = e["mods"].get("pericia_atributo_opcao")
        if not isinstance(pao, dict):
            continue
        fonte = e["habilidade"]
        for p_alvo, attr_cod in pao.items():
            if not isinstance(p_alvo, str) or not isinstance(attr_cod, str):
                continue
            attr_norm = attr_cod.strip().lower()[:3]
            if p_alvo == "_attr_car":
                for p, meta in DADOS_PERICIAS.items():
                    if str(meta.get("atributo") or "").lower()[:3] == "car":
                        saida.append((p, attr_norm, fonte))
            elif p_alvo == "_todas_exceto_ataque":
                for p in todas_pericias:
                    if p not in ("Luta", "Pontaria"):
                        saida.append((p, attr_norm, fonte))
            elif p_alvo == "_todas":
                for p in todas_pericias:
                    saida.append((p, attr_norm, fonte))
            else:
                saida.append((p_alvo, attr_norm, fonte))
    return saida


def mods_ativos(ficha) -> List[Tuple[str, Dict[str, Any]]]:
    """Lista (rótulo-fonte, mods) dos toggles atualmente ligados."""
    return [
        (f"{e['habilidade']}: {e['rotulo']}", e["mods"])
        for e in listar_situacionais(ficha)
        if e["ativo"]
    ]


def somar_alvo(ficha, alvo: str) -> List[Tuple[str, int]]:
    """Retorna [(fonte, valor)] para um alvo numérico simples."""
    res: List[Tuple[str, int]] = []
    for fonte, mods in mods_ativos(ficha):
        v = mods.get(alvo)
        if isinstance(v, (int, float)) and v:
            res.append((fonte, int(v)))
    return res


def bonus_pericias(ficha) -> List[Dict[str, Any]]:
    """Itens no formato de ``bonus_condicional`` de pericias.py (com condicao_id).

    Inclui toggles desligados (para exibição como bônus condicional) e ligados
    (somados ao total pelo próprio pericias.py via ``condicao_id``).
    """
    from ..dados_pericias import DADOS_PERICIAS
    itens: List[Dict[str, Any]] = []
    for e in listar_situacionais(ficha):
        mods = e["mods"]
        cond_id = e["id"]

        def _add(p: str, v: int, e=e, cond_id=cond_id):
            itens.append({
                "pericia": p,
                "fonte": e["habilidade"],
                "valor": int(v),
                "condicao": e["rotulo"],
                "condicao_id": cond_id,
                "forcado": e["ativo"],
            })
        for p, v in (mods.get("pericias") or {}).items():
            if isinstance(v, (int, float)) and v:
                _add(p, v)
        if mods.get("pericias_todas"):
            for p in DADOS_PERICIAS:
                _add(p, mods["pericias_todas"])
        if mods.get("resistencias"):
            for p in RESISTENCIAS:
                _add(p, mods["resistencias"])
    return itens


# ─────────────────────────────────────────────────────────────────────────────
# Ataques (pós-processamento idempotente das armas/ataques naturais)
# ─────────────────────────────────────────────────────────────────────────────
def _ajustar_critico(critico: str, margem: int, mult: int) -> str:
    crit = (critico or "x2").strip().replace(" ", "")
    m = re.match(r"^(?:(\d+)/)?x(\d+)$", crit, re.I)
    if m:
        ameaca = int(m.group(1) or 20)
        multiplicador = int(m.group(2))
    elif re.match(r"^\d+$", crit):
        ameaca = int(crit)
        multiplicador = 2
    else:
        return critico
    ameaca = max(2, ameaca - margem)
    multiplicador += mult
    return f"{ameaca}/x{multiplicador}" if ameaca < 20 else f"x{multiplicador}"


def _somar_bonus_str(bonus: str, extra: int) -> str:
    try:
        atual = int(str(bonus or "0").replace("+", "").strip() or 0)
    except ValueError:
        return bonus
    novo = atual + extra
    return f"+{novo}" if novo >= 0 else str(novo)


_PASSOS_DANO = [
    "1d2", "1d3", "1d4", "1d6", "1d8", "1d10", "1d12",
    "3d6", "4d6", "4d8", "4d10", "4d12",
]
_PASSOS_ALT = {"2d4": "1d8", "2d6": "1d12", "2d8": "3d6", "2d10": "4d6", "3d8": "4d6", "3d4": "1d12"}


def _subir_passo_dano(dado: str, passos: int = 1) -> str:
    d = dado.strip().lower()
    d = _PASSOS_ALT.get(d, d)
    if d not in _PASSOS_DANO:
        return dado
    idx = min(len(_PASSOS_DANO) - 1, max(0, _PASSOS_DANO.index(d) + passos))
    return _PASSOS_DANO[idx]


def _somar_dano_formula(formula: str, dano_fixo: int = 0, dano_dados: str = "") -> str:
    """Combina bônus fixos numéricos e dados extras numa fórmula de dano (ex.: 3d6+4 + 5 + 1d6 -> 3d6+1d6+9)."""
    f = (formula or "").replace(" ", "")
    if not f or f in ("-", "—"):
        return formula
    prefixo = ""
    resto = f
    m_dupla = re.match(r"^(\d+d\d+/\d+d\d+)(.*)$", f, re.I)
    if m_dupla:
        prefixo = m_dupla.group(1)
        resto = m_dupla.group(2)
    dados_partes: List[str] = []
    bonus_total = int(dano_fixo or 0)
    for tok in re.findall(r"[+-]?[^+-]+", resto):
        sinal = -1 if tok.startswith("-") else 1
        corpo = tok.lstrip("+-")
        if re.fullmatch(r"\d+", corpo):
            bonus_total += sinal * int(corpo)
        elif corpo:
            if not prefixo and not dados_partes and sinal == 1:
                dados_partes.append(corpo)
            else:
                dados_partes.append(f"{'+' if sinal == 1 else '-'}{corpo}")
    if dano_dados:
        dd = str(dano_dados).strip().lstrip("+")
        if dd:
            if not prefixo and not dados_partes:
                dados_partes.append(dd)
            else:
                dados_partes.append(f"+{dd}")
    out = prefixo + "".join(dados_partes)
    if bonus_total:
        out = f"{out}{bonus_total:+d}" if out else f"{bonus_total:+d}"
    return out or formula


def _ataque_atende_filtro(ficha, atk, filtro: Optional[str]) -> bool:
    """Verifica se um ataque específico cumpre o filtro de arma de um modificador situacional."""
    if not filtro:
        return True
    eh_cac = (atk.teste or "") in ("Luta", "Atuação")
    cat = {}
    if atk.fonte == "Equipamento":
        from .inventario import catalogo_do_item
        cat = catalogo_do_item(atk.nome) or {}
    habs_cat = [str(h).strip().lower() for h in (cat.get("habilidades") or [])]
    eh_arremesso = bool(cat.get("arremessavel")) or cat.get("mecanica") == "Arremesso" or "arremesso" in habs_cat
    if filtro == "cac":
        return eh_cac
    if filtro == "dist":
        return not eh_cac
    if filtro == "arremesso":
        return eh_arremesso
    if filtro == "alongada":
        return "alongada" in habs_cat
    if filtro == "cac_ou_arremesso_potente":
        if eh_cac:
            return True
        if eh_arremesso and any((h.nome or "") == "Arremesso Potente" for h in (ficha.habilidades or [])):
            return True
        return False
    if filtro == "duas_maos_nao_leve":
        return eh_cac and atk.fonte == "Equipamento" and cat.get("empunhadura") != "Leve"
    if filtro == "cac_corte":
        return eh_cac and "corte" in (atk.tipo or "").strip().lower()
    return True


def aplicar_situacionais_ataques(ficha) -> None:
    # Lâmia — Corpo Felino: conta como Média para fins das armas que usa
    conta_medio = any(
        (h.efeitos or {}).get("conta_como_medio_armas")
        for h in (ficha.habilidades or [])
    )
    if conta_medio:
        for atk in (ficha.combate.ataques or []):
            if atk.fonte != "Equipamento" or not atk.dano or atk.dano == "-":
                continue
            fontes = list(atk.dano_fontes or [])
            idx_tam = next(
                (i for i, df in enumerate(fontes) if isinstance(df, str) and df.startswith("Tamanho (Grande")),
                None,
            )
            if idx_tam is None:
                continue
            m_dano = re.match(r"^(\d+d\d+)(.*)$", atk.dano.strip())
            if not m_dano:
                continue
            tem_outro_passo = any(
                isinstance(df, str) and "passo" in df.lower() and not df.startswith("Tamanho (")
                for df in fontes
            )
            dado_base_orig = None
            if not tem_outro_passo:
                for df in fontes:
                    if isinstance(df, str) and df.startswith("Dado base (") and "): " in df:
                        dado_base_orig = df.split("): ", 1)[1].strip()
                        break
            if dado_base_orig:
                atk.dano = f"{dado_base_orig}{m_dano.group(2)}"
            else:
                novo_d = _subir_passo_dano(m_dano.group(1), -1)
                atk.dano = f"{novo_d}{m_dano.group(2)}"
            fontes[idx_tam] = "Corpo Felino (conta como Média para armas)"
            for i_tot, df_tot in enumerate(fontes):
                if isinstance(df_tot, str) and df_tot.startswith("Total:"):
                    fontes[i_tot] = f"Total: {atk.dano}"
            atk.dano_fontes = fontes

    ativos = mods_ativos(ficha)
    if not ativos:
        return
    for atk in (ficha.combate.ataques or []):
        if atk.fonte not in ("Equipamento", "Racial", "Licantropia", "Poder"):
            continue
        eh_cac = (atk.teste or "") in ("Luta", "Atuação")
        especial = [s for s in (atk.especial or "").split("; ") if s]
        for fonte, mods in ativos:
            if not _ataque_atende_filtro(ficha, atk, mods.get("_filtro_arma")):
                continue
            atq = int(mods.get("ataque") or 0)
            atq += int(mods.get("ataque_cac") or 0) if eh_cac else int(mods.get("ataque_dist") or 0)
            dano = int(mods.get("dano") or 0)
            dados = mods.get("dano_dados")
            passo = int(mods.get("passo_dano") or 0)
            margem = int(mods.get("margem_ameaca") or 0)
            mult = int(mods.get("multiplicador_critico") or 0)
            if not any((atq, dano, dados, passo, margem, mult)):
                continue
            partes = []
            if atq:
                atk.bonus_ataque = _somar_bonus_str(atk.bonus_ataque, atq)
                partes.append(f"{atq:+d} ataque")
                fontes_atq = [x for x in (atk.cd_fontes or []) if not x.startswith("Total:")]
                fontes_atq.append(f"{fonte}: {atq:+d}")
                fontes_atq.append(f"Total: {atk.bonus_ataque}")
                atk.cd_fontes = fontes_atq
            if passo and atk.dano and atk.dano not in ("-", "—"):
                m_dupla_p = re.match(r"^(\d+d\d+)/(\d+d\d+)(.*)$", atk.dano.strip())
                m_base = re.match(r"^(\d+d\d+)(.*)$", atk.dano.strip()) if not m_dupla_p else None
                if m_dupla_p:
                    n1 = _subir_passo_dano(m_dupla_p.group(1), passo)
                    n2 = _subir_passo_dano(m_dupla_p.group(2), passo)
                    atk.dano = f"{n1}/{n2}{m_dupla_p.group(3)}"
                    fontes_d = [x for x in (atk.dano_fontes or []) if not x.startswith("Total:")]
                    fontes_d.append(f"{fonte}: +{passo} passo ({m_dupla_p.group(1)}/{m_dupla_p.group(2)} → {n1}/{n2})")
                    fontes_d.append(f"Total: {atk.dano}")
                    atk.dano_fontes = fontes_d
                    partes.append(f"+{passo} passo")
                elif m_base:
                    novo_dado = _subir_passo_dano(m_base.group(1), passo)
                    atk.dano = f"{novo_dado}{m_base.group(2)}"
                    fontes_d = [x for x in (atk.dano_fontes or []) if not x.startswith("Total:")]
                    fontes_d.append(f"{fonte}: +{passo} passo ({m_base.group(1)} → {novo_dado})")
                    fontes_d.append(f"Total: {atk.dano}")
                    atk.dano_fontes = fontes_d
                    partes.append(f"+{passo} passo")
            if dano or dados:
                extra = ""
                if dados:
                    extra += f"+{dados}"
                if dano:
                    extra += f"{dano:+d}"
                if atk.dano and atk.dano not in ("-", "—"):
                    atk.dano = _somar_dano_formula(atk.dano, dano_fixo=dano, dano_dados=dados or "")
                fontes_d = [x for x in (atk.dano_fontes or []) if not x.startswith("Total:")]
                fontes_d.append(f"{fonte}: {extra}")
                fontes_d.append(f"Total: {atk.dano}")
                atk.dano_fontes = fontes_d
                partes.append(f"{extra} dano")
            if margem or mult:
                crit_antes = atk.critico
                atk.critico = _ajustar_critico(atk.critico, margem, mult)
                det_crit = []
                if margem:
                    partes.append(f"+{margem} margem")
                    det_crit.append(f"+{margem} margem")
                if mult:
                    partes.append(f"+{mult} multiplicador")
                    det_crit.append(f"+{mult} multiplicador")
                fontes_c = [x for x in (atk.critico_fontes or []) if not x.startswith("Total:")]
                if not fontes_c and crit_antes:
                    fontes_c.append(f"Base ({atk.nome}): {crit_antes}")
                fontes_c.append(f"{fonte}: {', '.join(det_crit)}")
                fontes_c.append(f"Total: {atk.critico}")
                atk.critico_fontes = fontes_c
            especial.append(f"{fonte} ({', '.join(partes)})")
        atk.especial = "; ".join(especial)


def sincronizar_situacionais(ficha) -> None:
    """Grava a lista de toggles na ficha para o frontend renderizar."""
    try:
        ficha.status.situacionais = listar_situacionais(ficha)
    except Exception:  # pragma: no cover - nunca derrubar a ficha
        ficha.status.situacionais = []


# ─────────────────────────────────────────────────────────────────────────────
# Parser de descrições (usado pelo gerador/scanner — não roda na ficha)
# ─────────────────────────────────────────────────────────────────────────────
_PERICIAS_RE = (
    "Acrobacia|Adestramento|Atletismo|Atuação|Cavalgar|Conhecimento|Cura|"
    "Diplomacia|Enganação|Fortitude|Furtividade|Guerra|Iniciativa|Intimidação|"
    "Intuição|Investigação|Jogatina|Ladinagem|Luta|Misticismo|Nobreza|Ofício|"
    "Percepção|Pilotagem|Pontaria|Reflexos|Religião|Sobrevivência|Vontade"
)
_ALVOS_TXT = [
    (re.compile(r"margem de amea[çc]a", re.I), "margem_ameaca"),
    (re.compile(r"multiplicador de cr[ií]tico", re.I), "multiplicador_critico"),
    (re.compile(r"testes? de resist[êe]ncia|resist[êe]ncia a", re.I), "resistencias"),
    (re.compile(r"\bdefesa\b", re.I), "defesa"),
    (re.compile(r"\bdeslocamento\b", re.I), "deslocamento"),
    (re.compile(r"\bCD\b"), "cd"),
    (re.compile(r"\bataques?\b", re.I), "ataque"),
    (re.compile(r"\bdano\b", re.I), "dano"),
    (re.compile(rf"\b({_PERICIAS_RE})\b"), "pericia"),
    (re.compile(r"per[ií]cias", re.I), "pericias_todas"),
]
_NEGACAO = re.compile(r"(sem (sofrer )?(a |as )?penalidade|n[ãa]o sofre (a |as )?penalidade|ignora (a )?penalidade|em vez de)", re.I)
_VAL = re.compile(r"(?<![\w/])([+\-–]\s?\d+(?:d\d+)?)(?!\s*(?:PM|PV|m\b|º|°))")
_DADO = re.compile(r"\b(\d+d\d+)\b")
_RD = re.compile(r"\bRD\s?(\d+)")


def parse_descricao(desc: str) -> List[Dict[str, Any]]:
    """Heurística: extrai modificadores numéricos por sentença da descrição."""
    entradas: List[Dict[str, Any]] = []
    sentencas = [s.strip() for s in re.split(r"(?<=[.;])\s+", desc or "") if s.strip()]
    for idx, sent in enumerate(sentencas):
        mods: Dict[str, Any] = {}
        texto_sem_neg = sent
        if _NEGACAO.search(sent):
            texto_sem_neg = _NEGACAO.split(sent)[0]
        for m in _VAL.finditer(texto_sem_neg):
            bruto = m.group(1).replace("–", "-").replace(" ", "")
            trecho = texto_sem_neg[m.end(): m.end() + 70]
            trecho = re.split(r"[.;(]", trecho)[0]
            achados: List[Tuple[int, str, Optional[str]]] = []
            for rx, alvo in _ALVOS_TXT:
                for mm in rx.finditer(trecho):
                    achados.append((mm.start(), alvo, mm.group(1) if alvo == "pericia" else None))
            achados.sort()
            if not achados:
                continue
            usados = set()
            for _, alvo, per in achados:
                chave = (alvo, per)
                if chave in usados:
                    continue
                usados.add(chave)
                if "d" in bruto:
                    if alvo == "dano":
                        mods["dano_dados"] = bruto.lstrip("+")
                    continue
                val = int(bruto)
                if alvo == "pericia":
                    mods.setdefault("pericias", {})[per] = val
                elif alvo == "dano" and "ataque" in mods and mods.get("dano"):
                    continue
                else:
                    if alvo in mods and alvo != "pericias":
                        continue
                    mods[alvo] = val
        for rd in _RD.finditer(texto_sem_neg):
            mods["rd"] = int(rd.group(1))
        rolagem = None
        if "dano_dados" not in mods:
            dd = _DADO.search(texto_sem_neg)
            if dd:
                rolagem = dd.group(1)
        custo = re.search(r"\b(\d+)\s*PM\b", sent)
        if mods or rolagem:
            ent: Dict[str, Any] = {"id": str(idx + 1), "rotulo": sent[:90], "mods": mods}
            if rolagem:
                ent["rolagem"] = rolagem
            if custo and not re.search(r"[–\-]\s?\d+\s*PM", sent):
                ent["custo_pm"] = int(custo.group(1))
            entradas.append(ent)
    return entradas
