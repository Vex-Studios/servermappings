"""Gera o `metadata.schema.json` a partir de `rules.py`, para o editor completar e conferir a ficha enquanto você escreve.

    python3 tools/schema.py          # reescreve o arquivo
    python3 tools/schema.py --check  # só confere se está em dia (o CI roda isso)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "metadata.schema.json"


def https(description: str) -> dict:
    return {"type": "string", "pattern": "^https://", "description": description}


def build() -> dict:
    texts = lambda items, description: {  # noqa: E731
        "type": "array", "minItems": 1, "uniqueItems": True, "items": {"enum": list(items)}, "description": description,
    }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://raw.githubusercontent.com/BattleClientt/ServerMappings/main/metadata.schema.json",
        "title": "Ficha de servidor do Vex Server Mappings",
        "type": "object",
        "additionalProperties": False,
        "required": [
            "id", "name", "description", "addresses", "primaryAddress", "gameTypes",
            "primaryColor", "secondaryColor", "minecraftVersions", "primaryMinecraftVersion",
        ],
        "properties": {
            "$schema": {"type": "string", "description": "O caminho deste schema, para o editor conferir a ficha."},
            "id": {"type": "string", "pattern": rules.ID_PATTERN, "description": "Igual ao nome da pasta."},
            "name": {"type": "string", "minLength": rules.NAME_LENGTH[0], "maxLength": rules.NAME_LENGTH[1],
                     "description": "O nome do servidor, como aparece no Discord e no client."},
            "description": {"type": "string", "minLength": rules.DESCRIPTION_LENGTH[0],
                            "maxLength": rules.DESCRIPTION_LENGTH[1], "description": "Uma frase sobre o servidor."},
            "addresses": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string"},
                          "description": "Os domínios raiz do servidor, sem subdomínio (ex.: rede.com.br)."},
            "primaryAddress": {"type": "string", "description": "O endereço de entrar (pode ter subdomínio)."},
            "gameTypes": texts(rules.GAME_TYPES, "Os tipos de jogo do servidor."),
            "primaryGameType": {"enum": list(rules.GAME_TYPES), "description": "O principal, um dos `gameTypes`."},
            "primaryColor": {"type": "string", "pattern": rules.COLOR_PATTERN},
            "secondaryColor": {"type": "string", "pattern": rules.COLOR_PATTERN},
            "minecraftVersions": {"type": "array", "minItems": 1, "uniqueItems": True,
                                  "items": {"type": "string", "pattern": rules.VERSION_PATTERN}},
            "primaryMinecraftVersion": {"type": "string", "pattern": rules.VERSION_PATTERN},
            "languages": texts(rules.LANGUAGES, "Os idiomas do servidor."),
            "primaryLanguage": {"enum": rules.LANGUAGES},
            "regions": texts(rules.REGIONS, "De onde o servidor roda."),
            "primaryRegion": {"enum": list(rules.REGIONS)},
            **{key: https(f"Link ({key}).") for key in rules.LINKS},
            "socials": {
                "type": "object", "additionalProperties": False,
                "properties": {k: {"type": "string", "pattern": p, "description": d}
                               for k, (d, p) in rules.SOCIALS.items()},
            },
            "votingLinks": {"type": "array", "items": https("A página do servidor no site de votação.")},
            "compliance": {
                "type": "object", "additionalProperties": False,
                "properties": {k: https(k) for k in rules.COMPLIANCE},
            },
            "crossplay": {"type": "boolean", "description": "Aceita jogadores do Bedrock."},
            "offline": {"type": "boolean", "description": "Aceita contas sem login da Microsoft (pirata)."},
        },
    }


def main() -> int:
    text = json.dumps(build(), ensure_ascii=False, indent=2) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("metadata.schema.json está desatualizado: rode python3 tools/schema.py")
            return 1
        print("metadata.schema.json em dia")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"escrito {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
