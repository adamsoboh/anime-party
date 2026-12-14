# Anime Party

**The daily anime guessing game.** One site with a page for each topic:

| Path | Topic |
|---|---|
| `/` | Home page (pick a topic) |
| `/anime/` | All anime |
| `/naruto/` | Naruto |
| `/onepiece/` | One Piece |
| `/lol/` | League of Legends |
| `/pokemon/` | Pokémon |

It's rare-answer trivia, built like Petri Party. Every topic has three modes:

- **📅 Daily Party:** 7 “Name a ___” prompts, one minute each, the same for everyone. Any correct answer counts, but **rarer answers score more**. At most two prompts a day ask for character names; the rest are about techniques, items, places, food, tropes and slang. One random prompt each day is worth **double points**. A new Daily Party starts at midnight US Eastern time.
- **♾️ Endless:** nonstop prompts with three hearts. Wrong guesses are free; passing or timing out costs a heart.
- **🎉 Party Mode:** pass-and-play multiplayer. Players take turns answering the same prompt with no repeats; three strikes and you're knocked out.

| Tier | Points |
|---|---|
| ⚪ Protagonist | 10 |
| 🟢 Main Cast | 30 |
| 🔵 Side Character | 55 |
| 🟣 Filler Arc | 80 |
| 🌟 Lost Episode | 100 |

Spelling is forgiving (longer answers allow more typos) and nicknames work: typing “Ox King” accepts Gyumao and shows “Gyumao (Ox-King)”. Rarity comes from wiki and database popularity, not live player data. Progress is saved in each player's browser.

## Where the answers come from
Prompts are built by script from public databases, not typed by hand. Raw pulls live in `raw/`, the scripts in `tools/`:

| Topic | Sources |
|---|---|
| Naruto, One Piece | Narutopedia and One Piece wikis (MediaWiki API): categories, infobox fields, redirects as nicknames, episode and chapter titles, and "connected to / featuring" link hubs built from page links |
| League of Legends | wiki.leagueoflegends.com (categories, TFT, Legends of Runeterra), Riot Data Dragon (champion stats, items, runes), Leaguepedia Cargo (pro players) |
| Pokémon | PokeAPI CSVs (types, stats, moves, abilities, egg groups, Gen 1-5 Pokédex text), Wikidata sitelink counts for species popularity, and the Pokémon wiki for items, places and trainers |
| All Anime | anime-offline-database and AniList (titles, tags, studios, popularity, characters, favourites) |

Prompts come from facets (letter, length, year, type, studio, link hub and so on), and every prompt needs 30+ answers. Near-duplicate prompts are refused, and the Daily draws 7 a day from different question families, so it runs 100+ days without repeating. Data files use a compact entity format (`window.ENT`, `window.OPEN`); see `tools/build_banks.py`.

Every prompt gets the same tier split, ranked by popularity (backlinks for wikis, AniList popularity and favourites for anime):
top 5% = tier 1 (10 pts), next 15% = tier 2 (30), next 40% = tier 3 (55), the rest = tier 4 (80), and the 3 rarest = tier 5 (100).
Prompts with fewer than 30 answers are dropped automatically. A few fun prompts with no database (anime foods, tropes, slang) stay hand-written; they are re-tiered by the same split.

Rebuild: `python3 tools/build_all.py` (or name one topic). Nicknames from players go in `tools/aliases.py` and `tests/regressions.json`.
Tests: `python3 tests/run_tests.py [topic ...]` (integrity, tier rules, regression list, and Daily/Endless/Party on desktop and mobile).
Adult titles are accepted as answers (they carry a `!` after the tier) but never listed in the "rarer answers" or "see all answers" lists.

## How the repo is laid out
The files sit flat at the top of the repo so they're easy to edit in GitLab. On every commit to `main`,
`.gitlab-ci.yml` builds them into the site and publishes it with GitLab Pages:

| File | Becomes |
|---|---|
| `index.html`, `404.html` | home page and not-found page |
| `page.html` | the page for every topic (`/naruto/` and so on); the build fills in each topic's theme and font |
| `engine.js`, `games.js`, `style.css` | the game engine, the list of topics, and every topic's look |
| `build.sh`, `vercel.json` | the build step, shared by GitLab Pages and Vercel |
| `data-<topic>.js` | each topic's prompts and answers |

## Adding or editing questions
Each `data-<topic>.js` uses the same layout as Petri Party's `bank.js`.

**Prompts** (`window.OPEN`) are used by every mode. One per line:

```
{"p":"Name a summon","n":"A short note shown after answering.","a":"Gamabunta:1|Manda/Manda the snake:2|Rashomon:5"},
```

`a` lists the answers separated by `|`. Each answer is written as `Answer/nickname/other spelling:tier`, where tier 1 is the obvious
answer (10 pts) and tier 5 is the rarest (100 pts). The first name is the one shown; a nickname match shows as “Name (Nickname)”.
A unique first or last name ("Rengoku") is accepted automatically. Add `"c":1` to a prompt that asks for character names
so the Daily Party uses no more than two of them. Aim for at least 50 answers per prompt. Write a literal slash as `∕`.

## Adding a banner
Create an `images/<topic>/` folder (e.g. `images/naruto/`) and add `banner.jpg` (about 1600×400).
It shows behind the topic's title and on its card on the home page. Only use images you have the rights to,
or ones the owner allows for fan projects.

For the All Anime page, the banner can also be a collage: add any of these to `images/anime/`:
`jujutsu-kaisen.jpg`, `chainsaw-man.jpg`, `death-note.jpg`, `bleach.jpg`, `naruto.jpg`, `one-piece.jpg`, `demon-slayer.jpg`,
`attack-on-titan.jpg`, `dragon-ball.jpg`, `my-hero-academia.jpg`, `hunter-x-hunter.jpg`, `spy-x-family.jpg`, `frieren.jpg`,
`one-punch-man.jpg`, `evangelion.jpg`, `cowboy-bebop.jpg`. Pictures that are missing are simply left out.
