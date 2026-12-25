# Question rules (from Adam's decisions; check every new batch against these before proposing)

Every rule here came from questions Adam cut. Generators must filter on them, and must never re-propose a prompt
that is in a game's live list, its retired list, or tools/decisions/<game>.json "cut".

1. No name-pattern prompts: letters, starts/ends with, length, "with 'X' in its name". (Cut in rounds 4-5 and all 23 in round 6.)
2. No "connected to X" prompts (page links, not real relationships).
3. No databook trivia: jutsu ranks (S/A/B…), birthdays, blood types.
4. No Boruto-era or Ōtsutsuki-focused prompts (Boruto, Kawaki, Sarada, Kara, Momoshiki, Kaguya, Boruto arcs/tools/teams).
   Boruto characters may still be answers inside broader lists.
5. More than 30 answers (Adam, round 7: "no 30- answer questions"). Earlier: every 20-22 answer prompt was cut.
6. No narrow sub-classifications or one-jutsu "who can use X" lists (cursed seals, chakra flow, shinjutsu, absorption,
   Magnet/Lava/Ice-style single-nature lists, sensors, puppeteers, Tailed Beast Ball users).
7. No two-part "rank/element + village" combos (Hidden Stone Earth Release, Hidden Sand jōnin...).
8. No "living"/"deceased" status prompts, no "male/female + X" filters.
9. Minor or filler-only characters don't get their own "jutsu used by X" prompt; main and well-known characters do
   (kept: Kabuto, Yamato, Hashirama, Nagato, Kisame, Hinata, Shikamaru, Sasori, Deidara, Neji...;
   cut: Tenten, Kurenai, Sai, Haku, Danzō, Guren, Akamaru, tailed beasts, Sound Four members).
10. Broad, fan-recognisable categories with big lists are what Adam keeps: groups (Akatsuki, Hokage, Sannin, Hyūga,
   villages), debut era, filler, nicknames/titles, Kekkei Genkai users, non-humans, defensive/long-range jutsu.
11. Membership must be clear-cut. Fuzzy groupings (e.g. "space-themed skins", "Halloween skins") are out.
12. One Piece round 7: kept epithets, anime-only characters, Straw Hat attacks, jobs, Gifters; liked "lives in X" but only with 31+ answers;
    cut places and things (too few answers).
13. No duplicates: a new question whose answer list overlaps an existing one by 85% or more (by answer name) is rejected.
    (Dec 25 sweep retired 11: e.g. "immune to Normal" = Ghost types, "weak to Dragon" = Dragon types, reworded combos.)
14. Daily: 5 prompts a day from a fixed schedule (sched-<game>.js); a prompt that has been in a Daily never returns.
