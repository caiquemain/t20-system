#!/usr/bin/env python3
"""Empacota t20-roll20-bridge/ em frontend/public/t20-roll20-bridge.zip para download direto no app."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT, "t20-roll20-bridge")
OUT_ZIP_CHROME = os.path.join(ROOT, "frontend", "public", "t20-roll20-bridge.zip")
OUT_ZIP_FIREFOX = os.path.join(ROOT, "frontend", "public", "t20-roll20-bridge-firefox.zip")

SHARED_FILES = [
    "background.js",
    "content-t20system.js",
    "content-roll20.js",
    "roll20-mana-watcher.js",
    "icons/icon16.png",
    "icons/icon48.png",
    "icons/icon128.png",
]


def empacotar(out_zip: str, manifest_src: str, prefixo_pasta: str) -> None:
    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        manifest_full = os.path.join(EXT_DIR, manifest_src)
        if not os.path.isfile(manifest_full):
            raise FileNotFoundError(f"Manifest ausente: {manifest_full}")
        arc_manifest = os.path.join(prefixo_pasta, "manifest.json") if prefixo_pasta else "manifest.json"
        zf.write(manifest_full, arcname=arc_manifest)

        for rel in SHARED_FILES:
            full = os.path.join(EXT_DIR, rel)
            if not os.path.isfile(full):
                raise FileNotFoundError(f"Arquivo ausente na extensão: {full}")
            arc = os.path.join(prefixo_pasta, rel) if prefixo_pasta else rel
            zf.write(full, arcname=arc)
    print(f"Pacote gerado: {out_zip} ({os.path.getsize(out_zip):,} bytes)")


# Chrome / Edge / Brave / Opera: pasta raiz t20-roll20-bridge/ para extrair e "Carregar sem compactação"
empacotar(OUT_ZIP_CHROME, "manifest.json", "t20-roll20-bridge")

# Mozilla Firefox: manifest.json na raiz do ZIP (pode ser carregado direto em about:debugging sem extrair)
empacotar(OUT_ZIP_FIREFOX, "manifest.firefox.json", "")
