# Vex Server Mappings

A lista pública dos servidores de Minecraft que o Vex Client reconhece. Para cada servidor ela guarda o nome, a
logo, o fundo, os tipos de jogo e os links. O Vex Client usa isso para mostrar no seu perfil do Discord em que
servidor você está jogando, com a logo dele, e para mostrar o servidor com a cara dele no jogo e no site.

O guia completo, com exemplos, está em **[dev.vex.lat](https://dev.vex.lat/server-mappings)**.

## Como colocar o seu servidor

1. Faça um fork deste repositório.
2. Crie a pasta `servers/<id>/`. O `id` é o nome curto do servidor: de 2 a 32 letras minúsculas ou números, sem
   espaço nem acento, e não pode existir outro igual (ex.: `redeexemplo`).
3. Coloque dentro dela:

   | Arquivo | Obrigatório | Como tem que ser |
   |---|---|---|
   | `metadata.json` | sim | A ficha do servidor (abaixo) |
   | `logo.png` | sim | PNG quadrado, com fundo transparente, de pelo menos 512×512, sem ser ampliado de uma imagem pequena |
   | `background.png` | sim | PNG 16:9 de pelo menos 1920×1080, mostrando o servidor (uma construção, o lobby), sem texto nem logo por cima |
   | `wordmark.png` | não | O nome escrito como logo: PNG 16:9 transparente, de pelo menos 854×480 |
   | `banner.png` ou `banner.gif` | não | 468×60 com o nome ou o IP; o GIF dura até 15 segundos |

   Cada imagem tem até 5 MB.
4. Abra um pull request. A checagem automática confere a ficha, as imagens e se o endereço responde; depois uma
   pessoa da equipe revisa e aprova.

## A ficha (`metadata.json`)

O arquivo [`metadata.schema.json`](metadata.schema.json) descreve todos os campos. Com a linha
`"$schema": "../../metadata.schema.json"` no começo da ficha, o editor (VS Code, IntelliJ) completa e confere enquanto
você escreve.

**Obrigatórios**

| Campo | O que é |
|---|---|
| `id` | Igual ao nome da pasta |
| `name` | O nome do servidor (2 a 32 caracteres) |
| `description` | Uma frase sobre o servidor (16 a 80 caracteres) |
| `addresses` | Os domínios raiz do servidor, sem subdomínio: `rede.com.br`, não `jogar.rede.com.br` |
| `primaryAddress` | O endereço de entrar, que precisa responder (pode ter subdomínio) |
| `gameTypes` | Os tipos de jogo, da lista em [`tools/rules.py`](tools/rules.py) (`Practice`, `BedWars`, `RankUp`, `Survival`...) |
| `primaryColor`, `secondaryColor` | As cores da marca, como `#494FDF` |
| `minecraftVersions`, `primaryMinecraftVersion` | As versões aceitas e a principal |

**Opcionais**

| Campo | O que é |
|---|---|
| `primaryGameType` | O tipo de jogo principal (se faltar, vale o primeiro de `gameTypes`) |
| `languages`, `primaryLanguage` | Idiomas, como `pt-BR` |
| `regions`, `primaryRegion` | De onde o servidor roda: `SA`, `NA`, `EU`, `AS`, `OC`, `AF` |
| `website`, `store`, `wiki` | Links `https://` |
| `socials` | `discord` (convite completo), `youtube` e `tiktok` (com @), `instagram`, `twitter`, `twitch` e `kick` (só o usuário) |
| `votingLinks` | A página do servidor em sites de votação |
| `compliance` | `rules`, `privacyPolicy`, `termsOfService`, `support` |
| `crossplay` | `true` se aceita jogadores do Bedrock |
| `offline` | `true` se aceita contas sem login da Microsoft |

## Regras

- Só servidores públicos. Nada de SMP privado, servidor de torneio ou servidor com whitelist ligada.
- O domínio precisa ser seu. Endereços de hospedagem gratuita ou de túnel (`aternos.me`, `minehut.gg`, `playit.gg`...)
  não entram.
- Só imagens que são suas ou que você tem permissão por escrito para usar.
- Um domínio fica numa ficha só.
- Um servidor que fechou, ou que ficou 3 meses sem dar para entrar, vai para o [`inactive.json`](inactive.json): ele
  some das listas do Vex, mas a ficha e as imagens continuam aqui. Se ele voltar, abra uma issue.
- A equipe da Vex pode recusar um servidor que não siga os termos de uso do Vex Client.

## Conferir antes de mandar

```sh
pip install -r requirements.txt
python3 tools/validate.py <id>
```

## Usar a lista

A cada mudança aprovada, a lista é publicada no branch `dist`:

- `servers.json`: todas as fichas, com `inactive` e o caminho de cada imagem;
- `logos/<id>.png`, `backgrounds/<id>.png`, `wordmarks/<id>.png`, cada uma também em `.webp`;
- `banners/<id>.png` ou `.gif`.

Endereço: `https://raw.githubusercontent.com/BattleClientt/ServerMappings/dist/servers.json`. Pode usar os dados no
seu projeto, desde que respeite os termos de uso do Vex Client e as marcas de cada servidor.
