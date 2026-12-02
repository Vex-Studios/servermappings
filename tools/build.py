"""Monta a lista publicada a partir de `servers/`: o `servers.json` que o Vex Client e o site leem, e as imagens.

    python3 tools/build.py dist

Em `dist/`:
- `servers.json`: todas as fichas, em ordem de id, com `inactive` (está em `inactive.json`) e o nome de cada imagem;
- `logos/<id>.png` e `.webp`, `backgrounds/<id>.png` e `.webp`, `wordmarks/<id>.png` e `.webp`, `banners/<id>.png` ou
  `.gif`.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SERVERS = ROOT / "servers"

KINDS = {"logo.png": "logos", "background.png": "backgrounds", "wordmark.png": "wordmarks"}


def build(out: Path) -> list[dict]:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    inactive = set(json.loads((ROOT / "inactive.json").read_text(encoding="utf-8")))
    servers = []
    for folder in sorted(p for p in SERVERS.iterdir() if p.is_dir()) if SERVERS.is_dir() else []:
        meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
        images = {}
        for name, kind in KINDS.items():
            src = folder / name
            if not src.exists():
                continue
            (out / kind).mkdir(exist_ok=True)
            shutil.copyfile(src, out / kind / f"{folder.name}.png")
            with Image.open(src) as im:
                im.save(out / kind / f"{folder.name}.webp", "WEBP", quality=90, method=6)
            images[kind[:-1]] = f"{kind}/{folder.name}.png"
        for banner in ("banner.png", "banner.gif"):
            if (folder / banner).exists():
                (out / "banners").mkdir(exist_ok=True)
                ext = banner.rsplit(".", 1)[1]
                shutil.copyfile(folder / banner, out / "banners" / f"{folder.name}.{ext}")
                images["banner"] = f"banners/{folder.name}.{ext}"
        servers.append({**meta, "inactive": folder.name in inactive, "images": images})
    (out / "servers.json").write_text(json.dumps(servers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return servers


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    servers = build(out)
    print(f"{len(servers)} servidor(es) em {out}/servers.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
