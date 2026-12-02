"""Testes do validador e da montagem da lista. As fichas e imagens são montadas em pastas temporárias, com os domínios
reservados para exemplos (`example.com`, `example.net`), e nada consulta a rede."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build  # noqa: E402
import validate  # noqa: E402


def ficha(**changes):
    meta = {
        "id": "rede",
        "name": "Rede",
        "description": "Practice e duelos ranqueados.",
        "addresses": ["example.com"],
        "primaryAddress": "jogar.example.com",
        "gameTypes": ["Practice", "Duels"],
        "primaryGameType": "Practice",
        "primaryColor": "#494FDF",
        "secondaryColor": "#000000",
        "minecraftVersions": ["1.8.9", "26.3"],
        "primaryMinecraftVersion": "26.3",
        "languages": ["pt-BR"],
        "primaryLanguage": "pt-BR",
        "regions": ["SA"],
        "primaryRegion": "SA",
        "website": "https://example.com",
        "socials": {"discord": "https://discord.gg/abc123", "instagram": "rede"},
        "compliance": {"rules": "https://example.com/regras"},
        "offline": True,
    }
    meta.update(changes)
    return {k: v for k, v in meta.items() if v is not None}


def logo(size=(512, 512), transparent=True):
    im = Image.new("RGBA", size, (73, 79, 223, 255))
    if transparent:
        im.putpixel((0, 0), (0, 0, 0, 0))
    return im


def pasta(root: Path, meta=None, images=None) -> Path:
    meta = meta or ficha()
    folder = root / meta.get("id", "rede")
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / "metadata.json").write_text(json.dumps(meta), encoding="utf-8")
    images = {"logo.png": logo(), "background.png": Image.new("RGB", (1920, 1080), (10, 10, 10))} | (images or {})
    for name, im in images.items():
        if im is not None:
            im.save(folder / name)
    return folder


class Metadata(unittest.TestCase):
    def errors(self, **changes):
        return validate.check_metadata(ficha(**changes), "rede", offline=True)

    def test_a_complete_ficha_passes(self):
        self.assertEqual(self.errors(), [])

    def test_the_id_must_be_the_folder(self):
        self.assertTrue(any("`id`" in e for e in self.errors(id="outra")))

    def test_addresses_are_root_domains_of_its_own(self):
        self.assertTrue(any("raiz" in e for e in self.errors(addresses=["jogar.example.com"])))
        self.assertEqual(self.errors(addresses=["example.com.br"], primaryAddress="jogar.example.com.br"), [])
        self.assertTrue(any("raiz" in e for e in self.errors(addresses=["jogar.example.com.br"])))
        self.assertTrue(any("hospedagem" in e for e in self.errors(addresses=["meu.aternos.me"])))

    def test_the_primary_address_ends_in_one_of_the_domains(self):
        self.assertTrue(any("primaryAddress" in e for e in self.errors(primaryAddress="jogar.example.net")))

    def test_lists_take_only_known_values_and_primaries_come_from_them(self):
        self.assertTrue(any("Futebol" in e for e in self.errors(gameTypes=["Futebol"], primaryGameType=None)))
        self.assertTrue(any("primaryGameType" in e for e in self.errors(primaryGameType="UHC")))
        self.assertTrue(any("primaryMinecraftVersion" in e for e in self.errors(primaryMinecraftVersion="1.20")))
        self.assertTrue(any("repetidos" in e for e in self.errors(languages=["pt-BR", "pt-BR"])))

    def test_texts_colors_links_and_socials_keep_their_format(self):
        self.assertTrue(any("description" in e for e in self.errors(description="curta")))
        self.assertTrue(any("primaryColor" in e for e in self.errors(primaryColor="azul")))
        self.assertTrue(any("website" in e for e in self.errors(website="http://example.com")))
        self.assertTrue(any("instagram" in e for e in self.errors(socials={"instagram": "@rede"})))
        self.assertTrue(any("desconhecido" in e for e in self.errors(ip="1.2.3.4")))
        self.assertTrue(any("offline" in e for e in self.errors(offline="sim")))

    def test_the_schema_line_is_allowed(self):
        self.assertEqual(self.errors(**{"$schema": "../../metadata.schema.json"}), [])

    def test_required_fields_are_required(self):
        self.assertTrue(any("`name`" in e for e in self.errors(name=None)))
        self.assertTrue(any("`minecraftVersions`" in e for e in self.errors(minecraftVersions=None)))


class Images(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def errors(self, **images):
        return validate.check_server(pasta(self.root, images=images), offline=True)

    def test_a_folder_with_the_two_required_images_passes(self):
        self.assertEqual(self.errors(), [])

    def test_the_logo_is_square_large_and_transparent(self):
        self.assertTrue(any("proporção" in e for e in self.errors(**{"logo.png": logo((600, 512))})))
        self.assertTrue(any("512×512" in e for e in self.errors(**{"logo.png": logo((256, 256))})))
        self.assertTrue(any("transparente" in e for e in self.errors(**{"logo.png": logo(transparent=False)})))

    def test_required_images_are_required(self):
        self.assertTrue(any("background.png" in e for e in self.errors(**{"background.png": None})))

    def test_the_background_is_full_hd_16_9(self):
        wide = Image.new("RGB", (2560, 1080))
        self.assertTrue(any("16:9" in e for e in self.errors(**{"background.png": wide})))

    def test_banners_are_468_by_60_and_gifs_last_15_seconds_at_most(self):
        self.assertTrue(any("468×60" in e for e in self.errors(**{"banner.png": Image.new("RGB", (400, 60))})))
        folder = pasta(self.root)
        frames = [Image.new("RGB", (468, 60), (i * 40, 0, 0)) for i in range(4)]
        frames[0].save(folder / "banner.gif", save_all=True, append_images=frames[1:], duration=5000, loop=0)
        self.assertTrue(any("dura" in e for e in validate.check_server(folder, offline=True)))

    def test_a_file_that_is_not_what_its_name_says_fails(self):
        folder = pasta(self.root)
        Image.new("RGB", (1920, 1080)).save(folder / "background.png", "JPEG")
        self.assertTrue(any("PNG de verdade" in e for e in validate.check_server(folder, offline=True)))

    def test_only_known_files_go_in_a_folder(self):
        folder = pasta(self.root)
        (folder / "notas.txt").write_text("x")
        self.assertTrue(any("notas.txt" in e for e in validate.check_server(folder, offline=True)))

    def test_a_domain_belongs_to_one_ficha(self):
        a = pasta(self.root, ficha())
        b = pasta(self.root, ficha(id="outra", name="Outra"))
        self.assertTrue(validate.check_unique([a, b]))
        c = pasta(self.root, ficha(id="terceira", name="Terceira", addresses=["example.net"],
                                   primaryAddress="example.net"))
        self.assertEqual(validate.check_unique([a, c]), [])


class Build(unittest.TestCase):
    def test_the_list_carries_every_ficha_its_images_and_whether_it_is_inactive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            servers = root / "servers"
            pasta(servers, ficha())
            pasta(servers, ficha(id="velha", name="Velha", addresses=["example.net"], primaryAddress="example.net"),
                  {"banner.png": Image.new("RGB", (468, 60))})
            (root / "inactive.json").write_text('["velha"]', encoding="utf-8")
            old = (build.ROOT, build.SERVERS)
            build.ROOT, build.SERVERS = root, servers
            try:
                out = build.build(root / "dist")
            finally:
                build.ROOT, build.SERVERS = old
            self.assertEqual([s["id"] for s in out], ["rede", "velha"])
            self.assertEqual([s["inactive"] for s in out], [False, True])
            self.assertEqual(out[1]["images"]["banner"], "banners/velha.png")
            for path in ("logos/rede.png", "logos/rede.webp", "backgrounds/velha.webp", "servers.json"):
                self.assertTrue((root / "dist" / path).exists(), path)
            with Image.open(root / "dist" / "logos" / "rede.webp") as im:
                self.assertEqual(im.size, (512, 512))


if __name__ == "__main__":
    unittest.main()
