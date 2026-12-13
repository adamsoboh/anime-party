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

Every topic has **Classic** (attribute grid with green/orange/red and ▲▼ arrows) and **Emoji** modes,
**Daily** (same answer for everyone, resets 00:00 UTC) and **Unlimited** play, hints, streaks, stats and a share button.
No dependencies. Progress is saved in each player's browser.

## How the repo is laid out
The files sit flat at the top of the repo so they're easy to edit in GitLab. On every commit to `main`,
`.gitlab-ci.yml` builds them into the site and publishes it with GitLab Pages:

| File | Becomes |
|---|---|
| `index.html`, `404.html` | home page and not-found page |
| `page.html` | the page for every topic (`/naruto/` and so on); the build fills in each topic's theme and font |
| `engine.js`, `games.js`, `style.css` | the game engine, the list of topics, and every topic's look |
| `data-<topic>.js` | each topic's characters and attributes |

## Editing the rosters
Open `data-<topic>.js` and add a line with the `C(...)` helper. Multi-value fields use `|` (e.g. `"Leaf|Team 7"`),
and the emoji clue is a space-separated list of 4–5 emoji.

## Adding pictures
Create an `images/<topic>/` folder (e.g. `images/naruto/`) and add:
- `banner.jpg`: header art for the topic page and its card on the home page (about 1600×400).
- `<character-slug>.png` (or `.jpg` / `.webp`): square portraits, named like `naruto-uzumaki.png` or `monkey-d-luffy.png`
  (lowercase, with spaces and punctuation turned into `-`).

Missing pictures fall back to coloured initials. Only use images you have the rights to, or ones the owner allows for fan projects.
