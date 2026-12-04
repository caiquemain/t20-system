"""Gerador nativo de ficha editável em formato LibreOffice Writer (.odt — ODF 1.2).

Layout dinâmico com tema Tormenta20 (carmesim, dourado e creme suave):
- Modo Completo (padrão) ou Modo 2 Páginas (compacto=True, otimizado para impressão frente e verso)
- Banner hero com retrato embutido (base64 ou URL externa)
- Cards limpos de PV, PM, Defesa e Combate/Magia (sem marcações de cálculo)
- Barra de Atributos em 6 colunas
- Perícias em 2 colunas (Perícia | Attr | Total)
- Ataques, Equipamentos (com Material Especial, Melhorias, Encantos e sub-escolhas)
- Habilidades & Poderes
- Grimório dinâmico (omitido automaticamente quando o personagem não conjura)
- Quadro pautado de Anotações de Sessão + Descrição
"""
import base64
from datetime import datetime
from io import BytesIO
import logging
import math
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

from .dados_pericias import DADOS_PERICIAS
from .models import Personagem
from .regras import atualizar_ficha
from .regras.custo_magia import calcular_limite_pm_magia, obter_atributo_chave_magia

logger = logging.getLogger(__name__)

ODT_MIMETYPE = "application/vnd.oasis.opendocument.text"

_NS_OFFICE = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"
_NS_STYLE = "urn:oasis:names:tc:opendocument:xmlns:style:1.0"
_NS_TEXT = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
_NS_TABLE = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
_NS_FO = "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
_NS_SVG = "urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"
_NS_DRAW = "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"
_NS_XLINK = "http://www.w3.org/1999/xlink"
_NS_DC = "http://purl.org/dc/elements/1.1/"
_NS_META = "urn:oasis:names:tc:opendocument:xmlns:meta:1.0"
_NS_MANIFEST = "urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"

_ATTR_SHORT = {
    "forca": "FOR",
    "destreza": "DES",
    "constituicao": "CON",
    "inteligencia": "INT",
    "sabedoria": "SAB",
    "carisma": "CAR",
    "for": "FOR",
    "des": "DES",
    "con": "CON",
    "int": "INT",
    "sab": "SAB",
    "car": "CAR",
}

_DATA_URI_RE = re.compile(r"^data:image/(png|jpeg|jpg|webp|gif);base64,(.+)$", re.IGNORECASE | re.DOTALL)


def _q(ns: str, tag: str) -> str:
    return f"{{{ns}}}{tag}"


def _fmt_mod(val: int | float | None) -> str:
    v = int(val or 0)
    return f"+{v}" if v > 0 else str(v)


def _truncar(texto: str, limite: int) -> str:
    txt = " ".join(str(texto or "").split())
    if len(txt) <= limite:
        return txt
    return txt[: max(1, limite - 1)].rstrip() + "…"


def _formatar_classes(ficha: Personagem) -> str:
    classes = ficha.classes or []
    if not classes:
        return "—"
    if len(classes) == 1:
        c = classes[0]
        sub = f" ({c.subclasse})" if c.subclasse else ""
        return f"{c.nome}{sub} — Nível {c.nivel}"
    return " / ".join(f"{c.nome} {c.nivel}" for c in classes)


def _carregar_retrato(imagem_url: str) -> tuple[bytes, str, str] | None:
    """Retorna (bytes, extensao, media_type) para embutir no ODT, ou None."""
    url = (imagem_url or "").strip()
    if not url:
        return None

    m = _DATA_URI_RE.match(url)
    if m:
        ext_raw = m.group(1).lower()
        ext = "jpg" if ext_raw in ("jpg", "jpeg") else ext_raw
        media = f"image/{'jpeg' if ext == 'jpg' else ext}"
        try:
            raw = base64.b64decode(m.group(2), validate=False)
            if 0 < len(raw) <= 2_500_000:
                return raw, ext, media
        except Exception as e:
            logger.warning(f"Falha ao decodificar retrato base64 no ODT: {e}")
        return None

    if url.startswith(("http://", "https://")):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "T20-System-ODT/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                if not ctype.startswith("image/"):
                    return None
                raw = resp.read(2_500_001)
                if not raw or len(raw) > 2_500_000:
                    return None
                ext_map = {
                    "image/jpeg": "jpg",
                    "image/jpg": "jpg",
                    "image/png": "png",
                    "image/webp": "webp",
                    "image/gif": "gif",
                }
                ext = ext_map.get(ctype, "png")
                return raw, ext, ctype
        except Exception as e:
            logger.warning(f"Não foi possível baixar retrato externo para o ODT: {e}")
    return None


def _formatar_nome_equipamento(eq) -> str:
    opcs = getattr(eq, "opcoes_melhorias", None) or {}
    fmt = lambda n: f"{n}: {opcs[n]}" if opcs.get(n) else n
    partes = []
    mat = (getattr(eq, "material_especial", None) or "").strip()
    if mat:
        partes.append(mat)
    mels = [fmt(m) for m in (getattr(eq, "melhorias", None) or []) if m != "Material especial"]
    if mels:
        partes.extend(mels)
    encs = [fmt(e) for e in (getattr(eq, "encantos", None) or [])]
    if encs:
        partes.extend(encs)
    nome = eq.nome or "Item"
    return f"{nome} [{', '.join(partes)}]" if partes else nome


def gerar_odt_bytes(personagem: Personagem, compacto: bool = False) -> bytes:
    """Gera um documento LibreOffice Writer (.odt) ODF 1.2 com tema Tormenta20, dinâmico e editável.

    Args:
        personagem: ficha do personagem.
        compacto: quando True, organiza o layout em 2 páginas (Pág. 1 Combate/Perícias,
            Pág. 2 Habilidades/Equipamentos/Grimório/Anotações) para fichas grandes.
    """
    ficha = personagem.model_copy(deep=True)
    pv_atual_orig = ficha.status.pv.atual
    pm_atual_orig = ficha.status.pm.atual
    try:
        atualizar_ficha(ficha)
        if 0 < pv_atual_orig <= ficha.status.pv.maximo:
            ficha.status.pv.atual = pv_atual_orig
        if 0 < pm_atual_orig <= ficha.status.pm.maximo:
            ficha.status.pm.atual = pm_atual_orig
    except Exception as e:
        logger.warning(f"Não foi possível recalcular a ficha completa para o ODT: {e}")

    for prefix, uri in [
        ("office", _NS_OFFICE),
        ("style", _NS_STYLE),
        ("text", _NS_TEXT),
        ("table", _NS_TABLE),
        ("fo", _NS_FO),
        ("svg", _NS_SVG),
        ("draw", _NS_DRAW),
        ("xlink", _NS_XLINK),
        ("dc", _NS_DC),
        ("meta", _NS_META),
        ("manifest", _NS_MANIFEST),
    ]:
        ET.register_namespace(prefix, uri)

    retrato_info = _carregar_retrato(getattr(ficha.cabecalho, "imagem_url", "") or "")
    retrato_path = f"Pictures/retrato.{retrato_info[1]}" if retrato_info else None

    # Dimensões dinâmicas conforme modo (Normal vs 2 Páginas)
    margem_pag = "0.8cm" if compacto else "1.2cm"
    largura_util = 19.4 if compacto else 18.6  # A4 = 21.0cm
    pad_cell = "0.05cm" if compacto else "0.09cm"
    pad_card = "0.08cm" if compacto else "0.14cm"
    pad_th = "0.06cm" if compacto else "0.1cm"
    mb_tbl = "0.14cm" if compacto else "0.22cm"
    retrato_dim = "2.1cm" if compacto else "2.8cm"

    # ── content.xml ──────────────────────────────────────────────────
    doc = ET.Element(
        _q(_NS_OFFICE, "document-content"),
        {_q(_NS_OFFICE, "version"): "1.2"},
    )
    auto_styles = ET.SubElement(doc, _q(_NS_OFFICE, "automatic-styles"))

    def add_p_style(
        name: str,
        size: str = "9pt",
        bold: bool = False,
        italic: bool = False,
        color: str = "#22252A",
        align: str = "start",
        margin_top: str = "0.02cm",
        margin_bottom: str = "0.02cm",
        bg: str | None = None,
        border_bottom: str | None = None,
        padding: str | None = None,
        break_before: str | None = None,
    ):
        st = ET.SubElement(
            auto_styles,
            _q(_NS_STYLE, "style"),
            {_q(_NS_STYLE, "name"): name, _q(_NS_STYLE, "family"): "paragraph"},
        )
        p_props: dict[str, str] = {
            _q(_NS_FO, "text-align"): align,
            _q(_NS_FO, "margin-top"): margin_top,
            _q(_NS_FO, "margin-bottom"): margin_bottom,
        }
        if bg:
            p_props[_q(_NS_FO, "background-color")] = bg
        if border_bottom:
            p_props[_q(_NS_FO, "border-bottom")] = border_bottom
        if padding:
            p_props[_q(_NS_FO, "padding")] = padding
        if break_before:
            p_props[_q(_NS_FO, "break-before")] = break_before
        ET.SubElement(st, _q(_NS_STYLE, "paragraph-properties"), p_props)
        t_props: dict[str, str] = {
            _q(_NS_FO, "font-family"): "Liberation Sans",
            _q(_NS_FO, "font-size"): size,
            _q(_NS_FO, "color"): color,
        }
        if bold:
            t_props[_q(_NS_FO, "font-weight")] = "bold"
        if italic:
            t_props[_q(_NS_FO, "font-style")] = "italic"
        ET.SubElement(st, _q(_NS_STYLE, "text-properties"), t_props)

    def add_cell_style(
        name: str,
        bg: str = "#FFFFFF",
        border: str = "0.5pt solid #D6C7B2",
        padding: str = "0.09cm",
        valign: str = "middle",
    ):
        st = ET.SubElement(
            auto_styles,
            _q(_NS_STYLE, "style"),
            {_q(_NS_STYLE, "name"): name, _q(_NS_STYLE, "family"): "table-cell"},
        )
        ET.SubElement(
            st,
            _q(_NS_STYLE, "table-cell-properties"),
            {
                _q(_NS_FO, "background-color"): bg,
                _q(_NS_FO, "border"): border,
                _q(_NS_FO, "padding"): padding,
                _q(_NS_STYLE, "vertical-align"): valign,
            },
        )

    col_styles_criados: set[str] = set()

    def col_style_for(width_cm: float) -> str:
        cname = f"W_{int(round(width_cm * 100))}"
        if cname not in col_styles_criados:
            col_styles_criados.add(cname)
            st = ET.SubElement(
                auto_styles,
                _q(_NS_STYLE, "style"),
                {_q(_NS_STYLE, "name"): cname, _q(_NS_STYLE, "family"): "table-column"},
            )
            ET.SubElement(
                st,
                _q(_NS_STYLE, "table-column-properties"),
                {_q(_NS_STYLE, "column-width"): f"{width_cm:.2f}cm"},
            )
        return cname

    # Estilo da tabela
    st_tbl = ET.SubElement(
        auto_styles,
        _q(_NS_STYLE, "style"),
        {_q(_NS_STYLE, "name"): "TblFull", _q(_NS_STYLE, "family"): "table"},
    )
    ET.SubElement(
        st_tbl,
        _q(_NS_STYLE, "table-properties"),
        {
            _q(_NS_STYLE, "width"): f"{largura_util:.2f}cm",
            _q(_NS_TABLE, "align"): "margins",
            _q(_NS_FO, "margin-bottom"): mb_tbl,
        },
    )

    # Estilo de frame do retrato
    st_fr = ET.SubElement(
        auto_styles,
        _q(_NS_STYLE, "style"),
        {_q(_NS_STYLE, "name"): "FrRetrato", _q(_NS_STYLE, "family"): "graphic"},
    )
    ET.SubElement(
        st_fr,
        _q(_NS_STYLE, "graphic-properties"),
        {
            _q(_NS_FO, "border"): "1.5pt solid #C89B3C",
            _q(_NS_STYLE, "vertical-pos"): "middle",
            _q(_NS_STYLE, "vertical-rel"): "baseline",
        },
    )

    # Paleta Tormenta20
    CRIMSON = "#8B1A1A"
    CRIMSON_DARK = "#5E1111"
    GOLD = "#C89B3C"
    CREAM = "#FBF7EF"
    CREAM_ALT = "#F4ECE0"
    SLATE = "#1F242D"
    MUTED = "#5C6370"

    # Parágrafos (escala ajustada no modo 2 páginas)
    add_p_style("HeroNome", size="15pt" if compacto else "18pt", bold=True, color="#FFFFFF", margin_bottom="0.04cm")
    add_p_style("HeroSub", size="9pt" if compacto else "10pt", bold=True, color="#F3D68A", margin_bottom="0.05cm")
    add_p_style("HeroMeta", size="7.6pt" if compacto else "8.5pt", color="#F5EFE6")
    add_p_style(
        "Secao",
        size="9pt" if compacto else "10.5pt",
        bold=True,
        color="#FFFFFF",
        bg=CRIMSON,
        border_bottom=f"1.5pt solid {GOLD}",
        padding="0.06cm" if compacto else "0.1cm",
        margin_top="0.14cm" if compacto else "0.26cm",
        margin_bottom="0.07cm" if compacto else "0.12cm",
    )
    add_p_style(
        "SecaoPag2",
        size="9pt" if compacto else "10.5pt",
        bold=True,
        color="#FFFFFF",
        bg=CRIMSON,
        border_bottom=f"1.5pt solid {GOLD}",
        padding="0.06cm" if compacto else "0.1cm",
        margin_top="0.04cm",
        margin_bottom="0.07cm" if compacto else "0.12cm",
        break_before="page",
    )
    add_p_style("CardLbl", size="7pt" if compacto else "7.5pt", bold=True, color=CRIMSON, align="center")
    add_p_style("CardVal", size="11.5pt" if compacto else "13.5pt", bold=True, color=SLATE, align="center")
    add_p_style("CardSub", size="7pt" if compacto else "7.5pt", color=MUTED, align="center")
    add_p_style("Th", size="7.3pt" if compacto else "8pt", bold=True, color="#FFFFFF", align="start")
    add_p_style("ThC", size="7.3pt" if compacto else "8pt", bold=True, color="#FFFFFF", align="center")
    add_p_style("Td", size="7.2pt" if compacto else "8.2pt", color=SLATE)
    add_p_style("TdB", size="7.2pt" if compacto else "8.2pt", bold=True, color=SLATE)
    add_p_style("TdC", size="7.2pt" if compacto else "8.2pt", color=SLATE, align="center")
    add_p_style("TdCB", size="7.2pt" if compacto else "8.2pt", bold=True, color=CRIMSON, align="center")
    add_p_style("TdMuted", size="7.2pt" if compacto else "7.8pt", italic=True, color=MUTED)
    add_p_style("NotaLinha", size="7.5pt" if compacto else "8.5pt", color=SLATE, margin_top="0.03cm", margin_bottom="0.03cm")
    add_p_style(
        "NotaPauta",
        size="7.5pt" if compacto else "8.5pt",
        color="#BDB3A3",
        border_bottom="0.5pt dotted #C7B9A5",
        margin_top="0.08cm" if compacto else "0.12cm",
        margin_bottom="0.08cm" if compacto else "0.12cm",
    )
    add_p_style("Rodape", size="6.8pt" if compacto else "7.5pt", italic=True, color=MUTED, align="center", margin_top="0.14cm")

    # Células
    add_cell_style("CHeroImg", bg=CRIMSON_DARK, border=f"1.5pt solid {GOLD}", padding="0.08cm" if compacto else "0.12cm")
    add_cell_style("CHeroTxt", bg=CRIMSON, border=f"1.5pt solid {GOLD}", padding="0.12cm" if compacto else "0.2cm")
    add_cell_style("CCard", bg=CREAM, border=f"1pt solid {GOLD}", padding=pad_card)
    add_cell_style("CAttr", bg=CREAM, border=f"1pt solid {CRIMSON}", padding="0.07cm" if compacto else "0.12cm")
    add_cell_style("CTh", bg=CRIMSON_DARK, border=f"0.6pt solid {GOLD}", padding=pad_th)
    add_cell_style("CTd", bg="#FFFFFF", border="0.5pt solid #DFD3C3", padding=pad_cell)
    add_cell_style("CTdAlt", bg=CREAM, border="0.5pt solid #DFD3C3", padding=pad_cell)
    add_cell_style("CTdTreino", bg=CREAM_ALT, border="0.5pt solid #D4B98C", padding=pad_cell)
    add_cell_style("CNotaBox", bg=CREAM, border=f"1pt solid {GOLD}", padding="0.12cm" if compacto else "0.2cm", valign="top")

    body = ET.SubElement(doc, _q(_NS_OFFICE, "body"))
    text_el = ET.SubElement(body, _q(_NS_OFFICE, "text"))

    def add_p(parent, texto: str, style_name: str = "Td"):
        p = ET.SubElement(parent, _q(_NS_TEXT, "p"), {_q(_NS_TEXT, "style-name"): style_name})
        p.text = str(texto)
        return p

    quebra_pag2_usada = False

    def add_secao(titulo: str, iniciar_pag2: bool = False):
        nonlocal quebra_pag2_usada
        if iniciar_pag2 and compacto and not quebra_pag2_usada:
            quebra_pag2_usada = True
            add_p(text_el, titulo, "SecaoPag2")
        else:
            add_p(text_el, titulo, "Secao")

    def nova_tabela(proporcoes: list[float], name: str):
        soma = sum(proporcoes) or 1.0
        tbl = ET.SubElement(
            text_el,
            _q(_NS_TABLE, "table"),
            {_q(_NS_TABLE, "name"): name, _q(_NS_TABLE, "style-name"): "TblFull"},
        )
        for prop in proporcoes:
            w = largura_util * (prop / soma)
            ET.SubElement(tbl, _q(_NS_TABLE, "table-column"), {_q(_NS_TABLE, "style-name"): col_style_for(w)})
        return tbl

    def add_row(tbl, celulas: list[tuple[str, str, str]]):
        row = ET.SubElement(tbl, _q(_NS_TABLE, "table-row"))
        for texto, c_style, p_style in celulas:
            cell = ET.SubElement(row, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): c_style})
            for linha in str(texto).split("\n"):
                add_p(cell, linha, p_style)
        return row

    # ── 1. BANNER HERO (COM RETRATO SE DISPONÍVEL) ───────────────────
    cab = ficha.cabecalho
    desc = ficha.descricao
    if retrato_path:
        t_hero = nova_tabela([2.6 if compacto else 3.3, 16.8 if compacto else 15.3], "Hero")
        r_hero = ET.SubElement(t_hero, _q(_NS_TABLE, "table-row"))
        c_img = ET.SubElement(r_hero, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): "CHeroImg"})
        p_img = ET.SubElement(c_img, _q(_NS_TEXT, "p"), {_q(_NS_TEXT, "style-name"): "CardVal"})
        frame = ET.SubElement(
            p_img,
            _q(_NS_DRAW, "frame"),
            {
                _q(_NS_DRAW, "style-name"): "FrRetrato",
                _q(_NS_DRAW, "name"): "RetratoPersonagem",
                _q(_NS_TEXT, "anchor-type"): "as-char",
                _q(_NS_SVG, "width"): retrato_dim,
                _q(_NS_SVG, "height"): retrato_dim,
            },
        )
        ET.SubElement(
            frame,
            _q(_NS_DRAW, "image"),
            {
                _q(_NS_XLINK, "href"): retrato_path,
                _q(_NS_XLINK, "type"): "simple",
                _q(_NS_XLINK, "show"): "embed",
                _q(_NS_XLINK, "actuate"): "onLoad",
            },
        )
        c_txt = ET.SubElement(r_hero, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): "CHeroTxt"})
    else:
        t_hero = nova_tabela([1], "Hero")
        r_hero = ET.SubElement(t_hero, _q(_NS_TABLE, "table-row"))
        c_txt = ET.SubElement(r_hero, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): "CHeroTxt"})

    add_p(c_txt, cab.nome or "Personagem Sem Nome", "HeroNome")
    add_p(c_txt, _formatar_classes(ficha), "HeroSub")
    meta_1 = (
        f"Raça: {cab.raca or '—'}   •   Origem: {cab.origem or '—'}   •   "
        f"Divindade: {cab.deus or 'Nenhuma'}"
    )
    meta_2 = (
        f"Jogador: {cab.jogador or '—'}   •   Tamanho: {desc.tamanho or 'Médio'}   •   "
        f"XP: {cab.xp.atual if cab.xp else 0}"
    )
    add_p(c_txt, meta_1, "HeroMeta")
    add_p(c_txt, meta_2, "HeroMeta")

    # ── 2. CARDS DE COMBATE LIMPOS (SEM MARCAÇÕES DE CÁLCULO) ────────
    pv = ficha.status.pv
    pm = ficha.status.pm
    defesa_obj = ficha.status.defesa
    defesa_total = int(getattr(defesa_obj, "total", defesa_obj) or 10)
    desl = ficha.status.deslocamento
    ini = ficha.pericias.get("Iniciativa")
    ini_val = _fmt_mod(ini.total if ini else 0)
    circ_max = int(ficha.combate.circulo_maximo or 0)
    eh_conjurador = circ_max > 0 or bool(ficha.combate.magias)

    def _limite_pm_int() -> int:
        res = calcular_limite_pm_magia(ficha)
        if isinstance(res, dict):
            return int(res.get("limite", 0) or 0)
        return int(res or 0)

    t_cards = nova_tabela([1, 1, 1, 1], "CardsCombate")
    r_cards = ET.SubElement(t_cards, _q(_NS_TABLE, "table-row"))

    def add_metric_card(titulo: str, valor: str, sub: str = ""):
        c = ET.SubElement(r_cards, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): "CCard"})
        add_p(c, titulo, "CardLbl")
        add_p(c, valor, "CardVal")
        if sub:
            add_p(c, sub, "CardSub")

    add_metric_card("PONTOS DE VIDA", f"{pv.atual} / {pv.maximo}")
    add_metric_card("PONTOS DE MANA", f"{pm.atual} / {pm.maximo}")
    rd_dict = getattr(ficha.status, "rd", None)
    rd_str = ", ".join(f"{k} {v}" for k, v in rd_dict.items()) if isinstance(rd_dict, dict) and rd_dict else ""
    add_metric_card("DEFESA", str(defesa_total), f"RD: {rd_str}" if rd_str else f"Deslocamento: {desl}m")
    if eh_conjurador:
        lim_pm = _limite_pm_int()
        add_metric_card(
            "MAGIA & INICIATIVA",
            f"CD {int(ficha.combate.cd_magias or 10)}",
            f"Limite {lim_pm} PM  •  Inic {ini_val}",
        )
    else:
        add_metric_card("INICIATIVA & DESLOC.", ini_val, f"{desl}m ({int(desl // 1.5)}q)")

    # ── 3. ATRIBUTOS ─────────────────────────────────────────────────
    add_secao("ATRIBUTOS")
    t_attr = nova_tabela([1, 1, 1, 1, 1, 1], "Atributos")
    r_attr = ET.SubElement(t_attr, _q(_NS_TABLE, "table-row"))
    for campo, sigla in [
        ("forca", "FOR"),
        ("destreza", "DES"),
        ("constituicao", "CON"),
        ("inteligencia", "INT"),
        ("sabedoria", "SAB"),
        ("carisma", "CAR"),
    ]:
        val = int(getattr(ficha.atributos, campo, 0) or 0)
        c = ET.SubElement(r_attr, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): "CAttr"})
        add_p(c, sigla, "CardLbl")
        add_p(c, _fmt_mod(val), "CardVal")

    # ── 4. ATAQUES (DINÂMICO: SÓ SE HOUVER) ──────────────────────────
    ataques = ficha.combate.ataques or []
    if ataques:
        add_secao("ATAQUES")
        t_atq = nova_tabela([4.8, 1.7, 2.8, 1.9, 3.4, 4.0], "Ataques")
        add_row(
            t_atq,
            [
                ("Arma / Ataque", "CTh", "Th"),
                ("Acerto", "CTh", "ThC"),
                ("Dano", "CTh", "ThC"),
                ("Crítico", "CTh", "ThC"),
                ("Tipo / Alcance", "CTh", "ThC"),
                ("Especial", "CTh", "Th"),
            ],
        )
        for idx, at in enumerate(ataques):
            cs = "CTdAlt" if idx % 2 else "CTd"
            tipo_alc = " / ".join(x for x in [at.tipo, at.alcance] if x and x != "-") or "—"
            esp_txt = _truncar(at.especial or "—", 60) if compacto else str(at.especial or "—")
            add_row(
                t_atq,
                [
                    (at.nome or "Ataque", cs, "TdB"),
                    (str(at.bonus_ataque or "+0"), cs, "TdCB"),
                    (str(at.dano or "—"), cs, "TdC"),
                    (str(at.critico or "20/x2"), cs, "TdC"),
                    (tipo_alc, cs, "TdC"),
                    (esp_txt, cs, "Td"),
                ],
            )

    # ── 5. PERÍCIAS EM 2 COLUNAS LIMPAS (SEM COLUNA DE CÁLCULO "OUT") ─
    add_secao("PERÍCIAS  (● = Treinada)")
    pericias_dict = ficha.pericias or {}
    nomes_pericias = sorted(set(list(DADOS_PERICIAS.keys()) + list(pericias_dict.keys())))
    metade = math.ceil(len(nomes_pericias) / 2)
    col_esq = nomes_pericias[:metade]
    col_dir = nomes_pericias[metade:]

    t_per = nova_tabela([6.2, 1.4, 1.7, 6.2, 1.4, 1.7], "Pericias")
    add_row(
        t_per,
        [
            ("Perícia", "CTh", "Th"),
            ("Attr", "CTh", "ThC"),
            ("Total", "CTh", "ThC"),
            ("Perícia", "CTh", "Th"),
            ("Attr", "CTh", "ThC"),
            ("Total", "CTh", "ThC"),
        ],
    )

    def _celulas_pericia(nome: str | None) -> list[tuple[str, str, str]]:
        if not nome:
            return [("", "CTd", "Td"), ("", "CTd", "TdC"), ("", "CTd", "TdC")]
        p = pericias_dict.get(nome)
        meta = DADOS_PERICIAS.get(nome, {})
        attr_key = (
            (getattr(p, "atributo_usado", None) or getattr(p, "atributo", None))
            if p
            else None
        ) or meta.get("atributo", "inteligencia")
        sigla = _ATTR_SHORT.get(attr_key, attr_key[:3].upper())
        treinada = bool(p and (p.treino or 0) > 0)
        total = int(p.total) if p else 0
        cs = "CTdTreino" if treinada else "CTd"
        marc = "● " if treinada else "○ "
        return [
            (f"{marc}{nome}", cs, "TdB" if treinada else "Td"),
            (sigla, cs, "TdC"),
            (_fmt_mod(total), cs, "TdCB" if treinada else "TdC"),
        ]

    for i in range(metade):
        n_esq = col_esq[i]
        n_dir = col_dir[i] if i < len(col_dir) else None
        add_row(t_per, _celulas_pericia(n_esq) + _celulas_pericia(n_dir))

    # ── 6. EQUIPAMENTOS (NA PÁG. 1 NO MODO 2 PÁG. PARA EQUILIBRAR) ───
    def _render_equipamentos():
        equips = ficha.inventario.equipamentos or []
        din = ficha.inventario.dinheiro
        carga_atual = ficha.inventario.carga_total
        carga_max = ficha.inventario.carga_maxima
        add_secao(
            f"EQUIPAMENTOS  •  Carga: {carga_atual:g} / {carga_max:g} esp.  •  "
            f"TO {din.to} | T$ {din.tp} | TC {din.tl}",
            iniciar_pag2=False,
        )
        if equips:
            if compacto:
                t_eq = nova_tabela([13.2, 1.6, 1.8, 2.8], "Equipamentos")
                add_row(
                    t_eq,
                    [
                        ("Item (Material / Melhorias / Encantos)", "CTh", "Th"),
                        ("Qtd", "CTh", "ThC"),
                        ("Esp.", "CTh", "ThC"),
                        ("Status", "CTh", "ThC"),
                    ],
                )
                for idx, eq in enumerate(equips):
                    cs = "CTdAlt" if idx % 2 else "CTd"
                    nome_fmt = _formatar_nome_equipamento(eq)
                    status_eq = "Equipado" if eq.equipado else "Guardado"
                    add_row(
                        t_eq,
                        [
                            (nome_fmt, cs, "TdB" if eq.equipado else "Td"),
                            (str(eq.qtd), cs, "TdC"),
                            (f"{eq.espaco:g}", cs, "TdC"),
                            (status_eq, cs, "TdCB" if eq.equipado else "TdC"),
                        ],
                    )
            else:
                t_eq = nova_tabela([10.0, 1.5, 1.5, 2.2, 3.4], "Equipamentos")
                add_row(
                    t_eq,
                    [
                        ("Item (Material / Melhorias / Encantos)", "CTh", "Th"),
                        ("Qtd", "CTh", "ThC"),
                        ("Esp.", "CTh", "ThC"),
                        ("Status", "CTh", "ThC"),
                        ("Observações", "CTh", "Th"),
                    ],
                )
                for idx, eq in enumerate(equips):
                    cs = "CTdAlt" if idx % 2 else "CTd"
                    nome_fmt = _formatar_nome_equipamento(eq)
                    status_eq = "Equipado" if eq.equipado else "Guardado"
                    add_row(
                        t_eq,
                        [
                            (nome_fmt, cs, "TdB" if eq.equipado else "Td"),
                            (str(eq.qtd), cs, "TdC"),
                            (f"{eq.espaco:g}", cs, "TdC"),
                            (status_eq, cs, "TdCB" if eq.equipado else "TdC"),
                            (eq.descricao or "—", cs, "Td"),
                        ],
                    )
        else:
            add_p(text_el, "Nenhum equipamento cadastrado na mochila.", "TdMuted")

    if compacto:
        _render_equipamentos()

    # ── 7. HABILIDADES & PODERES (INICIA PÁGINA 2 NO MODO COMPACTO) ───
    habs = ficha.habilidades or []
    if habs:
        add_secao(f"HABILIDADES & PODERES ({len(habs)})", iniciar_pag2=True)
        if compacto:
            # 3 colunas quando há muitas habilidades (>14), senão 2 colunas — 1 parágrafo compacto por célula
            n_cols = 3 if len(habs) > 14 else 2
            max_chars = 72 if n_cols == 3 else 100
            linhas_h = math.ceil(len(habs) / n_cols)
            t_hab = nova_tabela([1] * n_cols, "Habilidades")
            for i in range(linhas_h):
                cs = "CTdAlt" if i % 2 else "CTd"
                row = ET.SubElement(t_hab, _q(_NS_TABLE, "table-row"))
                for col_idx in range(n_cols):
                    pos = i + col_idx * linhas_h
                    cell = ET.SubElement(row, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): cs})
                    if pos < len(habs):
                        hx = habs[pos]
                        resumo = _truncar(hx.descricao or "", max_chars)
                        txt_unido = f"{hx.nome}: {resumo}" if resumo else hx.nome
                        add_p(cell, txt_unido, "Td")
                    else:
                        add_p(cell, "", "Td")
        else:
            t_hab = nova_tabela([4.5, 14.1], "Habilidades")
            add_row(t_hab, [("Habilidade / Fonte", "CTh", "Th"), ("Descrição", "CTh", "Th")])
            for idx, h in enumerate(habs):
                cs = "CTdAlt" if idx % 2 else "CTd"
                sub = " · ".join(x for x in [h.tipo, h.fonte] if x)
                cab_hab = f"{h.nome}\n({sub})" if sub else h.nome
                add_row(t_hab, [(cab_hab, cs, "TdB"), (h.descricao or "—", cs, "Td")])

    if not compacto:
        _render_equipamentos()

    # ── 8. GRIMÓRIO DINÂMICO (SÓ PARA CONJURADORES) ──────────────────
    magias = ficha.combate.magias or []
    if eh_conjurador:
        attr_chave = obter_atributo_chave_magia(ficha) or "—"
        lim_pm = _limite_pm_int()
        add_secao(
            f"GRIMÓRIO  •  Círculo Máx: {circ_max}º  •  "
            f"Atributo-Chave: {attr_chave.upper()}  •  CD {int(ficha.combate.cd_magias or 10)}  •  Limite {lim_pm} PM",
            iniciar_pag2=True,
        )
        if magias:
            magias_ord = sorted(magias, key=lambda m: (int(m.circulo or 1), m.nome or ""))
            if compacto:
                # 2 colunas compactas para caber todas as magias na Página 2
                metade_m = math.ceil(len(magias_ord) / 2)
                t_mag = nova_tabela([1, 1], "Grimorio")
                for i in range(metade_m):
                    cs = "CTdAlt" if i % 2 else "CTd"
                    row = ET.SubElement(t_mag, _q(_NS_TABLE, "table-row"))
                    for col_idx in range(2):
                        pos = i + col_idx * metade_m
                        cell = ET.SubElement(row, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): cs})
                        if pos < len(magias_ord):
                            m = magias_ord[pos]
                            custo = getattr(m, "custo_pm", None) or [0, 1, 3, 6, 10, 15][min(max(int(m.circulo or 1), 1), 5)]
                            meta_m = " · ".join(x for x in [m.execucao, m.alcance, m.resistencia] if x)
                            cab_m = f"{m.nome} ({m.circulo}º · {custo} PM)" + (f" [{meta_m}]" if meta_m else "")
                            add_p(cell, f"{cab_m}: {_truncar(m.descricao or '—', 82)}", "Td")
                        else:
                            add_p(cell, "", "Td")
            else:
                t_mag = nova_tabela([4.2, 4.4, 10.0], "Grimorio")
                add_row(t_mag, [("Magia / Círculo", "CTh", "Th"), ("Detalhes", "CTh", "Th"), ("Descrição", "CTh", "Th")])
                for idx, m in enumerate(magias_ord):
                    cs = "CTdAlt" if idx % 2 else "CTd"
                    custo = getattr(m, "custo_pm", None) or [0, 1, 3, 6, 10, 15][min(max(int(m.circulo or 1), 1), 5)]
                    titulo_m = f"{m.nome}\n({m.circulo}º Círculo · {custo} PM)"
                    det = "\n".join(
                        x
                        for x in [
                            f"Escola: {m.escola}" if m.escola else "",
                            f"Exec: {m.execucao}" if m.execucao else "",
                            f"Alc: {m.alcance}" if m.alcance else "",
                            f"Dur: {m.duracao}" if m.duracao else "",
                            f"Res: {m.resistencia}" if m.resistencia else "",
                        ]
                        if x
                    ) or "—"
                    add_row(t_mag, [(titulo_m, cs, "TdB"), (det, cs, "Td"), (m.descricao or "—", cs, "Td")])
        else:
            add_p(text_el, "Nenhuma magia adicionada ao grimório ainda.", "TdMuted")

    # ── 9. HISTÓRIA / PERSONALIDADE (OMITIDA NO MODO 2 PÁGINAS) ──────
    if not compacto:
        campos_bio = [
            ("Aparência", (desc.aparencia or "").strip()),
            ("Personalidade", (desc.personalidade or "").strip()),
            ("História", (desc.historia or "").strip()),
        ]
        campos_bio = [(rot, txt) for rot, txt in campos_bio if txt]
        if campos_bio:
            add_secao("HISTÓRIA & PERSONALIDADE")
            t_bio = nova_tabela([4.5, 14.1], "Biografia")
            for idx, (rot, txt) in enumerate(campos_bio):
                cs = "CTdAlt" if idx % 2 else "CTd"
                add_row(t_bio, [(rot, cs, "TdB"), (txt, cs, "Td")])

    # ── 10. ANOTAÇÕES DE SESSÃO (SEMPRE PRESENTE E EDITÁVEL) ─────────
    add_secao("ANOTAÇÕES DE SESSÃO", iniciar_pag2=True)
    t_notas = nova_tabela([1], "Anotacoes")
    r_notas = ET.SubElement(t_notas, _q(_NS_TABLE, "table-row"))
    c_notas = ET.SubElement(r_notas, _q(_NS_TABLE, "table-cell"), {_q(_NS_TABLE, "style-name"): "CNotaBox"})
    anot_txt = (desc.anotacoes or "").strip()
    if anot_txt:
        linhas_anot = anot_txt.split("\n")
        if compacto:
            linhas_anot = linhas_anot[:4]
        for linha in linhas_anot:
            add_p(c_notas, linha if linha.strip() else " ", "NotaLinha")
    for _ in range(2 if compacto else 5):
        add_p(c_notas, " ", "NotaPauta")

    # Rodapé
    data_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    modo_lbl = "2 Páginas" if compacto else "Completo"
    add_p(text_el, f"Gerado pelo T20 System ({modo_lbl}) em {data_str} — documento 100% editável", "Rodape")

    # ── styles.xml (A4) ──────────────────────────────────────────────
    styles_doc = ET.Element(
        _q(_NS_OFFICE, "document-styles"),
        {_q(_NS_OFFICE, "version"): "1.2"},
    )
    styles_auto = ET.SubElement(styles_doc, _q(_NS_OFFICE, "automatic-styles"))
    pm_el = ET.SubElement(styles_auto, _q(_NS_STYLE, "page-layout"), {_q(_NS_STYLE, "name"): "pm1"})
    ET.SubElement(
        pm_el,
        _q(_NS_STYLE, "page-layout-properties"),
        {
            _q(_NS_FO, "page-width"): "21.0cm",
            _q(_NS_FO, "page-height"): "29.7cm",
            _q(_NS_FO, "margin-top"): margem_pag,
            _q(_NS_FO, "margin-bottom"): margem_pag,
            _q(_NS_FO, "margin-left"): margem_pag,
            _q(_NS_FO, "margin-right"): margem_pag,
        },
    )
    master_styles = ET.SubElement(styles_doc, _q(_NS_OFFICE, "master-styles"))
    ET.SubElement(
        master_styles,
        _q(_NS_STYLE, "master-page"),
        {_q(_NS_STYLE, "name"): "Standard", _q(_NS_STYLE, "page-layout-name"): "pm1"},
    )

    # ── meta.xml ─────────────────────────────────────────────────────
    meta_doc = ET.Element(_q(_NS_OFFICE, "document-meta"), {_q(_NS_OFFICE, "version"): "1.2"})
    meta_el = ET.SubElement(meta_doc, _q(_NS_OFFICE, "meta"))
    ET.SubElement(meta_el, _q(_NS_DC, "title")).text = f"Ficha T20 — {cab.nome or 'Personagem'}"
    ET.SubElement(meta_el, _q(_NS_META, "generator")).text = "T20 System ODT Exporter v2"

    # ── META-INF/manifest.xml ────────────────────────────────────────
    manifest_doc = ET.Element(_q(_NS_MANIFEST, "manifest"), {_q(_NS_MANIFEST, "version"): "1.2"})
    entries = [
        ("/", ODT_MIMETYPE),
        ("content.xml", "text/xml"),
        ("styles.xml", "text/xml"),
        ("meta.xml", "text/xml"),
    ]
    if retrato_info and retrato_path:
        entries.append((retrato_path, retrato_info[2]))
    for path, mtype in entries:
        ET.SubElement(
            manifest_doc,
            _q(_NS_MANIFEST, "file-entry"),
            {_q(_NS_MANIFEST, "full-path"): path, _q(_NS_MANIFEST, "media-type"): mtype},
        )

    def _to_xml(root: ET.Element) -> bytes:
        return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8")

    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(zipfile.ZipInfo("mimetype"), ODT_MIMETYPE.encode("ascii"), compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/manifest.xml", _to_xml(manifest_doc))
        zf.writestr("meta.xml", _to_xml(meta_doc))
        zf.writestr("styles.xml", _to_xml(styles_doc))
        zf.writestr("content.xml", _to_xml(doc))
        if retrato_info and retrato_path:
            zf.writestr(retrato_path, retrato_info[0])
    return buf.getvalue()
