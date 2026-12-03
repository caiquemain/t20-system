#!/usr/bin/env python3
"""Empacota t20-roll20-bridge/ em frontend/public/t20-roll20-bridge.zip para download direto no app."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT, "t20-roll20-bridge")
OUT_ZIP = os.path.join(ROOT, "frontend", "public", "t20-roll20-bridge.zip")

FILES = [
    "manifest.json",
    "background.js",
    "content-t20system.js",
    "content-roll20.js",
    "roll20-mana-watcher.js",
    "icons/icon16.png",
    "icons/icon48.png",
    "icons/icon128.png",
]

os.makedirs(os.path.dirname(OUT_ZIP), exist_ok=True)
with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for rel in FILES:
        full = os.path.join(EXT_DIR, rel)
        if not os.path.isfile(full):
            raise FileNotFoundError(f"Arquivo ausente na extensão: {full}")
        zf.write(full, arcname=os.path.join("t20-roll20-bridge", rel))

print(f"Pacote gerado: {OUT_ZIP} ({os.path.getsize(OUT_ZIP):,} bytes)")
