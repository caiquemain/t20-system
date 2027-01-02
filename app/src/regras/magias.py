import logging
from ..models import Personagem, Magia
from ..dados_magias import DADOS_MAGIAS
from ..dados_progressao_magias import PROGRESSAO_CIRCULOS_POR_CLASSE, MAPA_SUBCLASSE_PARA_CLASSE

logger = logging.getLogger("RegrasT20")


def sincronizar_magias_habilidades(ficha: Personagem):
    logger.info("--- [X] Sincronizando Magias de Habilidades ---")
    magias_permitidas = {}

    for hab in ficha.habilidades:
        efeitos = hab.efeitos or {}
        escolhas = hab.escolhas_aplicadas or {}

        # 1. Magia por Escolha (ex: Arcanista, Poder Mágico)
        config_magia = efeitos.get("magia_adicional_escolha")
        if config_magia:
            nomes_escolhidos = []
            if "magia_escolhida" in escolhas and isinstance(escolhas["magia_escolhida"], str):
                nomes_escolhidos.append(escolhas["magia_escolhida"])

            for k, v in escolhas.items():
                if k.startswith("magia_") and v and isinstance(v, str) and k not in ["magia_escolhida", "magia_adicional_escolha"]:
                    nomes_escolhidos.append(v)

            for nome in nomes_escolhidos:
                magias_permitidas[nome] = {
                    "hab_nome": hab.nome,
                    "attr": config_magia.get("atributo", ""),
                    "reducao": efeitos.get("reducao_custo_se_conhecida", 0),
                    "requisito": None
                }

        # 2. Magia Fixa (ex: Amiga das Plantas)
        magia_fixa = efeitos.get("magia_adicional")
        if magia_fixa and magia_fixa.get("nome"):
            magias_permitidas[magia_fixa["nome"]] = {
                "hab_nome": hab.nome,
                "attr": magia_fixa.get("atributo", ""),
                "reducao": efeitos.get("reducao_custo_magia", {}).get("valor", 0),
                "requisito": None
            }

        # 3. Lista de Magias Conhecidas (Racial: Sátiro, Qareen, Dahllan)
        if "magias_conhecidas" in efeitos:
            for nome in efeitos["magias_conhecidas"]:
                magias_permitidas[nome] = {
                    "hab_nome": hab.nome,
                    "attr": efeitos.get("atributo_magia_fixo", ""),
                    "reducao": 0,
                    "requisito": efeitos.get("requisito_magia")
                }

        # 4. Totem Espiritual (Bárbaro, T20 JdA p.41-42): aprende magia do animal com atributo Sabedoria
        if efeitos.get("escolha_totem"):
            from ..dados_escolhas import ANIMAIS_TOTEMICOS_MAGIAS
            animal = escolhas.get("totem")
            if isinstance(animal, str) and animal in ANIMAIS_TOTEMICOS_MAGIAS:
                nome_magia_totem = ANIMAIS_TOTEMICOS_MAGIAS[animal]
                nota_totem = "Pode ser lançada mesmo em fúria."
                if animal == "Urso":
                    nota_totem += " Aprimoramentos liberados como um druida do mesmo nível."
                magias_permitidas[nome_magia_totem] = {
                    "hab_nome": f"{hab.nome} ({animal})",
                    "attr": "sab",
                    "reducao": 0,
                    "requisito": None,
                    "nota_extra": nota_totem,
                }

    # Limpeza: Remove magias de habilidade que não deveriam estar mais lá e preserva as manuais
    # CORREÇÃO PYLANCE: (m.fonte or "") garante que não chamaremos startswith em None
    ficha.combate.magias = [
        m for m in ficha.combate.magias
        if not str(m.fonte or "").startswith("Habilidade:") or m.nome in magias_permitidas
    ]

    nomes_conhecidos = {m.nome for m in ficha.combate.magias}
    novas_magias = []

    for nome_magia, info in magias_permitidas.items():
        if nome_magia not in nomes_conhecidos:
            dados = DADOS_MAGIAS.get(nome_magia) or next(
                (m for m in DADOS_MAGIAS.values() if m.get("nome") == nome_magia),
                None,
            )
            if dados:
                # Modifica textos se houver requisitos ou atributos fixos
                exec_txt = dados.get(
                    "execucao", "") + (f" (Req: {info['requisito']})" if info.get('requisito') else "")
                res_txt = dados.get(
                    "resistencia", "") + (f" (CD {info['attr'].upper()})" if info.get('attr') else "")
                desc_txt = dados.get("descricao", "") or dados.get("efeito", "")
                if info.get("nota_extra"):
                    desc_txt = f"{desc_txt}\n[{info['nota_extra']}]".strip()

                nova = Magia(
                    nome=dados["nome"],
                    circulo=dados.get("circulo", 1),
                    escola=dados.get("escola", ""),
                    execucao=exec_txt,
                    alcance=dados.get("alcance", ""),
                    duracao=dados.get("duracao", ""),
                    resistencia=res_txt,
                    descricao=desc_txt,
                    custo_pm=max(1, dados.get("custo", 1) - info["reducao"]),
                    atributo_chave=info["attr"],
                    fonte=f"Habilidade: {info['hab_nome']}",
                    aprimoramentos=dados.get("aprimoramentos", []),
                    isento_armadura=True,
                )
                novas_magias.append(nova)
            else:
                # Fallback seguro
                novas_magias.append(Magia(
                    nome=nome_magia,
                    circulo=1,
                    descricao="Magia concedida por habilidade (dados não encontrados).",
                    custo_pm=1,
                    fonte=f"Habilidade: {info['hab_nome']}",
                    execucao=f"(Req: {info['requisito']})" if info.get(
                        'requisito') else "",
                    aprimoramentos=[],
                    isento_armadura=True,
                ))
            nomes_conhecidos.add(nome_magia)

    if novas_magias:
        ficha.combate.magias.extend(novas_magias)
# ═══════════════════════════════════════════
# 🔒 REGRA T20: CÍRCULO MÁXIMO POR NÍVEL
# Ajuste aqui se o seu livro usar outra tabela.
# ═══════════════════════════════════════════
CIRCULO_MINIMO_POR_NIVEL = {
    1: 1,    # 1º círculo desde o nível 1
    2: 5,    # 2º círculo a partir do nível 5
    3: 9,    # 3º círculo a partir do nível 9
    4: 13,   # 4º círculo a partir do nível 13
}


def calcular_circulo_maximo(classe: str, nivel: int) -> int:
    """Maior círculo que uma classe específica acessa no nível informado."""
    nome = MAPA_SUBCLASSE_PARA_CLASSE.get(classe or "", classe or "")
    progressao = PROGRESSAO_CIRCULOS_POR_CLASSE.get(nome, {})
    nivel = int(nivel or 1)
    circulo = 0
    for niv_min, circ in progressao.items():
        if nivel >= niv_min:
            circulo = max(circulo, circ)
    return circulo


def calcular_circulo_maximo_ficha(ficha: Personagem) -> int:
    """Maior círculo entre todas as classes do personagem (multiclasse) e poderes de magia racial (Glamour).

    Regra oficial (Guia de Deuses Menores, p. 4): conjuradores divinos (Clérigo,
    Druida, Frade) devotos de um Deus Menor só acessam até o círculo igual ao
    ``status_divino`` (1–5) da divindade.
    """
    from ..dados_deuses_menores import DADOS_DEUSES_MENORES
    deus_nome = (getattr(ficha.cabecalho, "deus", "") or "").strip()
    deus_menor = DADOS_DEUSES_MENORES.get(deus_nome)
    teto_divino = int(deus_menor.get("status_divino") or 1) if deus_menor else None
    classes_divinas = {"Clérigo", "Druida", "Frade"}

    circs = []
    for c in (ficha.classes or []):
        circ = calcular_circulo_maximo(c.nome, c.nivel)
        if teto_divino is not None and (c.nome or "") in classes_divinas:
            circ = min(circ, teto_divino)
        circs.append(circ)
    circ_classes = max(circs or [0])

    nomes_habs = {h.nome for h in (ficha.habilidades or [])}
    circ_poderes = 0
    if "Glamour Maior" in nomes_habs:
        circ_poderes = max(circ_poderes, 2)
    elif "Glamour" in nomes_habs or "Grande Marca de Wynna" in nomes_habs:
        circ_poderes = max(circ_poderes, 1)
    return max(circ_classes, circ_poderes)


def _circulo_da_magia(magia: Magia) -> int:
    try:
        return int(magia.circulo)
    except (TypeError, ValueError):
        return 1


def validar_circulos_magias(ficha: Personagem) -> Personagem:
    """Trava T20: remove magias MANUAIS acima do círculo máximo da classe.

    Magias concedidas por habilidades/poderes (fonte 'Habilidade:') são
    preservadas, pois seguem a regra do poder que as concedeu.
    """
    from ..dados_deuses_menores import DADOS_DEUSES_MENORES

    circulo_max = calcular_circulo_maximo_ficha(ficha)
    ficha.combate.circulo_maximo = circulo_max

    deus_nome = (getattr(ficha.cabecalho, "deus", "") or "").strip()
    deus_menor = DADOS_DEUSES_MENORES.get(deus_nome)
    teto_divino = int(deus_menor.get("status_divino") or 1) if deus_menor else None
    classes_arcanas = {"Arcanista", "Bardo", "Necromante", "Magimarcialista", "Inovador"}
    classes_divinas = {"Clérigo", "Druida", "Frade", "Ermitão", "Usurpador"}
    por_tipo: dict[str, int] = {}
    for c in (ficha.classes or []):
        nome_c = (c.nome or "").strip()
        circ_c = calcular_circulo_maximo(nome_c, int(c.nivel or 1))
        if circ_c <= 0:
            continue
        if nome_c in classes_arcanas:
            por_tipo["Arcana"] = max(por_tipo.get("Arcana", 0), circ_c)
        if nome_c in classes_divinas:
            if teto_divino is not None:
                circ_c = min(circ_c, teto_divino)
            por_tipo["Divina"] = max(por_tipo.get("Divina", 0), circ_c)
    ficha.combate.circulo_maximo_por_tipo = por_tipo

    mantidas, removidas = [], []
    for m in ficha.combate.magias:
        eh_de_habilidade = (
            str(m.fonte or "").startswith("Habilidade:")
            or str(m.fonte_origem or "").startswith(("Racial:", "Poder:"))
        )
        if eh_de_habilidade or _circulo_da_magia(m) <= circulo_max:
            mantidas.append(m)
        else:
            removidas.append(f"{m.nome} ({_circulo_da_magia(m)}º)")

    if removidas:
        logger.warning(
            f"🔒 Magias acima do círculo máximo ({circulo_max}º) removidas: {removidas}"
        )
        ficha.combate.magias = mantidas
    return ficha


# (Movida para regras/poderes_arcanista.py — alias p/ compatibilidade)
from .poderes_arcanista import aplicar_poderes_arcanista  # noqa: F401,E402


# ═══════════════════════════════════════════
# 📖 LIMITE DE MAGIAS CONHECIDAS (T20)
# (Bloco restaurado após a movimentação de aplicar_poderes_arcanista)
# ═══════════════════════════════════════════
from ..models import StatCalculado
from ..dados_magias_conhecidas import (
    REGRAS_MAGIAS_CONHECIDAS,
    REGRAS_MAGIAS_POR_SUBCLASSE,
    PODERES_QUE_DAO_MAGIAS,
)


def calcular_limite_magias_conhecidas(ficha: Personagem):
    """Retorna (limite, StatCalculado) de magias ESCOLHIDAS somando todas as classes conjuradoras.
    limite None = nenhuma classe conjuradora com regra definida."""
    classes_conj = [
        c for c in (ficha.classes or [])
        if (c.nome or "") in REGRAS_MAGIAS_CONHECIDAS
    ]
    if not classes_conj:
        return None, None

    calc = StatCalculado()
    for c_conj in classes_conj:
        regra = REGRAS_MAGIAS_CONHECIDAS[c_conj.nome or ""]
        nivel = int(c_conj.nivel or 1)
        subclasse = (c_conj.subclasse or "").strip()
        regra_sub = REGRAS_MAGIAS_POR_SUBCLASSE.get(subclasse, {})

        calc.adicionar_bonus(
            fonte=f"Magias iniciais de {c_conj.nome}", categoria="Classe", valor=regra["inicial"]
        )
        if regra_sub.get("inicial_extra"):
            calc.adicionar_bonus(
                fonte=f"Caminho: {subclasse} (magia adicional)",
                categoria="Poder", valor=regra_sub["inicial_extra"],
            )

        if regra_sub.get("aprende_apenas_niveis_impares"):
            aprendidas = len(range(3, nivel + 1, 2))
            if aprendidas:
                calc.adicionar_bonus(
                    fonte=f"Aprendidas em níveis ímpares ({c_conj.nome}: {aprendidas})",
                    categoria="Classe", valor=aprendidas,
                )
        elif regra.get("aprende_apenas_niveis_pares"):
            aprendidas = nivel // 2
            if aprendidas:
                calc.adicionar_bonus(
                    fonte=f"Aprendidas em níveis pares ({c_conj.nome}: {aprendidas})",
                    categoria="Classe", valor=aprendidas,
                )
        else:
            por_nivel = regra.get("por_nivel", 1)
            ganhos = (nivel - 1) * por_nivel
            if ganhos:
                calc.adicionar_bonus(
                    fonte=f"+{por_nivel} magia por nível ({c_conj.nome}: {nivel - 1} níveis)",
                    categoria="Classe", valor=ganhos,
                )

        extra_circ = regra_sub.get("extra_por_circulo_novo", 0)
        if extra_circ:
            progressao = PROGRESSAO_CIRCULOS_POR_CLASSE.get(c_conj.nome or "", {})
            circulos_novos = len([n for n, c in progressao.items() if c >= 2 and nivel >= n])
            if circulos_novos:
                calc.adicionar_bonus(
                    fonte=f"Magia extra por círculo novo ({c_conj.nome}: {circulos_novos})",
                    categoria="Poder", valor=circulos_novos * extra_circ,
                )

    for h in ficha.habilidades:
        bonus = PODERES_QUE_DAO_MAGIAS.get(h.nome)
        if bonus:
            calc.adicionar_bonus(fonte=f"Poder: {h.nome}", categoria="Poder", valor=bonus)

    return calc.total, calc


def _magias_classe_ate_nivel(classe_nome: str, subclasse: str, nivel: int) -> int:
    """Quantidade de magias concedidas pela progressão da classe até o nível informado."""
    if nivel <= 0:
        return 0
    regra = REGRAS_MAGIAS_CONHECIDAS.get(classe_nome or "")
    if not regra:
        return 0
    regra_sub = REGRAS_MAGIAS_POR_SUBCLASSE.get((subclasse or "").strip(), {})
    total = int(regra["inicial"]) + int(regra_sub.get("inicial_extra", 0))
    if regra_sub.get("aprende_apenas_niveis_impares"):
        total += len(range(3, nivel + 1, 2))
    elif regra.get("aprende_apenas_niveis_pares"):
        total += nivel // 2
    else:
        total += (nivel - 1) * int(regra.get("por_nivel", 1))
    extra_circ = int(regra_sub.get("extra_por_circulo_novo", 0))
    if extra_circ:
        progressao = PROGRESSAO_CIRCULOS_POR_CLASSE.get(classe_nome or "", {})
        circulos_novos = len([n for n, c in progressao.items() if c >= 2 and nivel >= n])
        total += circulos_novos * extra_circ
    return total


def calcular_limite_magias_por_circulo(ficha: Personagem) -> dict[int, int]:
    """Trava T20 por círculo somando todas as classes conjuradoras da ficha
    (+ bônus de poderes extras como Conhecimento Mágico uma única vez nos círculos abertos)."""
    classes_conj = [
        c for c in (ficha.classes or [])
        if (c.nome or "") in REGRAS_MAGIAS_CONHECIDAS
        and PROGRESSAO_CIRCULOS_POR_CLASSE.get(c.nome or "", {})
    ]
    if not classes_conj:
        return {}

    bonus_poderes = sum(
        int(PODERES_QUE_DAO_MAGIAS.get(h.nome, 0))
        for h in (ficha.habilidades or [])
    )

    limites: dict[int, int] = {2: 0, 3: 0, 4: 0, 5: 0}
    desbloqueado: set[int] = set()
    for c_conj in classes_conj:
        classe_nome = c_conj.nome or ""
        nivel = int(c_conj.nivel or 1)
        subclasse = (c_conj.subclasse or "").strip()
        progressao = PROGRESSAO_CIRCULOS_POR_CLASSE.get(classe_nome, {})
        total_classe_atual = _magias_classe_ate_nivel(classe_nome, subclasse, nivel)
        for niv_desb, circ in sorted(progressao.items()):
            if circ < 2 or circ not in limites:
                continue
            if nivel >= niv_desb:
                desbloqueado.add(circ)
                antes = _magias_classe_ate_nivel(classe_nome, subclasse, niv_desb - 1)
                limites[circ] += max(0, total_classe_atual - antes)

    for circ in desbloqueado:
        limites[circ] += bonus_poderes
    return limites


def validar_magias_conhecidas(ficha: Personagem) -> Personagem:
    """Grava o limite de magias escolhidas (total e por círculo) na ficha."""
    limite, calc = calcular_limite_magias_conhecidas(ficha)
    ficha.combate.limite_magias = limite
    ficha.combate.magias_calc = calc
    ficha.combate.limite_magias_por_circulo = calcular_limite_magias_por_circulo(ficha)
    if limite is not None:
        manuais = [
            m for m in ficha.combate.magias
            if not str(m.fonte or "").startswith("Habilidade:")
        ]
        if len(manuais) > limite:
            logger.warning(
                f"📖 Grimório com {len(manuais)} magias escolhidas acima do limite {limite}"
            )
    return ficha


# 🆕 LOTE R5 — Tabela 4-1: Custo de Magias por círculo
CUSTO_POR_CIRCULO = {1: 1, 2: 3, 3: 6, 4: 10, 5: 15}


def sincronizar_magias_raciais(ficha: Personagem):
    """Lote R5: injeta no Grimório as magias concedidas por habilidades
    raciais (magia_adicional fixa e magia_adicional_escolha) e por poderes
    concedidos com escolha de magia (Centelha Mágica), removendo as que
    não valem mais após troca de escolha."""
    from ..models import Magia as MagiaModel
    try:
        from ..dados_magias import DADOS_MAGIAS
    except Exception:
        DADOS_MAGIAS = {}

    desejadas_raciais: Dict[str, tuple] = {}
    desejadas_poderes: Dict[str, tuple] = {}
    for hab in ficha.habilidades:
        ef = hab.efeitos or {}
        esc = hab.escolhas_aplicadas or {}
        ma = ef.get("magia_adicional")
        if isinstance(ma, dict) and ma.get("nome"):
            desejadas_raciais[ma["nome"]] = (hab.nome, ma.get("atributo", ""))
        mae = ef.get("magia_adicional_escolha")
        if isinstance(mae, dict):
            qtd = int(mae.get("quantidade", 1))
            for i in range(qtd):
                escolha = esc.get(f"magia_{i}")
                if isinstance(escolha, str) and escolha:
                    desejadas_raciais[escolha] = (hab.nome, mae.get("atributo", ""))
        if ef.get("magia_concedida_escolha_1_circulo") or (hab.nome or "") == "Centelha Mágica":
            escolha_cm = esc.get("magia_1") or esc.get("magia") or esc.get("magia_escolhida")
            if isinstance(escolha_cm, str) and escolha_cm.strip():
                desejadas_poderes[escolha_cm.strip()] = (hab.nome or "Centelha Mágica", "")

    # Remove magias automáticas que não valem mais (troca de escolha ou remoção do poder)
    ficha.combate.magias = [
        m for m in ficha.combate.magias
        if not (
            ((m.fonte_origem or "").startswith("Racial:") and m.nome not in desejadas_raciais)
            or ((m.fonte_origem or "") == "Poder: Centelha Mágica" and m.nome not in desejadas_poderes)
        )
    ]
    existentes = {m.nome for m in ficha.combate.magias}

    def _injetar(mapa: dict, prefixo: str):
        for nome, (fonte_hab, attr) in mapa.items():
            if nome in existentes:
                continue
            dados = DADOS_MAGIAS.get(nome) or {}
            circ_raw = dados.get("circulo", 1)
            circ = int(circ_raw) if str(circ_raw).isdigit() else 1
            ficha.combate.magias.append(MagiaModel(
                nome=nome,
                circulo=circ,
                escola=dados.get("escola", ""),
                tipo=dados.get("tipo", "Universal"),
                execucao=dados.get("execucao", ""),
                alcance=dados.get("alcance", ""),
                alvo=dados.get("alvo", ""),
                duracao=dados.get("duracao", ""),
                resistencia=dados.get("resistencia", ""),
                custo_pm=CUSTO_POR_CIRCULO.get(circ, 1),
                descricao=dados.get("descricao", ""),
                atributo_chave=attr or dados.get("atributo_chave", ""),
                fonte_origem=f"{prefixo}: {fonte_hab}",
                isento_armadura=True,
            ))
            existentes.add(nome)

    _injetar(desejadas_raciais, "Racial")
    _injetar(desejadas_poderes, "Poder")
    logger.info(f"[R5] Magias raciais/concedidas sincronizadas: {[m.nome for m in ficha.combate.magias if (m.fonte_origem or '').startswith(('Racial:', 'Poder:'))]}")
