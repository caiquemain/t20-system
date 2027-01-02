import logging
from typing import Dict
from ..models import Personagem, Ataque
from ..dados_classes import DADOS_CLASSES

logger = logging.getLogger("RegrasT20")


_CANON_PROF: Dict[str, str] = {
    "armas simples": "Armas Simples",
    "armas marciais": "Armas Marciais",
    "armas exóticas": "Armas Exóticas",
    "armas exoticas": "Armas Exóticas",
    "armas de fogo": "Armas de Fogo",
    "armaduras leves": "Armaduras Leves",
    "armaduras pesadas": "Armaduras Pesadas",
    "escudos": "Escudos",
}


def normalizar_proficiencia(nome: str) -> str:
    txt = str(nome or "").strip()
    if not txt:
        return ""
    return _CANON_PROF.get(txt.lower(), txt)


def calcular_proficiencias_e_sentidos(ficha: Personagem):
    logger.info("--- [5.1] Proficiências ---")
    mapa: Dict[str, str] = {}

    def _add(val: str):
        norm = normalizar_proficiencia(val)
        if norm:
            mapa.setdefault(norm.lower(), norm)

    # T20 JdA p.32: apenas a classe primária (1º nível) concede proficiências; multiclasse NÃO concede.
    if ficha.classes:
        classe_primaria = next((c for c in ficha.classes if getattr(c, "primaria", False)), ficha.classes[0])
        for p in DADOS_CLASSES.get(classe_primaria.nome or "", {}).get("proficiencias", []):
            _add(p)

    for hab in ficha.habilidades:
        efeitos = dict(hab.efeitos or {})
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        if efeitos.get("visao_escuro"):
            _add("Visão no Escuro")
        if efeitos.get("visao_penumbra"):
            _add("Visão na Penumbra")
        if efeitos.get("sentido") == "Faro":
            _add("Faro")
        for k in ("proficiencia_armas", "proficiencia_simples", "proficiencia_adicional", "proficiencia_add"):
            val = efeitos.get(k)
            if isinstance(val, list):
                for p in val:
                    _add(str(p).capitalize() if k in ("proficiencia_armas", "proficiencia_simples") else str(p))
            elif isinstance(val, str):
                _add(val)
        if efeitos.get("proficiencia_marciais") is True or efeitos.get("proficiencia_marcial") is True:
            _add("Armas Marciais")
        if efeitos.get("proficiencia_escudos") is True or efeitos.get("proficiencia_escudo") is True:
            _add("Escudos")
        if efeitos.get("proficiencia_fogo") is True:
            _add("Armas de Fogo")
        prof_esc = efeitos.get("proficiencia_escolha") or efeitos.get("proficiencia")
        if isinstance(prof_esc, str) and prof_esc.strip():
            _add(prof_esc)
        if "imunidade_penalidade_mov" in efeitos:
            if "armadura" in efeitos["imunidade_penalidade_mov"]:
                _add("Movimento s/ Pen. Armadura")

    ficha.proficiencias = sorted(mapa.values())


def sincronizar_ataques(ficha: Personagem):
    logger.info("--- [5.3] Ataques Naturais ---")
    ficha.combate.multiplicador_critico_bonus = 0  # reset idempotente

    # 🧹 Remove ataques derivados ANTES de recriar (evita órfãos em troca de raça/forma)
    if ficha.combate and ficha.combate.ataques:
        ficha.combate.ataques = [
            a for a in ficha.combate.ataques
            if a.fonte not in ("Racial", "Licantropia")
        ]
    
    p_luta = (ficha.pericias or {}).get("Luta")
    luta_val = int(p_luta.total) if p_luta else 0
    luta_str = f"+{luta_val}" if luta_val >= 0 else str(luta_val)
    luta_fontes = [f"Luta: {luta_str}", f"Total: {luta_str}"]

    novos = []
    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)

        mult_bonus = efeitos.get("multiplicador_critico_bonus", 0)
        if mult_bonus:
            ficha.combate.multiplicador_critico_bonus += int(mult_bonus)

        raw = efeitos.get("arma_natural")
        if raw:
            if isinstance(raw, dict):
                nome_nat = raw.get("nome", "Arma")
                crit_nat = raw.get("critico", "x2")
                novos.append(Ataque(
                    nome=nome_nat, bonus_ataque=luta_str, teste="Luta",
                    dano=raw.get("dano", "1d4"), critico=crit_nat,
                    tipo=raw.get("tipo", "Impacto"), alcance=raw.get("alcance", "Curto"),
                    fonte="Racial", cd_fontes=list(luta_fontes),
                    critico_fontes=[f"Base ({nome_nat}): {crit_nat}"],
                ))
            elif isinstance(raw, str):
                partes = raw.split(" ", 1)
                novos.append(Ataque(
                    nome=partes[0], bonus_ataque=luta_str, teste="Luta",
                    dano=partes[1] if len(partes) > 1 else "1d4",
                    critico="x2", tipo="Impacto", alcance="Curto",
                    fonte="Racial", cd_fontes=list(luta_fontes),
                    critico_fontes=[f"Base ({partes[0]}): x2"],
                ))

    # Licantropia (Bestiário de Arton, p. 111) & Forma de Lobo (Vampiro, p. 161)
    conds_comb = {str(c).strip() for c in (getattr(ficha, "condicoes_ativas", None) or [])}
    if "licantropia_hibrida" in conds_comb:
        novos.append(Ataque(
            nome="Mordida (Licantropo)", bonus_ataque=luta_str, teste="Luta",
            dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
            fonte="Licantropia", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Mordida): x2"],
            especial="1 PM: ataque extra ao agredir com outra arma; transmite licantropia (Fort CD Con)",
        ))
        novos.append(Ataque(
            nome="Garra (Licantropo)", bonus_ataque=luta_str, teste="Luta",
            dano="1d6", critico="x2", tipo="Corte", alcance="Curto",
            fonte="Licantropia", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Garra): x2"],
            especial="Duas garras; 1 PM: ataque extra com garra livre; compatível com Estilo de Duas Armas",
        ))
    elif "licantropia_lupina" in conds_comb:
        novos.append(Ataque(
            nome="Mordida (Licantropo)", bonus_ataque=luta_str, teste="Luta",
            dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
            fonte="Licantropia", cd_fontes=list(luta_fontes),
            critico_fontes=["Base (Mordida): x2"],
            especial="1 PM: ataque extra ao agredir; 1 PM: manobra derrubar ao acertar; transmite licantropia",
        ))

    if "sit:forma_de_lobo:forma_lobo" in conds_comb and "sit:forma_de_morcego:forma_morcego" not in conds_comb:
        mordida_existente = next(
            (a for a in novos if "mordida" in (a.nome or "").lower()),
            None,
        )
        if mordida_existente and mordida_existente.dano:
            from ..dados_equipamentos import ajustar_passo_dano
            dano_ant = mordida_existente.dano
            dano_up = ajustar_passo_dano(dano_ant, 1)
            if dano_up != dano_ant:
                mordida_existente.dano = dano_up
                mordida_existente.dano_fontes = list(mordida_existente.dano_fontes or []) + [
                    f"Forma de Lobo: +1 passo ({dano_ant} → {dano_up})"
                ]
        else:
            novos.append(Ataque(
                nome="Mordida (Forma de Lobo)", bonus_ataque=luta_str, teste="Luta",
                dano="1d6", critico="x2", tipo="Perfuração", alcance="Curto",
                fonte="Licantropia", cd_fontes=list(luta_fontes),
                critico_fontes=["Base (Mordida Forma de Lobo): x2"],
            ))

    # Bônus de dano em armas naturais: Campeão (+1 passo global) + Força (corpo a corpo, T20 JdA p.142) + poderes
    from .inventario import mod_atributo
    from ..dados_equipamentos import ajustar_passo_dano
    for_mod_nat = mod_atributo(ficha, "for")
    bonus_nat_dano = sum(
        int((h.efeitos or {}).get("dano_armas_naturais_bonus") or 0)
        for h in ficha.habilidades
    )
    passo_global_nat = 0
    for h in ficha.habilidades:
        ef_pg = h.efeitos or {}
        if ef_pg.get("passo_dano_global") or (h.nome or "") == "Campeão":
            passo_global_nat = max(passo_global_nat, int(ef_pg.get("passo_dano_global") or 1))
    for n in novos:
        if n.dano and n.dano not in ("-", "—"):
            dado_base_nat = n.dano
            fontes_prev = [x for x in (n.dano_fontes or []) if not x.startswith("Total:")]
            fontes_nat = [f"Base ({n.nome}): {dado_base_nat}"] + fontes_prev
            if passo_global_nat:
                dado_up = ajustar_passo_dano(dado_base_nat, passo_global_nat)
                if dado_up != dado_base_nat:
                    dado_base_nat = dado_up
                    n.dano = dado_base_nat
                    fontes_nat.append(f"Poder (Campeão): +{passo_global_nat} passo")
            total_bonus_nat = for_mod_nat + bonus_nat_dano
            if for_mod_nat != 0:
                fontes_nat.append(f"Atributo (FOR): {for_mod_nat:+d}")
            if bonus_nat_dano > 0:
                fontes_nat.append(f"Bônus armas naturais: +{bonus_nat_dano}")
            if total_bonus_nat != 0:
                n.dano = f"{dado_base_nat}{total_bonus_nat:+d}"
            if passo_global_nat or for_mod_nat != 0 or bonus_nat_dano > 0 or fontes_prev:
                fontes_nat.append(f"Total: {n.dano}")
                n.dano_fontes = fontes_nat
        ficha.combate.ataques.append(n)
    _sincronizar_bonus_armas(ficha)


def _sincronizar_bonus_armas(ficha: Personagem):
    """Lote R3: agrega bônus raciais e de poderes de arma específicos (Anão, Sereia, Hynne, Foco em Arma)."""
    ba: Dict[str, int] = {}
    bd: Dict[str, int] = {}
    passo = 0
    for hab in ficha.habilidades:
        efeitos = {**(hab.efeitos or {}), **(hab.escolhas_aplicadas or {})}
        for k, v in (efeitos.get("bonus_ataque_arma") or {}).items():
            kl = str(k).strip().lower()
            ba[kl] = ba.get(kl, 0) + int(v)
        for k, v in (efeitos.get("bonus_dano_arma") or {}).items():
            kl = str(k).strip().lower()
            bd[kl] = bd.get(kl, 0) + int(v)
        arma_esc = efeitos.get("arma") or efeitos.get("arma_escolhida") or efeitos.get("arma_foco")
        if arma_esc:
            kl = str(arma_esc).strip().lower()
            if efeitos.get("arma_escolha_bonus_ataque"):
                ba[kl] = ba.get(kl, 0) + int(efeitos["arma_escolha_bonus_ataque"])
            if efeitos.get("arma_escolha_bonus_dano"):
                bd[kl] = bd.get(kl, 0) + int(efeitos["arma_escolha_bonus_dano"])
        if efeitos.get("dano_arma_base"):
            passo += int((efeitos.get("dano_arma_base") or {}).get("passos", 1))
    ficha.combate.bonus_ataque_arma = ba
    ficha.combate.bonus_dano_arma = bd
    ficha.combate.passo_dano_arremesso = passo
