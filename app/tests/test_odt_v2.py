"""Testes para o exportador ODT v2 (retrato embutido, seções dinâmicas, encantos e anotações)."""
import base64
from io import BytesIO
import xml.etree.ElementTree as ET
import zipfile

from src.models import Atributos, Cabecalho, ClasseInfo, Descricao, Inventario, Item, Personagem
from src.odt_export import ODT_MIMETYPE, gerar_odt_bytes

# PNG 1x1 válido em base64
_PNG_1X1_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def _extrair_texto_odt(odt_bytes: bytes) -> tuple[str, set[str], str]:
    with zipfile.ZipFile(BytesIO(odt_bytes), "r") as zf:
        assert zf.read("mimetype") == ODT_MIMETYPE.encode("ascii")
        nomes = set(zf.namelist())
        content_xml = zf.read("content.xml")
        manifest_xml = zf.read("META-INF/manifest.xml").decode("utf-8")
        root = ET.fromstring(content_xml)
        texto = "\n".join(el.text for el in root.iter() if el.text)
    return texto, nomes, manifest_xml


def test_odt_retrato_embutido_e_anotacoes():
    f = Personagem(
        cabecalho=Cabecalho(
            nome="Lothar",
            raca="Humano",
            origem="Soldado",
            nivel_total=3,
            imagem_url=f"data:image/png;base64,{_PNG_1X1_B64}",
        ),
        classes=[ClasseInfo(nome="Guerreiro", nivel=3, primaria=True)],
        atributos_base=Atributos(forca=3, destreza=1, constituicao=2),
        inventario=Inventario(
            equipamentos=[
                Item(
                    nome="Espada longa",
                    categoria="Arma",
                    equipado=True,
                    material_especial="Mitral",
                    melhorias=["Certeira"],
                    encantos=["Flamejante", "Anticriatura"],
                    opcoes_melhorias={"Anticriatura": "Mortos-vivos"},
                )
            ]
        ),
        descricao=Descricao(anotacoes="Falar com o taverneiro em Valkaria.\nProcurar o mapa."),
    )

    odt_bytes = gerar_odt_bytes(f)
    texto, nomes, manifest = _extrair_texto_odt(odt_bytes)

    assert "Pictures/retrato.png" in nomes
    assert "Pictures/retrato.png" in manifest
    assert "Lothar" in texto
    assert "Espada longa [Mitral, Certeira, Flamejante, Anticriatura: Mortos-vivos]" in texto
    assert "ANOTAÇÕES DE SESSÃO" in texto
    assert "Falar com o taverneiro em Valkaria." in texto
    # Guerreiro puro não conjura -> Grimório omitido dinamicamente
    assert "GRIMÓRIO" not in texto


def test_odt_conjurador_exibe_grimorio_sem_retrato():
    f = Personagem(
        cabecalho=Cabecalho(nome="Elara", raca="Elfo", origem="Estudioso", nivel_total=3),
        classes=[ClasseInfo(nome="Arcanista", nivel=3, subclasse="Mago", primaria=True)],
        atributos_base=Atributos(inteligencia=4),
    )
    odt_bytes = gerar_odt_bytes(f)
    texto, nomes, _ = _extrair_texto_odt(odt_bytes)

    assert not any(n.startswith("Pictures/") for n in nomes)
    assert "GRIMÓRIO" in texto
    assert "ANOTAÇÕES DE SESSÃO" in texto
    assert "Temp: ___" not in texto


def test_odt_modo_2_paginas_e_sem_marcacoes_calculo():
    f = Personagem(
        cabecalho=Cabecalho(nome="Elara", raca="Elfo", origem="Estudioso", nivel_total=8),
        classes=[ClasseInfo(nome="Arcanista", nivel=8, subclasse="Mago", primaria=True)],
        atributos_base=Atributos(inteligencia=4),
        descricao=Descricao(anotacoes="Linha 1\nLinha 2"),
    )
    odt_bytes = gerar_odt_bytes(f, compacto=True)
    with zipfile.ZipFile(BytesIO(odt_bytes), "r") as zf:
        content_raw = zf.read("content.xml").decode("utf-8")
        styles_raw = zf.read("styles.xml").decode("utf-8")

    assert 'break-before="page"' in content_raw
    assert 'margin-top="0.8cm"' in styles_raw
    assert "Temp: ___" not in content_raw
    assert "total=" not in content_raw
    assert "detalhes=" not in content_raw
    assert "{'limite'" not in content_raw
    assert "2 Páginas" in content_raw
