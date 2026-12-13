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

It's rare-answer trivia, built like Petri Party. Every topic has the same modes:

- **📅 Daily Party:** 7 “Name a ___” prompts, one minute each, the same for everyone. Any correct answer counts, but **rarer answers score more**, and each prompt ends with a short note and the rarer answers you could have given. Resets at 00:00 UTC.
- **♾️ Endless:** nonstop quick questions, with subject focus, timer options (30 s, 1 min, 90 s or untimed) and hints for half points.
- **🃏 Flashcards:** untimed flip-and-mark review (keyboard: Space, 1, 2).
- **🔁 Review:** questions you miss come back until you get them right.
- **📈 Progress:** accuracy and coverage by subject, your weakest subject, and one-tap drills.
- **🎉 Party Mode:** pass-and-play multiplayer. Players take turns answering the same prompt with no repeats; three strikes and you're knocked out.
- **📖 Databook:** every prompt, accepted answer and question, searchable.

| Tier | Points |
|---|---|
| ⚪ Protagonist | 10 |
| 🟢 Main Cast | 30 |
| 🔵 Side Character | 55 |
| 🟣 Filler Arc | 80 |
| 🌟 Lost Episode | 100 |

Small typos are accepted. Rarity tiers are curated by hand, not live player data. Progress is saved in each player's browser.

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

**Open prompts** (`window.OPEN`) are used by the Daily Party and Party Mode. One per line:

```
{p:"Name a summon",n:"A short note shown after answering.",a:"Gamabunta:1|Manda/Manda the snake:2|Rashomon:5"},
```

`a` lists the answers separated by `|`. Each answer is written as `Answer/other spelling:tier`, where tier 1 is the obvious
answer (10 pts) and tier 5 is the rarest (100 pts). A unique first or last name ("Rengoku") is accepted automatically.
Each Daily Party picks 7 prompts per topic, so more prompts means fewer repeats.

**Quick questions** (`window.RECALL`) are used by Endless, Flashcards and Review. A line on its own starts a subject,
and each question is `difficulty|question|answer/other accepted answers`:

```
Jutsu
1|What is Naruto's signature spinning-ball jutsu?|Rasengan
```

## Adding a banner
Create an `images/<topic>/` folder (e.g. `images/naruto/`) and add `banner.jpg` (about 1600×400).
It shows behind the topic's title and on its card on the home page. Only use images you have the rights to,
or ones the owner allows for fan projects.
