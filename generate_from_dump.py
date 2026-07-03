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

round_num = 13  # override per dump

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
    # ——————————————————————————
    # Example placeholder (replace with real content per dump):
    # articles.append({
    #     "section": "Latest",
    #     "tag": "Race Recap",
    #     "title": f"Driver Wins the {circuit} Grand Prix",
    #     "source": "DIETER VANCE, Apex International",
    #     "reporter": "DIETER VANCE",
    #     "publication": "Apex International",
    #     "content": "Full article text here...",
    #     "reporterQuote": reporter_quotes["DIETER VANCE"],
    #     "image": "Images/Generic celebrations/Screenshot 2026-07-01 133541.png"
    # })
    # ——————————————————————————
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
