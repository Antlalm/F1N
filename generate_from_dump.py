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

round_num = 15  # override per dump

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
            "title": f"Verstappen Conquers Albert Park: Dominant Win Closes Championship Gap",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Max Verstappen delivered a masterclass in wet-weather management at Albert Park, "
                "converting pole position into a commanding victory that cuts Kimi Antonelli's "
                "championship lead to 39 points. The Red Bull driver controlled the race from the "
                "front, navigating treacherous damp conditions in the opening laps before pulling "
                "away from Charles Leclerc's Ferrari to win by 4.2 seconds. \"This is exactly what "
                "we needed,\" Verstappen said, spraying champagne on the podium. \"The start was "
                "tricky — there was a lot of standing water on the racing line — but once the "
                "track dried, the car was incredible.\" Verstappen's fourth win of the season "
                "was built on a flawless start that kept him ahead of Leclerc through the first "
                "corner, followed by a series of fastest laps that stretched his lead to over "
                "three seconds by lap 10. Leclerc finished second after a gritty drive that "
                "included 10 overtakes and 15 defensive moves, while Oscar Piastri completed "
                "the podium with a charge from sixth on the grid — passing Oliver Bearman with "
                "a bold move through turns 9 and 10 on lap 28. \"The car had great race pace,\" "
                "Piastri said. \"We probably had the speed to challenge for the win, but track "
                "position is everything at Albert Park.\" Theo Pourchaire scored a brilliant "
                "fourth for McLaren — his best result of the season — while Oliver Bearman "
                "struggled to fifth after starting third. Antonelli had a quiet afternoon, "
                "rising from fifth to sixth with 17 overtakes but unable to challenge the cars "
                "ahead, while Logan Sargeant scored Kick Sauber's first points of the season "
                "with a superb eighth place."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Race Analysis",
            "title": f"Albert Park Decoded: How Verstappen Controlled the Race from the Front",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The story of the Australian Grand Prix was written in the first three laps. "
                "Max Verstappen's start was crucial — a textbook launch that kept him ahead of "
                "Charles Leclerc into turn 1 — but it was his tyre management in the damp "
                "conditions that followed that defined the race. Telemetry data shows Verstappen "
                "was two-tenths slower than Leclerc through sectors one and two on lap 2, "
                "but he was preserving his intermediate tyres through the wet patches. By lap 7, "
                "as the racing line dried, Verstappen's patience paid off: he set the fastest "
                "lap of the race so far, a 1:19.932, pulling 1.2 seconds clear of Leclerc in "
                "a single tour. \"The key was not pushing too hard too early,\" Verstappen "
                "explained. \"I could see the dry line forming. I just had to wait for it.\" "
                "His sector-two advantage through the fast sweeps was decisive — he carried "
                "an average of 4 km/h more through turns 6-9 than any other driver in the "
                "first stint. Further down the field, Yuki Tsunoda's charge from 17th to 7th "
                "was the standout performance. The Mercedes driver made 11 overtakes and 27 "
                "defensive moves, with his race engineer describing his pace through the "
                "middle sector as \"exceptional.\" Logan Sargeant's eighth place for Kick "
                "Sauber was built on consistency — his lap time variance was the lowest of "
                "any driver in the top ten."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Driver Interview",
            "title": f"Tsunoda's Melbourne Masterclass: From P17 to P7 in a Single Stint",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "Yuki Tsunoda had arguably the worst starting position of any driver in the "
                "top ten — 17th on the grid after a disastrous Q1 that saw him eliminated in "
                "18th. But by the time the chequered flag fell at Albert Park, the Mercedes "
                "driver had carved through the field to seventh place, delivering a performance "
                "that even his harshest critics had to applaud. \"I was so angry after "
                "qualifying,\" Tsunoda admitted. \"I sat in my driver room for an hour just "
                "thinking about what went wrong. But I knew the race pace was there. I just "
                "had to prove it.\" Prove it he did. Tsunoda gained six positions in the "
                "first three laps alone, using the damp conditions to exploit the Mercedes' "
                "superior traction out of the slow corners. By lap 15, he was already in "
                "the top ten. \"The car was amazing in the wet patches,\" he said. \"I could "
                "feel exactly where the grip was, and I just kept attacking.\" His battle "
                "with George Russell on lap 24 was the highlight — a clean, wheel-to-wheel "
                "fight through turns 3 and 4 that had the Mercedes pit wall holding its breath. "
                "\"Yuki drove like a man possessed today,\" Toto Wolff said. \"That was the "
                "kind of drive that wins you championships. Not today, but one day.\" Tsunoda's "
                "result moves him to 154 points, solidifying his hold on sixth in the standings."
            ),
            "reporterQuote": reporter_quotes["CHLOE \"CHLO\" MARTINEZ"],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Sargeant's Redemption: Inside Kick Sauber's First Points of 2031",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "When Logan Sargeant crossed the line in eighth place at Albert Park, the "
                "Kick Sauber garage erupted with a noise that had not been heard all season. "
                "The Swiss team's first points of 2031 had been a long time coming — 15 races "
                "of near-misses, mechanical failures, and agonisingly close finishes that had "
                "left the team rooted to the bottom of the constructors' championship. \"I "
                "can't describe what this means,\" Sargeant said, his voice cracking with "
                "emotion. \"The team has worked so hard. We've had so many races where we "
                "deserved points and didn't get them. Today, everything came together.\" The "
                "American driver's race was a study in patience and tyre management. Starting "
                "14th, he avoided the chaos of the opening laps and settled into a rhythm "
                "that his race engineer described as \"the most consistent stint of his "
                "career.\" His lap times in the middle of the race — a string of 1:19.0s — "
                "were as fast as the leaders, and his pass on Esteban Ocon for ninth on "
                "lap 36 was executed with the confidence of a driver who knew his car was "
                "faster. \"We've been telling Logan that the points would come if he kept "
                "delivering performances like this,\" team principal Alessandro Alunni Bravi "
                "said. \"Today was proof that patience and hard work are rewarded in this "
                "sport.\" The result moves Sauber level with Haas on 12 points in the "
                "constructors' championship — a battle that could define the team's season."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Verstappen Cuts the Gap: Championship Fight Intensifies After Melbourne",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "The numbers after the Australian Grand Prix tell a fascinating story. Kimi "
                "Antonelli still leads the championship with 321 points, but Max Verstappen's "
                "dominant win at Albert Park has cut the gap from 56 points to 39 — the "
                "smallest it has been since round five. Verstappen's fourth win of the season "
                "is a reminder that the four-time world champion is not going quietly. \"We're "
                "building momentum,\" he said after the race. \"The car is getting better, and "
                "I'm driving as well as I ever have.\" The constructors' championship is even "
                "tighter at the top: Red Bull now lead with 512 points, Ferrari are second "
                "with 371, and Audi third with 326. Red Bull's 1-5 finish (Verstappen P1, "
                "Bearman P5) delivered 35 points — a crucial haul that extends their lead "
                "over Ferrari to 141 points. For Antonelli, P6 was his worst finish since "
                "round two, but the Italian's 17 overtakes showed his determination to "
                "salvage damage. \"Not every weekend can be perfect,\" he said philosophically. "
                "\"We didn't have the pace today, but we limited the damage. Next week is "
                "another chance.\" The midfield continues to produce compelling narratives. "
                "Theo Pourchaire's fourth place for McLaren moves the Woking team to seventh "
                "in the constructors', while Logan Sargeant's eighth for Kick Sauber opens "
                "up a new front in the battle at the back."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133309.png"
        })

    elif is_qualifying:
        # ──────── QUALIFYING ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Qualifying Report",
            "title": f"Verstappen Strikes First in Melbourne: Red Bull Ace Takes Pole at Albert Park",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Max Verstappen delivered a statement lap at Albert Park on Saturday, claiming "
                "pole position for the Australian Grand Prix with a stunning 1:22.849 — his "
                "fourth pole of the 2031 season and a warning to the paddock that the four-time "
                "champion is far from finished. The Red Bull driver beat Charles Leclerc's Ferrari "
                "by 0.149 seconds, with teammate Oliver Bearman completing an all-Red Bull front-row "
                "lockout in third. \"The car came alive in Q3,\" Verstappen said after the session. "
                "\"We've been chasing setup all weekend, but when it counted, we found the sweet "
                "spot. This track rewards commitment, and I had full confidence in the car.\" "
                "Verstappen's lap was built on a dominant middle sector, where he carried "
                "incredible speed through the fast sweeps of turns 6 through 9. The Dutchman "
                "gained three tenths on Leclerc in that section alone — a margin that proved "
                "decisive. For Red Bull, it was a return to form after a mixed run of races "
                "where Audi and Ferrari had taken turns at the front. \"We needed this,\" "
                "Christian Horner admitted. \"Max has been driving brilliantly all year, but "
                "the results haven't always reflected it. This pole is justice.\" Leclerc, "
                "who recovered from a disastrous Q1 that saw him 14th after a braking issue, "
                "called his front-row start \"a miracle\" and vowed to fight for the win on "
                "Sunday. George Russell was an excellent fourth for Williams, while championship "
                "leader Kimi Antonelli could only manage fifth — his worst qualifying result of "
                "the season."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Qualifying Deep Dive",
            "title": f"Albert Park Sector Analysis: How Verstappen Carved Out Pole",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The timing screens from Albert Park qualifying tell a clear story: Max "
                "Verstappen won this pole in the middle sector, and he won it with pure "
                "car control. While Charles Leclerc was faster in sector one by 0.05 seconds "
                "and sector three by 0.02 seconds, Verstappen's advantage in sector two — "
                "the high-speed sweeps through turns 6 to 9 — was a staggering 0.22 seconds. "
                "Telemetry data shows Verstappen carried 6 km/h more through the flat-out "
                "kink at turn 7, a corner where the Red Bull has struggled at previous rounds. "
                "The team made a setup change overnight, softening the rear anti-roll bar by "
                "two clicks, which allowed Verstappen to rotate the car more aggressively "
                "without losing rear traction. \"The balance was perfect,\" Verstappen explained. "
                "\"I could feel exactly where the limit was, and I could push right up to it "
                "every lap.\" Leclerc's recovery from Q1 (where he was 14th after locking up "
                "at turn 3) was remarkable in its own right. He improved by over a full second "
                "between Q1 and Q3, showing the Ferrari's race pace potential. But on a single "
                "lap, Verstappen was untouchable. The data also reveals a fascinating story "
                "further down the grid: George Russell's fourth place was built on sector-three "
                "dominance, where his Williams was quicker than any car on the grid. Kimi "
                "Antonelli, who starts fifth, was held back by understeer in the middle sector "
                "and could not extract the Audi's peak performance through the high-speed "
                "corners that define Albert Park."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Pole Reaction",
            "title": f"Leclerc's Q1 Nightmare to Front Row: 'I Thought We Were Out'",
            "source": "MIMI TAKAHASHI, Paddock Insider",
            "reporter": "MIMI TAKAHASHI", "publication": "Paddock Insider",
            "content": (
                "Charles Leclerc sat in the Ferrari garage after Q1 with his head in his "
                "hands. His first flying lap had been ruined by a lock-up at turn 3, and "
                "his second was compromised by traffic. With one minute remaining, he was "
                "14th — staring elimination in the face. \"I honestly thought we were out,\" "
                "Leclerc admitted after qualifying. \"I made a mistake, and in qualifying at "
                "Albert Park, if you make one mistake, the track bites you. I sat in the "
                "garage thinking about what I'd tell the team.\" But Leclerc's final lap "
                "of Q1 was a masterpiece. He found a gap in traffic, put together a near-perfect "
                "sector one, and dragged the Ferrari into Q2 by three hundredths of a second. "
                "From there, the comeback was relentless. In Q2, he was second. In Q3, he "
                "split the Red Bulls with a 1:22.998 — good enough for the front row. \"I "
                "don't know how I did it,\" he said with a grin. \"The car was there all "
                "along, I think. I just needed to get out of my own way.\" His teammate "
                "Oscar Piastri will start sixth, while the Ferrari pit wall admitted they "
                "were \"relieved\" to have Leclerc on the front row given the Q1 scare. "
                "\"That was the drive of a champion,\" Fred Vasseur said. \"Not because he "
                "set the fastest time — but because he refused to accept defeat.\""
            ),
            "reporterQuote": reporter_quotes["MIMI TAKAHASHI"],
            "image": "Images/Interviews/Ferrari/PiastriInterview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Inside Red Bull's Overnight Setup Change That Unlocked Pole",
            "source": "JAX VANDERBILT, Paddock Insider",
            "reporter": "JAX VANDERBILT", "publication": "Paddock Insider",
            "content": (
                "Friday practice at Albert Park had been a struggle for Red Bull. Max Verstappen "
                "was fourth in FP1 and sixth in FP2, complaining of rear instability through "
                "the high-speed sector two. The car that had dominated Spa two weeks ago seemed "
                "to have lost its way. \"We went back to the factory data on Thursday night,\" "
                "Red Bull chief engineer Paul Monaghan revealed. \"We compared the telemetry "
                "from Albert Park 2030 with what we were seeing on Friday. There was a clear "
                "discrepancy in the rear suspension behaviour.\" The solution came at 11:47 PM "
                "local time, when Monaghan and his team decided to soften the rear anti-roll "
                "bar by two clicks and adjust the rear wing angle by half a degree. It was a "
                "small change — but it transformed the car. The moment Verstappen drove out of "
                "the garage for Q1 on Saturday, the data dashboards in the Red Bull garage lit "
                "up. His sector-two times were immediately two tenths faster than anything he'd "
                "done on Friday. \"You could see it in his driving,\" Monaghan said. \"He was "
                "attacking the corners again. That's the Max we know.\" The overnight fix is "
                "the latest example of Red Bull's ability to turn a weekend around. With "
                "Verstappen on pole and Bearman third, the constructors' leaders are perfectly "
                "positioned to extend their advantage on Sunday."
            ),
            "reporterQuote": reporter_quotes["JAX VANDERBILT"],
            "image": "Images/Behind The Scenes/RedBull/Factory (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Verstappen's Pole Statement: Title Fight Far From Over",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "Kimi Antonelli starts fifth for the Australian Grand Prix — his worst "
                "qualifying position of the 2031 season — and while a 56-point championship "
                "lead means he can afford the occasional off-day, the narrative around this "
                "title fight is shifting. Max Verstappen's pole at Albert Park is his fourth "
                "of the season and a clear signal that the four-time world champion is not "
                "content to settle for second-best. With three wins to Antonelli's seven, "
                "Verstappen needs a run of victories to close the gap — and Albert Park, "
                "a circuit where he has won three times in his career, is the perfect place "
                "to start. \"The championship isn't over,\" Verstappen said firmly. \"There "
                "are still plenty of races left, and if we can keep performing like this, "
                "we can make things very interesting.\" The constructors' battle also sees "
                "Red Bull in a commanding position: starting first and third, they have the "
                "chance to extend their 139-point lead over Ferrari. For Antonelli, the "
                "weekend is not a disaster — the Audi has shown strong race pace on Friday's "
                "long runs — but it is a reminder that even dominant champions have off-weekends. "
                "How he responds on Sunday will define the next phase of this championship."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133309.png"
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
