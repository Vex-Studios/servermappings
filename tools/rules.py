"""As regras de uma ficha de servidor: os valores aceitos em cada campo e os limites das imagens.

O validador (`validate.py`) e o schema (`metadata.schema.json`, gerado por `schema.py`) leem daqui, então os dois
nunca discordam.
"""

# Os tipos de jogo. A chave é o que vai no `metadata.json`; o texto explica para quem preenche.
GAME_TYPES = {
    "Adventure": "Mapas com missões, quebra-cabeças e chefes, em vez de mundo aberto.",
    "Anarchy": "Sem regras e sem proteção de terreno: grief, roubo e PvP valem.",
    "BedWars": "Times defendem a cama e destroem a dos outros.",
    "BoxPvP": "Minérios que renascem numa arena fechada para comprar equipamento e lutar.",
    "Casual": "Jogo tranquilo, para quem só quer ficar junto.",
    "Competitive": "Jogo de habilidade com ranking, ELO e torneios.",
    "Creative": "Blocos infinitos e voo para construir, normalmente no seu terreno.",
    "Crystal PvP": "PvP com cristais do End detonados na hora e totens para se defender.",
    "Duels": "Duelos de um contra um ou em times pequenos.",
    "Factions": "Facções que dominam terreno e invadem as rivais.",
    "Hardcore": "Uma vida só: morrer bane por um tempo ou de vez.",
    "HCF": "Facções hardcore, com banimento ao morrer e o sistema DTR.",
    "KitPvP": "Escolha um kit e lute em arenas compartilhadas.",
    "Lifesteal": "Matar rouba um coração; com zero, o jogador é banido.",
    "Minigames": "Rodízio de jogos curtos (SkyWars, Build Battle...).",
    "MMORPG": "Classes, níveis, missões e masmorras num mundo persistente.",
    "Modded": "Servidor com mods (Forge, Fabric ou NeoForge).",
    "OneBlock": "Minerar um único bloco que renasce em fases novas.",
    "Parkour": "Percursos de pulo com checkpoints e tempos a bater.",
    "Practice": "Duelos ranqueados ou não para treinar PvP em vários kits.",
    "Prison": "Minerar, vender e subir de rank, com prestígios depois.",
    "PvE": "Jogadores contra o mundo, sem PvP.",
    "PvP": "Combate entre jogadores é o foco.",
    "RankUp": "Subir de rank com dinheiro do jogo, comum em servidores brasileiros.",
    "Roleplay": "Personagens e histórias, com lore e plugins próprios.",
    "Skyblock": "Começar numa ilha flutuante e expandir sem cair no vazio.",
    "SkyWars": "Cada um na sua ilha, saque e luta até sobrar um.",
    "Soup PvP": "PvP em que a cura é tomar sopa de cogumelo.",
    "Survival": "O jogo base: coletar, construir e sobreviver.",
    "Towny": "Cidades e nações com o plugin Towny, terreno protegido e economia.",
    "UHC": "Sem regeneração natural: cura só com maçã dourada e poção.",
    "Vanilla": "Minecraft sem mudanças de jogo.",
}

# Idiomas (código BCP 47).
LANGUAGES = ["pt-BR", "pt-PT", "en", "es", "fr", "de", "it", "nl", "pl", "tr", "ru", "ar", "ja", "ko", "zh-CN"]

# Regiões de onde o servidor roda.
REGIONS = {
    "SA": "América do Sul",
    "NA": "América do Norte",
    "EU": "Europa",
    "AS": "Ásia",
    "OC": "Oceania",
    "AF": "África",
}

# Redes sociais: o formato de cada uma.
SOCIALS = {
    "discord": ("Convite completo", r"^https://(discord\.gg|discord\.com/invite)/[A-Za-z0-9-]+$"),
    "youtube": ("Nome do canal com @", r"^@[A-Za-z0-9._-]{3,30}$"),
    "instagram": ("Só o usuário, sem @", r"^[A-Za-z0-9._]{1,30}$"),
    "tiktok": ("Usuário com @", r"^@[A-Za-z0-9._]{2,24}$"),
    "twitter": ("Só o usuário, sem @", r"^[A-Za-z0-9_]{1,15}$"),
    "twitch": ("Só o usuário", r"^[A-Za-z0-9_]{4,25}$"),
    "kick": ("Só o usuário", r"^[A-Za-z0-9_-]{3,25}$"),
}

# Links do servidor (todos https).
LINKS = ["website", "store", "wiki"]
COMPLIANCE = ["privacyPolicy", "termsOfService", "rules", "support"]

# O id da pasta: letras minúsculas e números.
ID_PATTERN = r"^[a-z0-9]{2,32}$"
COLOR_PATTERN = r"^#[0-9A-Fa-f]{6}$"
VERSION_PATTERN = r"^[0-9]+\.[0-9]+(\.[0-9]+)?$"
DESCRIPTION_LENGTH = (16, 80)
NAME_LENGTH = (2, 32)

# Domínios de hospedagem gratuita e de túnel: o servidor precisa ter o próprio domínio.
HOSTED_DOMAINS = ["aternos.me", "minehut.gg", "exaroton.me", "playit.gg", "joinmc.link"]

# As imagens: (obrigatória, formatos, largura mínima, altura mínima, proporção, precisa de transparência)
IMAGES = {
    "logo.png": dict(required=True, formats={"PNG"}, min_size=(512, 512), ratio=(1, 1), transparent=True),
    "background.png": dict(required=True, formats={"PNG"}, min_size=(1920, 1080), ratio=(16, 9), transparent=False),
    "wordmark.png": dict(required=False, formats={"PNG"}, min_size=(854, 480), ratio=(16, 9), transparent=True),
    "banner.png": dict(required=False, formats={"PNG"}, exact_size=(468, 60), transparent=False),
    "banner.gif": dict(required=False, formats={"GIF"}, exact_size=(468, 60), transparent=False, max_seconds=15),
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024
# Arquivos que podem estar na pasta de um servidor.
ALLOWED_FILES = {"metadata.json", *IMAGES}
