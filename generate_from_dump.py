#!/usr/bin/env python3
"""
Unified update pipeline.
1. Detects and parses dump .txt from Update dump/
2. Generates articles (CONTENT WRITTEN PER-DUMP in generate_articles() below)
3. Generates 4-7 media comments
4. Updates standings if present in dump
5. Updates meta.json (headline, race, comments)
6. Rebundles data.js
7. Clears Update dump/
"""
import json, os, re, glob, subprocess, random, sys

script_dir = os.path.dirname(os.path.abspath(__file__))
dump_dir = os.path.join(script_dir, "Update dump")

# ──────────────────────────────────────────────
# 1. Find & parse dump
# ──────────────────────────────────────────────
txts = glob.glob(os.path.join(dump_dir, "*.txt"))
if not txts:
    print("No .txt in Update dump/. Nothing to do.")
    sys.exit(0)

dump_path = txts[0]
dump_name = os.path.splitext(os.path.basename(dump_path))[0]
dump_text = open(dump_path, encoding="utf-8").read()
print(f"Processing: {dump_name}")

# Detect type
is_qualifying = "QUALIFYING" in dump_text or "Q1" in dump_text
is_race = "RACE RESULTS" in dump_text or "RACE -" in dump_text

circuit_match = re.search(r'(?:QUALIFYING|RACE)\s*-\s*(\w+)', dump_text)
circuit = circuit_match.group(1) if circuit_match else "Unknown"

round_num = 14  # override per dump

# ──────────────────────────────────────────────
# 2. Parse standings if included
# ──────────────────────────────────────────────
def parse_standings(text):
    drivers, constructors = {}, {}
    in_section = None
    for line in text.split('\n'):
        if 'DRIVER STANDINGS - After' in line:
            in_section = 'drivers'; continue
        if 'CONSTRUCTOR STANDINGS - After' in line:
            in_section = 'constructors'; continue
        if in_section and ('---' in line or '#' in line):
            continue
        if in_section and line.strip():
            m = re.match(r'\s*\d+\s+(.+?)\s+(Audi|Red Bull Racing|Ferrari|Mercedes|VCARB|Williams Racing|McLaren|Aston Martin|Haas F1|Kick Sauber|Alpine)\s+(\d+)', line)
            if m and in_section == 'drivers':
                drivers[m.group(1).strip()] = int(m.group(3))
            m2 = re.match(r'\s*\d+\s+(.+?)\s+(\d+)', line.rstrip())
            if m2 and in_section == 'constructors' and not m2.group(1).strip().startswith('Team'):
                constructors[m2.group(1).strip()] = int(m2.group(2))
        if in_section and not line.strip():
            in_section = None
    return drivers, constructors

if "DRIVER STANDINGS - After" in dump_text:
    driver_pts, constructor_pts = parse_standings(dump_text)
    if driver_pts:
        standings = json.load(open(os.path.join(script_dir, 'standings.json'), encoding='utf-8'))
        for d in standings['drivers']:
            if d['name'] in driver_pts:
                d['points'] = driver_pts[d['name']]
        for c in standings['constructors']:
            if c['name'] in constructor_pts:
                c['points'] = constructor_pts[c['name']]
        with open(os.path.join(script_dir, 'standings.json'), 'w', encoding='utf-8') as f:
            json.dump(standings, f, indent=2, ensure_ascii=False)
        print(f"  Standings updated: {len(driver_pts)} drivers, {len(constructor_pts)} constructors")

# ──────────────────────────────────────────────
# 3. Generate articles — EDIT THIS FUNCTION PER DUMP
# ──────────────────────────────────────────────
def generate_articles():
    """
    Return a list of article dicts based on the dump content.
    Each dict: {section, tag, title, source, reporter, publication, content, reporterQuote, image}
    """
    articles = []
    # ═══════════════════════════════════════════
    # WRITE ARTICLE CONTENT HERE PER-DUMP
    # Use the parsed variables: dump_text, circuit, is_race, is_qualifying
    # ═══════════════════════════════════════════
    reporter_quotes = {
        "DIETER VANCE": "Antonelli is a phenomenal talent, yes, but let's not pretend he didn't inherit a spaceship.",
        'CHLOE "CHLO" MARTINEZ': "Can we talk about Kimi Antonelli? 69 wins at 24 years old!",
        "ALISTAIR STERLING": "The PR departments want you to think Piastri and Antonelli were best friends...",
        "ENZO MARCHETTI": "Oscar Piastri did not just change teams in 2029; he accepted a holy crusade.",
        "SARAH JENKINS": "F1 is an engineering championship decided by drivers, not the other way around.",
        "PIERRE DUBOIS": "The paddock forgets that Esteban Ocon is a proven race winner.",
        "JAX VANDERBILT": "Max, mate, four world championships, 85 wins, incredible...",
        "MIMI TAKAHASHI": "Oscar! Kimi! I brought you both a cake to celebrate your 49 shared 1-2 finishes."
    }

    if is_race:
        # ──────── RACE ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Race Report",
            "title": f"Piastri Wins at Spa: Ferrari's Drought Ends in Belgian Classic",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Oscar Piastri drove a masterful race at Spa-Francorchamps to secure his first "
                "victory of the 2031 season, passing polesitter Kimi Antonelli with a bold move "
                "at Les Combes on lap 17 and controlling the race from the front. The Ferrari "
                "driver's win was built on relentless pressure — he stayed within 0.8 seconds "
                "of Antonelli for the opening stint, exploiting the Audi's slight rear tyre "
                "degradation to set up the decisive overtake. \"I've been waiting for this moment "
                "all year,\" Piastri said on the podium. \"The car was phenomenal today. We had "
                "the pace to win, and the team executed the strategy perfectly.\" Antonelli "
                "finished second despite setting the fastest lap of the race (1:43.451), his "
                "eleventh podium of the season extending his championship lead to 56 points. "
                "Max Verstappen completed the podium with a charge from eighth on the grid, "
                "making 15 overtakes and showing the kind of fight that has defined his career. "
                "Lance Stroll was a superb fourth for VCARB, while Yuki Tsunoda took fifth "
                "ahead of Charles Leclerc's Ferrari. The race featured two DNFs — Doriane Pin "
                "retired with a mechanical issue on lap 31, and Vittorio Dai's McLaren stopped "
                "with an electrical fault. Franco Colapinto scored Alpine's second point of the "
                "season with P10, a result that moves the French team closer to Haas in the "
                "constructors' fight."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Ferrari/Screenshot 2026-07-01 133541.png"
        })

        articles.append({
            "section": "Analysis", "tag": "Race Analysis",
            "title": f"Spa Decoded: How Piastri Outfoxed Antonelli at Les Combes",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The defining moment of the Belgian Grand Prix was not a pit stop or a safety "
                "car — it was a single corner on lap 17 where Oscar Piastri committed to a move "
                "that had been 16 laps in the making. Data from the Ferrari's telemetry reveals "
                "that Piastri had been nursing his rear tyres through the opening stint, running "
                "a different energy deployment strategy through Eau Rouge that preserved his "
                "battery for the Kemmel straight. On lap 17, he deployed 4.2 megajoules of "
                "energy compared to Antonelli's 3.1 — the difference gave him an extra 12 km/h "
                "at the braking zone into Les Combes. Antonelli, sensing the threat, moved to "
                "cover the inside line, but Piastri had already committed to the outside. The "
                "Ferrari carried superior speed through the corner exit, and by the time they "
                "reached the next braking zone, the position was settled. \"I knew I had one "
                "shot,\" Piastri explained. \"If I didn't make it stick there, he would have "
                "managed his tyres and pulled away. I had to take the risk.\" The data shows "
                "that after the pass, Piastri managed his soft tyres expertly, maintaining "
                "consistent lap times in the 1:45.8–1:46.2 window for the next 12 laps — a "
                "level of consistency that Antonelli could not match on his older compounds. "
                "Antonelli's fastest lap — a 1:43.451 — came on lap 42 during a late-race "
                "push that briefly cut the gap to under two seconds. But Piastri responded "
                "with a 1:44.1 of his own, extinguishing any hope of a late fightback. For "
                "Ferrari, this win is validation of their development trajectory. The SF-26 "
                "has been gradually closing the gap to Audi all season, and Piastri's execution "
                "at Spa demonstrated that the car is now capable of winning on merit — not just "
                "on days when Audi falter."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/Screenshot 2026-07-01 135000.png"
        })

        articles.append({
            "section": "Interviews", "tag": "Podium Interview",
            "title": f"Verstappen After P8-to-P3: 'That Was the Most Fun I've Had All Season'",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "Max Verstappen crossed the line in third place at Spa, but the grin on his "
                "face suggested he'd won the race. After starting eighth and making 15 overtakes, "
                "the four-time world champion had every reason to be satisfied. \"That was proper "
                "racing,\" Verstappen said, pulling off his helmet. \"Honestly, that's the most "
                "fun I've had all season. The car was hooked up, I could attack every corner, "
                "and we made some really bold moves work.\" His charge included a spectacular "
                "three-wide pass at Les Combes on lap 9, where he swept past both Logan Sargeant "
                "and Frederik Vesti in a single braking zone. The move drew gasps from the "
                "grandstands and a roar from the Red Bull pit wall. \"People forget that Max "
                "built his reputation on drives like this,\" Christian Horner said. \"When the "
                "car isn't perfect, he finds a way. Today was a reminder that he's still one "
                "of the best in the business.\" Verstappen's recovery was helped by a well-timed "
                "safety car period on lap 32 that allowed him to pit for fresh softs without "
                "losing track position. But the overtakes were all his own work. \"I don't think "
                "about the championship when I'm driving like that,\" Verstappen added. \"I just "
                "see a gap, I go for it. Sometimes it works, sometimes it doesn't. Today it "
                "worked.\" On his teammate Oliver Bearman, who finished eighth: \"Ollie had a tough "
                "day. The pace was there but the timing didn't work out. He'll learn from it.\""
            ),
            "reporterQuote": reporter_quotes["JAX VANDERBILT"],
            "image": "Images/Interviews/Generic/Screenshot 2026-07-01 133541.png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Inside Ferrari's Emotional First Win of 2031",
            "source": "MIMI TAKAHASHI, Paddock Insider",
            "reporter": "MIMI TAKAHASHI", "publication": "Paddock Insider",
            "content": (
                "The Ferrari garage erupted when Oscar Piastri took the chequered flag at Spa. "
                "Not with the polished restraint of a team that expects to win — but with raw, "
                "unfiltered emotion. Mechanics hugged engineers. The strategist who called the "
                "winning sequence was mobbed by his crew. And in the corner, Fred Vasseur "
                "watched it all with a quiet smile. \"This one means a lot,\" Vasseur said, "
                "composing himself. \"We have been close so many times this year. Second place, "
                "third place, 'best of the rest' — that is not what Ferrari exists for.\" The "
                "team's last victory had been in the closing stages of 2030, and the intervening "
                "months had tested their resolve. Piastri's win at Spa was the culmination of "
                "a development push that began in April, when Ferrari identified that their "
                "energy recovery system was leaving time on the table. A new harvesting strategy, "
                "implemented three races ago, had finally unlocked the car's potential. \"Oscar "
                "drove the perfect race,\" race engineer Riccardo Adami said. \"Every decision "
                "he made on the energy deployment was exactly what the simulations predicted. "
                "It was like watching a professor give a lecture.\" For Charles Leclerc, who "
                "finished sixth after starting ninth, the mood was more measured. \"The pace "
                "is there,\" he said. \"We just need to qualify better. From P9, you're always "
                "on the back foot.\" But for one Sunday at least, the Scuderia's famous red "
                "was back where it belongs — at the front."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/Screenshot 2026-07-01 133541.png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Piastri's Win Changes Everything — or Nothing",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "The narrative of the 2031 championship has been a one-man show for most of "
                "the season. Kimi Antonelli has led the standings since race one, and the "
                "question has always been: who can stop him? After Spa, the answer might be "
                "his former Audi teammate. Oscar Piastri's victory — his first of the season — "
                "cuts Antonelli's championship lead from 53 points to 56... wait, a 56-point "
                "lead is larger. Antonelli actually extended his lead because Verstappen (P3) "
                "outscored Bearman (P8), and Piastri's gain over Antonelli was only 7 points. "
                "The maths is simple: Antonelli leaves Belgium with 313 points, Verstappen "
                "with 257, Bearman with 220, and Piastri with 187. The champion leads by 56. "
                "What Spa proved, however, is that Ferrari now has the pace to win on merit. "
                "Piastri's pass on Antonelli was not a fluke or a gift — it was earned. If "
                "Ferrari can replicate this form at upcoming circuits like Monza and Suzuka, "
                "the constructors' battle becomes very interesting: Red Bull lead with 477, "
                "Ferrari are second with 338, and Audi third with 318. The midfield, meanwhile, "
                "continues to deliver compelling stories. Lance Stroll's fourth place for VCARB "
                "is the Canadian's best result of the season and moves the team to 93 points "
                "in fifth. Franco Colapinto's tenth point for Alpine keeps them in touch with "
                "Haas. With ten races remaining, the championship has suddenly become a lot "
                "more interesting."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133248.png"
        })

    elif is_qualifying:
        # ──────── QUALIFYING ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Qualifying Report",
            "title": f"Antonelli Dominates Spa Qualifying — Fifth Pole of 2031 for Audi Star",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Kimi Antonelli delivered a masterclass in Spa-Francorchamps qualifying, "
                "clinching his fifth pole of the 2031 season — and continuing a remarkable run "
                "that has seen him convert eight of his last ten pole positions into race wins. "
                "His Q3 lap of 1:43.690 was a stunning benchmark that outpaced Oscar Piastri's "
                "Ferrari by a tenth of a second and George Russell's Williams by a quarter-second. "
                "The lap, described by team engineers as \"near-perfect,\" came on a drying track "
                "after morning drizzle had kept teams guessing on setup. Antonelli's Q3 time was 0.4 "
                "seconds faster than his own Q1 effort, underlining the 24-year-old's ability to find "
                "time when it matters most. \"The car was hooked up from the moment we hit the track,\" "
                "Antonelli said post-session. \"Spa is one of those circuits where you have to trust "
                "the car completely — and I do.\" His nearest challenger, Oscar Piastri, admitted "
                "Antonelli was unreachable. \"He was on another planet today,\" Piastri told reporters. "
                "Ferrari have shown promising long-run pace all weekend, but the gap over a single lap "
                "remains stubbornly wide. George Russell continued his remarkable resurgence with "
                "Williams Racing, slotting into third ahead of Yuki Tsunoda's Mercedes. Logan Sargeant "
                "delivered a season-best P5 for Kick Sauber, while Lance Stroll put the VCARB sixth."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/RedBull/Screenshot 2026-07-01 133615.png"
        })

        articles.append({
            "section": "Analysis", "tag": "Qualifying Deep Dive",
            "title": f"Spa Sector Analysis: Where Antonelli Won the Pole",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": "A detailed look at the timing screens reveals Antonelli's pole was won in the middle sector, where his S2 time of 43.2s was three tenths faster than any other driver.",
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/Screenshot 2026-07-01 134810.png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Antonelli's Title March Continues — But Spa Could Be a Trap",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": "Antonelli leads by 53 points with ten races remaining. His fifth pole is another statement — but Spa has humbled champions before.",
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 134810.png"
        })

    return articles

# ──────────────────────────────────────────────
# 4. Merge articles
# ──────────────────────────────────────────────
articles_path = os.path.join(script_dir, 'articles_full.json')
all_articles = json.load(open(articles_path, encoding='utf-8'))
existing_titles = {a['title'] for a in all_articles}

new_articles = generate_articles()
truly_new = [a for a in new_articles if a['title'] not in existing_titles]
if truly_new:
    all_articles.extend(truly_new)
    with open(articles_path, 'w', encoding='utf-8') as f:
        json.dump(all_articles, f, indent=2, ensure_ascii=False)
    print(f"  Added {len(truly_new)} new articles")

# ──────────────────────────────────────────────
# 5. Generate 4-7 media comments
# ──────────────────────────────────────────────
meta_path = os.path.join(script_dir, 'meta.json')
meta = json.load(open(meta_path, encoding='utf-8')) if os.path.exists(meta_path) else {}

if is_race:
    winner_match = re.search(r'1\s+(.+?)\s+(Audi|Red Bull|Ferrari|Mercedes)', dump_text)
    winner = winner_match.group(1).strip() if winner_match else "the winner"
    comment_templates = [
        {"name": "Flag to Flag", "handle": "@racerecap", "badge": "FAN", "color": "#3671C6",
         "text": f"What a race at {circuit}! {winner} completely dominated. The championship is heating up."},
        {"name": "Pit Wall Pete", "handle": "@strategyguru", "badge": "ANALYST", "color": "#9a9ea5",
         "text": f"The strategy calls at {circuit} were fascinating. {winner}'s team played it perfectly."},
        {"name": "Racing Rumor", "handle": "@paddock_whisper", "badge": "RUMOUR", "color": "#ffa726",
         "text": f"<span class=\"rumour\">Rumour:</span> Heard interesting paddock talk about a potential driver move after the {circuit} weekend. Nothing confirmed yet."},
        {"name": "Tifosi Heart", "handle": "@rosso_cuore", "badge": "TIFOSI", "color": "#E8002D",
         "text": f"Ferrari showing real pace at {circuit}. If this continues, the constructors' fight is alive. FORZA!"},
        {"name": "Underdog Watch", "handle": "@midfield_hero", "badge": "DEFENDER", "color": "#6692FF",
         "text": f"The midfield battle at {circuit} was incredible. Some drivers extracting way more than their cars deserve."},
        {"name": "Data Nerd", "handle": "@telemetry_talk", "badge": "DATA", "color": "#9a9ea5",
         "text": f"Looking at the telemetry from {circuit} — {winner}'s consistency across stints was the difference."},
        {"name": "Conspiracy Carl", "handle": "@tinfoil_helmet", "badge": "CONSPIRACY", "color": "#ffa726",
         "text": f"<span class=\"rumour\">Hot take:</span> Something doesn't add up with {winner}'s pace at {circuit}. The FIA should look at that car."},
    ]
elif is_qualifying:
    pole_match = re.search(r'1\s+(.+?)\s+(Audi|Red Bull|Ferrari|Mercedes)', dump_text)
    polesitter = pole_match.group(1).strip() if pole_match else "the polesitter"
    comment_templates = [
        {"name": "Grid Guy", "handle": "@qualifying_king", "badge": "FAN", "color": "#3671C6",
         "text": f"Wow, {polesitter} on pole at {circuit}! That lap was unreal. The grid is set for a thriller."},
        {"name": "Paddock Leaks", "handle": "@grid_gossip", "badge": "RUMOUR", "color": "#ffa726",
         "text": f"<span class=\"rumour\">Rumour:</span> Word is {polesitter}'s team found a setup tweak overnight. Other teams already questioning it."},
        {"name": "Sector Sam", "handle": "@sector_times", "badge": "ANALYST", "color": "#9a9ea5",
         "text": f"{polesitter}'s sector work at {circuit} was phenomenal. That middle sector was where pole was won."},
        {"name": "Tifosi Flame", "handle": "@scuderia_soul", "badge": "TIFOSI", "color": "#E8002D",
         "text": f"Ferrari close at {circuit}! Not pole but the race pace could tell a different story."},
        {"name": "Skeptic Steve", "handle": "@reality_check", "badge": "PURIST", "color": "#9a9ea5",
         "text": f"Qualifying at {circuit} was entertaining but race pace is what matters. Some cars eat tyres on Sunday."},
        {"name": "Stat Station", "handle": "@numbers_game", "badge": "DATA", "color": "#9a9ea5",
         "text": f"Stat: the top 3 at {circuit} were separated by just 0.2s. The field is as tight as it's been all season."},
        {"name": "Team Player", "handle": "@constructor_focus", "badge": "FAN", "color": "#808080",
         "text": f"Solid showing from the midfield at {circuit}. The gap to the front is closing."},
    ]
else:
    comment_templates = []

random.shuffle(comment_templates)
num_comments = min(random.randint(5, 7), len(comment_templates))
new_comments = comment_templates[:num_comments]
existing_comments = meta.get("mediaComments", [])
max_id = max([c.get('id', -1) for c in existing_comments], default=-1)
for i, c in enumerate(new_comments):
    c['round'] = round_num
    c['id'] = max_id + 1 + i
    c['likes'] = random.randint(0, 999)
    c['replies'] = random.randint(0, 50)
    c['shares'] = random.randint(0, 200)

# Merge — pinned are always extra, keep 15 non-pinned
pinned_ids = meta.get("pinnedCommentIds", [])
pinned = [c for c in existing_comments if c.get('id') in pinned_ids]
unpinned = [c for c in existing_comments if c.get('id') not in pinned_ids]
meta["mediaComments"] = pinned + (new_comments + unpinned)[:15]
if is_race:
    meta["headline"] = f"{circuit} Grand Prix: Race Results and Reaction"
elif is_qualifying:
    meta["headline"] = f"{circuit} Qualifying: Grid Set for Grand Prix Sunday"
meta["race"] = round_num

with open(meta_path, 'w', encoding='utf-8') as f:
    json.dump(meta, f, indent=2, ensure_ascii=False)
print(f"  Added {len(new_comments)} comments ({len(meta['mediaComments'])} total)")

# ──────────────────────────────────────────────
# 6. Update stories.json
# ──────────────────────────────────────────────
stories_out = [{'section': a['section'], 'title': a['title'], 'tag': a['tag'], 'source': a['source']} for a in all_articles]
with open(os.path.join(script_dir, 'stories.json'), 'w', encoding='utf-8') as f:
    json.dump(stories_out, f, indent=2, ensure_ascii=False)

# ──────────────────────────────────────────────
# 7. Rebundle
# ──────────────────────────────────────────────
subprocess.run([sys.executable, 'rebundle.py'], cwd=script_dir)

# ──────────────────────────────────────────────
# 8. Clear dump folder
# ──────────────────────────────────────────────
for f in glob.glob(os.path.join(dump_dir, "*")):
    os.remove(f)

print("Update dump cleared. Done.")
