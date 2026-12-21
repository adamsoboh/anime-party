"""Naruto brainstorm: answer lists for the 21 idea prompts. Wiki-backed lists come from raw data; the rest are hand drafts
to be checked against Narutopedia before anything ships. Writes /tmp/nideas.json"""
import json, re, os
R = os.path.join(os.path.dirname(__file__), "..", "raw")
I = json.load(open(f"{R}/naruto/infobox.json")); JU = json.load(open(f"{R}/naruto/jutsu_users.json"))
src = open(os.path.join(R, "..", "data-naruto.js")).read()
ENT = json.loads(re.search(r"window\.ENT = (\[.*?\]);", src).group(1)); RK = {}
for i, e in enumerate(ENT):
    for n in e.split("/"): RK.setdefault(n, i)
def canon(t):
    m = (I.get(t, {}).get("media") or "")
    return t in I and ("Manga" in m or "Anime" in m)
def clean(n): return re.sub(r"\s*\((?:missing-nin|game|anime|movie|spectator|Watari|Genin)\)$", "", n).strip()
def users(*js):
    s = []
    for j in js:
        for u in JU.get(j, []):
            if canon(u) and u not in s: s.append(u)
    return s
def names(field_txt):
    out = []
    for p in re.split(r",|\n|<br\s*/?>", field_txt or ""):
        p = re.sub(r"\{\{.*?\}\}|\[\[|\]\]|<.*?>", "", p).split("~")[0].strip()
        if p: out.append(p)
    return out
parents, sib = set(), set()
kids = {}
for t, v in I.items():
    ps = [p for p in names(v.get("parents")) if p in I]
    for p in ps: parents.add(p); kids.setdefault(p, []).append(t)
    for p in names(v.get("relationship") or ""):
        pass
    if re.search(r"~(Older |Younger |Twin |Half-)?(Brother|Sister|Sibling)", v.get("relationship") or "", re.I): sib.add(t)
by_par = {}
for t, v in I.items():
    k = tuple(sorted(p for p in names(v.get("parents")) if p in I))
    if k: by_par.setdefault(k, []).append(t)
for k, ch in by_par.items():
    if len(ch) > 1: sib.update(ch)
order = lambda xs: sorted({clean(x) for x in xs}, key=lambda x: (RK.get(x, 99999), x))
W, H = "wiki", "hand"
IDEAS = [
 ("Who can do it", "Name a character who can use the Shadow Clone Technique", users("Shadow Clone Technique"), W),
 ("Who can do it", "Name a character who can use the Rasengan or Chidori", users("Rasengan", "Chidori", "Lightning Blade"), W),
 ("Who can do it", "Name a character who can use Sage Mode", users("Sage Mode"), W),
 ("Who can do it", "Name a character who can use the Summoning Technique", users("Summoning Technique"), W),
 ("Who can do it", "Name a character who can use Susanoo", users("Susanoo"), W),
 ("Story moments", "Name a character revived with Impure World Reincarnation", ["Hashirama Senju", "Tobirama Senju", "Hiruzen Sarutobi", "Minato Namikaze", "Madara Uchiha", "Itachi Uchiha", "Nagato", "Sasori", "Deidara", "Kakuzu", "Zabuza Momochi", "Haku", "Asuma Sarutobi", "Chiyo", "Dan Katō", "Hanzō", "Kimimaro", "Yugito Nii", "Yagura", "Rōshi", "Han", "Utakata", "Fū", "Rasa", "Mū", "Gengetsu Hōzuki", "A (Third Raikage)", "Kinkaku", "Ginkaku", "Kushimaru Kuriarare", "Jinpachi Munashi", "Jinin Akebino", "Ameyuri Ringo", "Fuguki Suikazan", "Mangetsu Hōzuki", "Shin", "Torune Aburame", "Fū (Root)", "Pakura", "Gari"], H),
 ("Story moments", "Name a character who took the Chūnin Exams", ["Naruto Uzumaki", "Sasuke Uchiha", "Sakura Haruno", "Shikamaru Nara", "Ino Yamanaka", "Chōji Akimichi", "Kiba Inuzuka", "Hinata Hyūga", "Shino Aburame", "Rock Lee", "Neji Hyūga", "Tenten", "Gaara", "Kankurō", "Temari", "Kabuto Yakushi", "Yoroi Akadō", "Misumi Tsurugi", "Dosu Kinuta", "Zaku Abumi", "Kin Tsuchi", "Oboro", "Mubi", "Kagari", "Kakashi Hatake", "Might Guy", "Obito Uchiha", "Konohamaru Sarutobi", "Moegi Kazamatsuri", "Udon Ise", "Boruto Uzumaki", "Sarada Uchiha", "Mitsuki", "Shikadai Nara", "Inojin Yamanaka", "Chōchō Akimichi", "Shinki", "Yurui", "Araya", "Metal Lee", "Iwabe Yuino", "Sumire Kakei", "Wasabi Izuno", "Namida Suzumeno", "Kurotsuchi", "Shibuki", "Fuen"], H),
 ("Story moments", "Name a jinchūriki, past or present", ["Naruto Uzumaki", "Gaara", "Killer B", "Kushina Uzumaki", "Mito Uzumaki", "Minato Namikaze", "Yugito Nii", "Yagura", "Rōshi", "Han", "Utakata", "Fū", "Rin Nohara", "Bunpuku", "Obito Uchiha", "Madara Uchiha", "Hagoromo Ōtsutsuki", "Blue B", "Fukai"], H),
 ("Story moments", "Name someone Naruto fought", ["Sasuke Uchiha", "Gaara", "Neji Hyūga", "Kiba Inuzuka", "Haku", "Zabuza Momochi", "Mizuki", "Kabuto Yakushi", "Orochimaru", "Pain", "Kakuzu", "Deidara", "Itachi Uchiha", "Obito Uchiha", "Madara Uchiha", "Kaguya Ōtsutsuki", "Momoshiki Ōtsutsuki", "Kinshiki Ōtsutsuki", "Isshiki Ōtsutsuki", "Jigen", "Toneri Ōtsutsuki", "Kurama", "Kisame Hoshigaki", "Sora", "Gamabunta", "Shukaku", "Gyūki", "Kabuto Yakushi", "Kimimaro", "Nagato", "Yugito Nii", "Yagura", "Rōshi", "Han", "Utakata", "Fū", "Matatabi", "Isobu", "Son Gokū", "Kokuō", "Saiken", "Chōmei", "Ten-Tails", "Mū", "A (Third Raikage)", "Black Zetsu", "Akamaru", "Gōzu", "Meizu", "Kakashi Hatake", "Fūka", "Delta", "Shin Uchiha", "Urashiki Ōtsutsuki"], H),
 ("Story moments", "Name someone Sasuke fought", ["Naruto Uzumaki", "Gaara", "Rock Lee", "Yoroi Akadō", "Haku", "Orochimaru", "Deidara", "Itachi Uchiha", "Killer B", "A (Fourth Raikage)", "Darui", "Mei Terumī", "Danzō Shimura", "Fū (Root)", "Torune Aburame", "Kakashi Hatake", "Kabuto Yakushi", "Madara Uchiha", "Obito Uchiha", "Kaguya Ōtsutsuki", "Momoshiki Ōtsutsuki", "Kinshiki Ōtsutsuki", "Shin Uchiha", "Isshiki Ōtsutsuki", "Jūgo", "Suigetsu Hōzuki", "Boruto Uzumaki", "Mifune", "C", "Ten-Tails", "Zabuza Momochi", "Gōzu", "Meizu", "Zaku Abumi", "Dosu Kinuta", "Kin Tsuchi", "Jigen", "Karyū", "Fubuki Kakuyoku"], H),
 ("Story moments", "Name a character who lost or had replaced an arm, a leg or an eye", ["Naruto Uzumaki", "Sasuke Uchiha", "Kakashi Hatake", "Obito Uchiha", "Gaara", "Deidara", "Jiraiya", "A (Fourth Raikage)", "Danzō Shimura", "Shisui Uchiha", "Nagato", "Might Guy", "Orochimaru", "Boruto Uzumaki", "Kawaki", "Madara Uchiha"], H),
 ("Story moments", "Name a character who was kidnapped or captured", ["Gaara", "Hinata Hyūga", "Hanabi Hyūga", "Kushina Uzumaki", "Rin Nohara", "Yugito Nii", "Rōshi", "Han", "Utakata", "Fū", "Yagura", "Naruto Uzumaki", "Sakura Haruno", "Sarada Uchiha"], H),
 ("Story moments", "Name a character who was on a Team 7", ["Naruto Uzumaki", "Sasuke Uchiha", "Sakura Haruno", "Kakashi Hatake", "Sai", "Yamato", "Boruto Uzumaki", "Sarada Uchiha", "Mitsuki", "Konohamaru Sarutobi", "Kawaki", "Minato Namikaze", "Obito Uchiha", "Rin Nohara"], H),
 ("Looks and habits", "Name a character with face markings, tattoos or a scar", ["Obito Uchiha", "Naruto Uzumaki", "Boruto Uzumaki", "Himawari Uzumaki", "Kiba Inuzuka", "Hana Inuzuka", "Tsume Inuzuka", "Gaara", "Kankurō", "Jiraiya", "Tsunade", "Sakura Haruno", "Chōji Akimichi", "Chōza Akimichi", "Chōchō Akimichi", "Itachi Uchiha", "Orochimaru", "Momoshiki Ōtsutsuki", "Kawaki", "Iruka Umino", "Ibiki Morino", "Kakashi Hatake", "Hagoromo Ōtsutsuki", "Kidōmaru"], H),
 ("Looks and habits", "Name a character who wears glasses or goggles", ["Kabuto Yakushi", "Shino Aburame", "Karin", "Sarada Uchiha", "Ebisu", "Obito Uchiha", "Konohamaru Sarutobi", "Naruto Uzumaki", "Udon Ise", "Denki Kaminarimon", "Killer B", "Katasuke Tōno"], H),
 ("Looks and habits", "Name a character who wears a mask", ["Kakashi Hatake", "Obito Uchiha", "Haku", "Kakuzu", "Zabuza Momochi", "Yamato", "Itachi Uchiha", "Yūgao Uzuki", "Sai", "Fū (Root)", "Torune Aburame", "Yoroi Akadō"], H),
 ("Looks and habits", "Name a character with a catchphrase or verbal tic", ["Naruto Uzumaki", "Boruto Uzumaki", "Shikamaru Nara", "Shikadai Nara", "Deidara", "Rock Lee", "Might Guy", "Killer B", "Tobi", "Kankurō", "Konohamaru Sarutobi", "Chōji Akimichi", "Hidan", "Sakura Haruno", "Sarada Uchiha", "Jiraiya"], H),
 ("Family", "Name a character who has a sibling", list(sib), W),
 ("Family", "Name a character who is someone's parent", list(parents), W),
 ("Family", "Name a character who has a child in Boruto", ["Naruto Uzumaki", "Hinata Hyūga", "Sasuke Uchiha", "Sakura Haruno", "Shikamaru Nara", "Temari", "Ino Yamanaka", "Sai", "Chōji Akimichi", "Karui", "Rock Lee", "Orochimaru", "Kurenai Yūhi", "Asuma Sarutobi", "Gaara", "Kaminarimon Ikkyū"], H),
 ("Family", "Name a character who lost both parents", ["Naruto Uzumaki", "Sasuke Uchiha", "Kakashi Hatake", "Nagato", "Konan", "Yahiko", "Kabuto Yakushi", "Yamato", "Gaara", "Haku", "Sai", "Iruka Umino", "Obito Uchiha", "Kimimaro", "Itachi Uchiha"], H),
]
out = []
for theme, p, ans, how in IDEAS:
    a = order(ans)
    out.append({"theme": theme, "p": p, "how": how, "n": len(a), "a": a})
json.dump(out, open("/tmp/nideas.json", "w"), ensure_ascii=False)
for o in out: print(f"{o['n']:4} {o['how']:4} {o['p']} | {', '.join(o['a'][:8])}")
