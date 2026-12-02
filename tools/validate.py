"""Confere as fichas de servidor em `servers/`.

    python3 tools/validate.py                 # todas
    python3 tools/validate.py meuserver       # só estas
    python3 tools/validate.py --changed main  # as que mudaram desde `main` (o que o CI roda num PR)
    python3 tools/validate.py --offline       # sem consultar o DNS

Sai com código 1 se alguma ficha tiver erro, listando cada um.
"""
from __future__ import annotations

import argparse
import json
import re
import socket
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SERVERS = ROOT / "servers"
# Sufixos de duas partes: `rede.com.br` já é o domínio raiz.
TWO_PART_SUFFIXES = (".com.br", ".net.br", ".org.br", ".com.pt", ".co.uk", ".com.ar", ".com.mx")


def check_server(folder: Path, offline: bool = False) -> list[str]:
    """Os erros de uma pasta de servidor (vazio quando está tudo certo)."""
    errors: list[str] = []
    if not re.match(rules.ID_PATTERN, folder.name):
        errors.append(f"o nome da pasta `{folder.name}` precisa ter de 2 a 32 letras minúsculas ou números")
    for item in folder.iterdir():
        if item.name not in rules.ALLOWED_FILES:
            errors.append(f"arquivo não esperado: `{item.name}`")
    meta_path = folder / "metadata.json"
    if not meta_path.is_file():
        return errors + ["falta o `metadata.json`"]
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return errors + [f"`metadata.json` não é um JSON válido: {e}"]
    if not isinstance(meta, dict):
        return errors + ["`metadata.json` precisa ser um objeto"]
    errors += check_metadata(meta, folder.name, offline)
    errors += check_images(folder)
    return errors


def _text(meta: dict, key: str, errors: list[str], length: tuple[int, int] | None = None, required=True) -> str | None:
    value = meta.get(key)
    if value is None:
        if required:
            errors.append(f"falta o campo `{key}`")
        return None
    if not isinstance(value, str) or not value.strip():
        errors.append(f"`{key}` precisa ser um texto")
        return None
    if value != value.strip():
        errors.append(f"`{key}` tem espaço no começo ou no fim")
    if length and not length[0] <= len(value) <= length[1]:
        errors.append(f"`{key}` precisa ter de {length[0]} a {length[1]} caracteres (tem {len(value)})")
    return value


def _list(meta: dict, key: str, errors: list[str], allowed=None, pattern=None, required=True) -> list:
    value = meta.get(key)
    if value is None:
        if required:
            errors.append(f"falta o campo `{key}`")
        return []
    if not isinstance(value, list) or not value or not all(isinstance(v, str) for v in value):
        errors.append(f"`{key}` precisa ser uma lista de textos, com pelo menos um")
        return []
    if len(set(value)) != len(value):
        errors.append(f"`{key}` tem itens repetidos")
    for v in value:
        if allowed is not None and v not in allowed:
            errors.append(f"`{key}`: `{v}` não está na lista aceita")
        if pattern is not None and not re.match(pattern, v):
            errors.append(f"`{key}`: `{v}` está fora do formato")
    return value


def _primary(meta: dict, key: str, among: list, list_key: str, errors: list[str], required=True) -> None:
    value = meta.get(key)
    if value is None:
        if required and among:
            errors.append(f"falta o campo `{key}`")
        return
    if value not in among:
        errors.append(f"`{key}` precisa ser um dos valores de `{list_key}`")


def _https(value, key: str, errors: list[str]) -> None:
    if not isinstance(value, str):
        errors.append(f"`{key}` precisa ser um link")
        return
    url = urlparse(value)
    if url.scheme != "https" or not url.netloc or " " in value:
        errors.append(f"`{key}` precisa ser um link começando com https://")


def check_metadata(meta: dict, folder_id: str, offline: bool = False) -> list[str]:
    errors: list[str] = []
    known = {
        "id", "name", "description", "addresses", "primaryAddress", "gameTypes", "primaryGameType",
        "primaryColor", "secondaryColor", "minecraftVersions", "primaryMinecraftVersion", "languages",
        "primaryLanguage", "regions", "primaryRegion", "socials", "votingLinks", "compliance", "crossplay",
        "offline", "$schema", *rules.LINKS,
    }
    for key in meta:
        if key not in known:
            errors.append(f"campo desconhecido: `{key}`")

    if meta.get("id") != folder_id:
        errors.append(f"`id` precisa ser igual ao nome da pasta (`{folder_id}`)")
    _text(meta, "name", errors, rules.NAME_LENGTH)
    _text(meta, "description", errors, rules.DESCRIPTION_LENGTH)

    addresses = [a.lower() for a in _list(meta, "addresses", errors)]
    for address in addresses:
        if not re.match(r"^([a-z0-9-]+\.)+[a-z]{2,}$", address):
            errors.append(f"`addresses`: `{address}` não é um domínio")
        elif address.count(".") > (2 if address.endswith(TWO_PART_SUFFIXES) else 1):
            errors.append(f"`addresses`: use o domínio raiz, sem subdomínio (`{address}`)")
        if any(address == h or address.endswith("." + h) for h in rules.HOSTED_DOMAINS):
            errors.append(f"`addresses`: `{address}` é de hospedagem; o servidor precisa de domínio próprio")
    primary = _text(meta, "primaryAddress", errors)
    if primary:
        host = primary.lower().split(":")[0]
        if addresses and not any(host == a or host.endswith("." + a) for a in addresses):
            errors.append("`primaryAddress` precisa terminar num dos domínios de `addresses`")
        if not offline and not resolves(host):
            errors.append(f"`primaryAddress`: `{host}` não responde no DNS (nem A/AAAA nem SRV do Minecraft)")

    game_types = _list(meta, "gameTypes", errors, allowed=rules.GAME_TYPES)
    _primary(meta, "primaryGameType", game_types, "gameTypes", errors, required=False)
    for key in ("primaryColor", "secondaryColor"):
        value = _text(meta, key, errors)
        if value and not re.match(rules.COLOR_PATTERN, value):
            errors.append(f"`{key}` precisa ser uma cor como #494FDF")
    versions = _list(meta, "minecraftVersions", errors, pattern=rules.VERSION_PATTERN)
    _primary(meta, "primaryMinecraftVersion", versions, "minecraftVersions", errors)

    languages = _list(meta, "languages", errors, allowed=rules.LANGUAGES, required=False)
    _primary(meta, "primaryLanguage", languages, "languages", errors, required=False)
    regions = _list(meta, "regions", errors, allowed=rules.REGIONS, required=False)
    _primary(meta, "primaryRegion", regions, "regions", errors, required=False)

    for key in rules.LINKS:
        if key in meta:
            _https(meta[key], key, errors)
    socials = meta.get("socials", {})
    if not isinstance(socials, dict):
        errors.append("`socials` precisa ser um objeto")
    else:
        for key, value in socials.items():
            if key not in rules.SOCIALS:
                errors.append(f"`socials`: rede desconhecida `{key}`")
            elif not isinstance(value, str) or not re.match(rules.SOCIALS[key][1], value):
                errors.append(f"`socials.{key}`: formato esperado: {rules.SOCIALS[key][0]}")
    voting = meta.get("votingLinks", [])
    if not isinstance(voting, list):
        errors.append("`votingLinks` precisa ser uma lista de links")
    else:
        for i, link in enumerate(voting):
            _https(link, f"votingLinks[{i}]", errors)
    compliance = meta.get("compliance", {})
    if not isinstance(compliance, dict):
        errors.append("`compliance` precisa ser um objeto")
    else:
        for key, value in compliance.items():
            if key not in rules.COMPLIANCE:
                errors.append(f"`compliance`: campo desconhecido `{key}`")
            else:
                _https(value, f"compliance.{key}", errors)
    for key in ("crossplay", "offline"):
        if key in meta and not isinstance(meta[key], bool):
            errors.append(f"`{key}` precisa ser true ou false")
    return errors


def resolves(host: str) -> bool:
    """O endereço existe: um registro A/AAAA, ou o SRV `_minecraft._tcp` que o jogo também procura."""
    try:
        if socket.getaddrinfo(host, 25565):
            return True
    except (socket.gaierror, UnicodeError):
        pass
    try:
        import dns.resolver

        return bool(dns.resolver.resolve(f"_minecraft._tcp.{host}", "SRV", lifetime=5))
    except Exception:
        return False


def check_images(folder: Path) -> list[str]:
    errors: list[str] = []
    for name, spec in rules.IMAGES.items():
        path = folder / name
        if not path.exists():
            if spec["required"]:
                errors.append(f"falta a imagem `{name}`")
            continue
        if path.stat().st_size > rules.MAX_IMAGE_BYTES:
            errors.append(f"`{name}` passa de 5 MB")
            continue
        try:
            with Image.open(path) as im:
                errors += _check_image(name, spec, im)
        except Exception as e:  # um arquivo que não abre como imagem
            errors.append(f"`{name}` não abre como imagem ({e.__class__.__name__})")
    if (folder / "banner.png").exists() and (folder / "banner.gif").exists():
        errors.append("mande só um banner: `banner.png` ou `banner.gif`")
    return errors


def _check_image(name: str, spec: dict, im: Image.Image) -> list[str]:
    errors: list[str] = []
    if im.format not in spec["formats"]:
        errors.append(f"`{name}` precisa ser {'/'.join(spec['formats'])} de verdade (é {im.format})")
        return errors
    w, h = im.size
    if "exact_size" in spec and (w, h) != spec["exact_size"]:
        errors.append(f"`{name}` precisa ter exatamente {spec['exact_size'][0]}×{spec['exact_size'][1]} (tem {w}×{h})")
    if "min_size" in spec:
        mw, mh = spec["min_size"]
        if w < mw or h < mh:
            errors.append(f"`{name}` precisa ter pelo menos {mw}×{mh} (tem {w}×{h})")
        rw, rh = spec["ratio"]
        if abs(w * rh - h * rw) > max(w, h) * rh * 0.01:
            errors.append(f"`{name}` precisa ter proporção {rw}:{rh} (tem {w}×{h})")
    if spec.get("transparent"):
        rgba = im.convert("RGBA")
        if rgba.getchannel("A").getextrema()[0] == 255:
            errors.append(f"`{name}` precisa ter fundo transparente")
    if "max_seconds" in spec:
        total = 0
        for frame in range(getattr(im, "n_frames", 1)):
            im.seek(frame)
            total += im.info.get("duration", 0)
        if total > spec["max_seconds"] * 1000:
            errors.append(f"`{name}` dura {total / 1000:.1f} s; o máximo é {spec['max_seconds']} s")
    return errors


def check_unique(folders: list[Path]) -> list[str]:
    """Um domínio só pode estar numa ficha."""
    owner: dict[str, str] = {}
    errors = []
    for folder in folders:
        try:
            meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
            addresses = meta.get("addresses", [])
        except Exception:
            continue
        for address in addresses if isinstance(addresses, list) else []:
            if not isinstance(address, str):
                continue
            key = address.lower()
            if key in owner and owner[key] != folder.name:
                errors.append(f"`{address}` está em `{owner[key]}` e em `{folder.name}`")
            owner.setdefault(key, folder.name)
    return errors


def changed_ids(base: str) -> list[str]:
    out = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD", "--", "servers"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return sorted({Path(p).parts[1] for p in out.splitlines() if len(Path(p).parts) > 2})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--changed", metavar="BASE")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()

    every = sorted(p for p in SERVERS.iterdir() if p.is_dir()) if SERVERS.is_dir() else []
    stray = [p.name for p in SERVERS.iterdir() if p.is_file() and p.name != ".gitkeep"] if SERVERS.is_dir() else []
    ids = args.ids or (changed_ids(args.changed) if args.changed else [p.name for p in every])
    failed = False
    for name in stray:
        print(f"servers/{name}: só pastas de servidor ficam em servers/")
        failed = True
    for server_id in ids:
        folder = SERVERS / server_id
        if not folder.is_dir():
            print(f"{server_id}: removido")
            continue
        errors = check_server(folder, offline=args.offline)
        print(f"{server_id}: {'ok' if not errors else f'{len(errors)} erro(s)'}")
        for e in errors:
            print(f"  - {e}")
        failed |= bool(errors)
    for e in check_unique(every):
        print(f"repetido: {e}")
        failed = True
    inactive = json.loads((ROOT / "inactive.json").read_text(encoding="utf-8"))
    for server_id in inactive:
        if not (SERVERS / server_id).is_dir():
            print(f"inactive.json: `{server_id}` não tem pasta em servers/")
            failed = True
    if not ids:
        print("nenhum servidor para conferir")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
