import logging
from typing import Dict
from ..models import Personagem, Ataque
from ..dados_classes import DADOS_CLASSES

logger = logging.getLogger("RegrasT20")


def calcular_proficiencias_e_sentidos(ficha: Personagem):
    logger.info("--- [5.1] Proficiências ---")
    lista = set()
    for c in ficha.classes:
        for p in DADOS_CLASSES.get(c.nome, {}).get("proficiencias", []):
            lista.add(p)

    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        if hab.escolhas_aplicadas:
            efeitos.update(hab.escolhas_aplicadas)
        if efeitos.get("visao_escuro"):
            lista.add("Visão no Escuro")
        if efeitos.get("visao_penumbra"):
            lista.add("Visão na Penumbra")
        if efeitos.get("sentido") == "Faro":
            lista.add("Faro")
        for k in ["proficiencia_armas", "proficiencia_simples"]:
            for p in efeitos.get(k, []):
                lista.add(p.capitalize())
        if "imunidade_penalidade_mov" in efeitos:
            if "armadura" in efeitos["imunidade_penalidade_mov"]:
                lista.add("Movimento s/ Pen. Armadura")

    ficha.proficiencias = sorted(list(lista))


def sincronizar_ataques(ficha: Personagem):
    logger.info("--- [5.3] Ataques Naturais ---")
    ficha.combate.multiplicador_critico_bonus = 0  # reset idempotente

    # 🧹 Remove ataques derivados ANTES de recriar (evita órfãos em troca de raça)
    if ficha.combate and ficha.combate.ataques:
        ficha.combate.ataques = [
            a for a in ficha.combate.ataques
            if a.fonte != "Racial"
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

    # Bônus de dano em armas naturais (ex.: Armas da Selvageria +2)
    bonus_nat_dano = sum(
        int((h.efeitos or {}).get("dano_armas_naturais_bonus") or 0)
        for h in ficha.habilidades
    )
    for n in novos:
        if bonus_nat_dano > 0 and n.dano and n.dano != "-":
            n.dano = f"{n.dano}+{bonus_nat_dano}"
            n.dano_fontes = [f"Base ({n.nome}): {n.dano.rsplit('+', 1)[0]}", f"Bônus armas naturais: +{bonus_nat_dano}", f"Total: {n.dano}"]
        ficha.combate.ataques.append(n)
    _sincronizar_bonus_armas(ficha)


def _sincronizar_bonus_armas(ficha: Personagem):
    """Lote R3: agrega bônus raciais de arma específicos (Anão, Sereia, Hynne)."""
    ba: Dict[str, int] = {}
    bd: Dict[str, int] = {}
    passo = 0
    for hab in ficha.habilidades:
        efeitos = {**(hab.efeitos or {}), **(hab.escolhas_aplicadas or {})}
        for k, v in (efeitos.get("bonus_ataque_arma") or {}).items():
            ba[k] = ba.get(k, 0) + int(v)
        for k, v in (efeitos.get("bonus_dano_arma") or {}).items():
            bd[k] = bd.get(k, 0) + int(v)
        arma_esc = efeitos.get("arma") or efeitos.get("arma_escolhida") or efeitos.get("arma_foco")
        if arma_esc:
            if efeitos.get("arma_escolha_bonus_ataque"):
                ba[arma_esc] = ba.get(arma_esc, 0) + int(efeitos["arma_escolha_bonus_ataque"])
            if efeitos.get("arma_escolha_bonus_dano"):
                bd[arma_esc] = bd.get(arma_esc, 0) + int(efeitos["arma_escolha_bonus_dano"])
        if efeitos.get("dano_arma_base"):
            passo += int((efeitos.get("dano_arma_base") or {}).get("passos", 1))
    ficha.combate.bonus_ataque_arma = ba
    ficha.combate.bonus_dano_arma = bd
    ficha.combate.passo_dano_arremesso = passo
