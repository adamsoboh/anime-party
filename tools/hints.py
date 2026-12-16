"""Gives every prompt a one-line hint (rule-based, from the prompt's own wording), and tidies a few prompt wordings."""
import re
RULES = [
 # anime
 (r"first aired in (\d{4})$", lambda m: "Counts by the year its first episode aired."),
 (r"first aired in the (\d{4})s", lambda m: "Counts by the decade its first episode aired."),
 (r"MyAnimeList score of (\d+)\.0 or higher", lambda m: f"MyAnimeList score of {m.group(1)}.0 or above."),
 (r"with an average rating of (\d+) or higher", lambda m: f"MyAnimeList score of {m.group(1)}.0 or above."),
 (r"ends with an exclamation mark", lambda m: "The title ends with “!”."),
 (r"anime (?:whose|with a?) title starts with ([A-Z0-9])$", lambda m: f"The English title starts with “{m.group(1)}”."),
 (r"anime whose title starts with ([A-Z0-9])$", lambda m: f"The English title starts with “{m.group(1)}”."),
 # name shapes
 (r"whose name starts with ([A-Z])\b", lambda m: f"The name as written in English starts with “{m.group(1)}”."),
 (r"whose name ends with ([A-Z])\b", lambda m: f"The name as written in English ends with “{m.group(1)}”."),
 (r"whose name ends with a vowel", lambda m: "The name ends with A, E, I, O or U."),
 (r"whose name has (\d+) words?", lambda m: f"The full name has exactly {m.group(1)} word{'s' if m.group(1) != '1' else ''}."),
 (r"whose name has exactly (\d+) letters", lambda m: f"The name has exactly {m.group(1)} letters."),
 (r"whose name has (\d+) or more letters", lambda m: f"The name has {m.group(1)} or more letters."),
 (r"whose name has a J, Q, X or Z", lambda m: "The name contains a J, Q, X or Z."),
 (r"(?:with|has) “([^”]+)” in (?:its|their|the) (?:name|title)", lambda m: f"The letters “{m.group(1)}” appear anywhere in the name."),
 (r"with “([^”]+)” in its title", lambda m: f"The word “{m.group(1)}” appears in the title."),
 (r"whose name starts with ([A-Z])", lambda m: f"The name starts with “{m.group(1)}”."),
 # characters
 (r"^Name a female ", lambda m: "Women and girls, from any series."),
 (r"^Name a male ", lambda m: "Men and boys, from any series."),
 (r"nonbinary or unspecified", lambda m: "Characters with no stated gender."),
 (r"deceased ", lambda m: "Characters who die in the story. May spoil!"),
 (r"living ", lambda m: "Characters who are still alive by the end of the story."),
 (r"affiliated with (.+)$", lambda m: f"Members or allies of {m.group(1)}."),
 (r"classified as (.+)$", lambda m: f"Characters labeled “{m.group(1)}” on the wiki."),
 (r"can use (\w+ Release)", lambda m: f"Anyone who uses {m.group(1)} jutsu."),
 (r"^Name an? (\w+ Release) jutsu", lambda m: f"Jutsu of the {m.group(1)} nature."),
 (r"League of Legends champion that uses (\w+)", lambda m: f"Champions whose bar is {m.group(1)}."),
 (r"^Name an? (melee|ranged) League", lambda m: f"Champions who fight from {'up close' if m.group(1) == 'melee' else 'a distance'}."),
 (r"^Name an? (assassin|fighter|mage|tank|marksman|support|controller|slayer|specialist|enchanter|catcher|battlemage|juggernaut|diver|burst|skirmisher|vanguard|warden|artillery) League", lambda m: f"Champions of the {m.group(1)} class."),
 (r"League of Legends skin from the (.+) line", lambda m: f"Skins in the {m.group(1)} line."),
 (r"League of Legends skin whose", lambda m: "The skin's name, such as “Battle Queen Katarina”."),
 (r"League of Legends ability whose", lambda m: "The ability's name, not the champion."),
 (r"League of Legends item that gives (.+)$", lambda m: f"Items that grant {m.group(1)}."),
 (r"League of Legends item whose", lambda m: "The item's name."),
 (r"^Name a jutsu (?:whose|with)", lambda m: "The jutsu's name as listed in English."),
]
RULES += [
 (r"played (Top|Mid|Bottom|in the Jungle|as a Support)", lambda m: "Champions usually played in that lane or role."),
 (r"League of Legends champion (?:with|who has) an? (.+)$", lambda m: f"Champions whose abilities include {m.group(1)}."),
 (r"One Piece character whose name starts with a vowel", lambda m: "The name starts with A, E, I, O or U."),
 (r"One Piece character whose name has (\d+) or more vowels", lambda m: f"The name has {m.group(1)} or more vowels."),
]
def hint(q):
    for rx, f in RULES:
        m = re.search(rx, q)
        if m: return f(m)
    return ""
def fix_prompt(q):
    q = re.sub(r"with an average rating of (\d+) or higher \(out of 10\)", r"with a MyAnimeList score of \1.0 or higher", q)
    return q
FALLBACK = "Any answer that fits counts, and rarer answers score more."
