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

round_num = 16  # override per dump  # Vegas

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
            "title": f"Antonelli Wins Vegas Thriller: Championship Leader Strikes Back After Red Flag Drama",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Kimi Antonelli delivered a statement drive under the Las Vegas lights, "
                "overcoming a red flag and a fierce battle with Charles Leclerc to take his "
                "eighth win of the 2031 season — the 70th of his career — and extend his championship lead to 49 points. "
                "Starting third, the Audi driver used a brilliant overcut strategy and superior "
                "tyre management to leapfrog the front-runners during the pit window, then "
                "held his nerve through a chaotic restart following a lap 40 red flag to "
                "cross the line 2.3 seconds clear of Leclerc's Ferrari. \"That was the hardest "
                "race I've had to win all year,\" Antonelli said, the Las Vegas skyline "
                "reflecting off his trophy. \"The conditions were tricky, the red flag reset "
                "everything, and Charles pushed me every single lap. But the car was incredible "
                "tonight.\" The race was defined by a thrilling first 20 laps in which Antonelli, "
                "polesitter Yuki Tsunoda, and Oscar Piastri traded times within a second — a "
                "three-way battle that produced some of the closest racing of the season. "
                "Antonelli's decisive moment came when he stayed out three laps longer than "
                "his rivals during the first pit window, nursing his intermediate tyres to "
                "perfection and emerging with track position that he would never surrender. "
                "Leclerc finished second after a stunning drive from fifth on the grid, while "
                "Max Verstappen completed the podium with a composed recovery from sixth. "
                "Carlos Sainz was the driver of the day for Williams, climbing from 15th to "
                "fifth, while Pierre Gasly produced a remarkable charge from 21st to ninth, "
                "executing 30 overtakes in one of the finest midfield performances of the season."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Race Analysis",
            "title": f"Vegas Decoded: How Antonelli's Overcut Won the Race",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The Las Vegas Grand Prix will be remembered for the red flag, the restart, "
                "and the duels under the lights. But the race was won in a three-lap window "
                "on lap 17 that will be studied in engineering rooms for months. Kimi "
                "Antonelli's overcut on Oscar Piastri and Yuki Tsunoda was the defining "
                "strategic move of the 2031 season — a perfectly executed sequence that "
                "transformed a potential podium into a race-winning advantage. The data "
                "tells the story clearly. Antonelli, running third on lap 15, was 1.2 "
                "seconds behind Tsunoda when the leaders began their pit window. Rather "
                "than following them in, Audi's strategists kept Antonelli on track for "
                "three additional laps — a decision that required him to extract maximum "
                "performance from tyres that were already 17 laps old. \"We knew the "
                "undercut was the default play,\" Audi's strategy director explained. "
                "\"Everyone expected it. We decided the overcut was higher risk but higher "
                "reward. Kimi had to deliver, and he did.\" Antonelli's in-lap on lap 18 "
                "was a masterclass in tyre management: he set a 1:37.441, the fastest lap "
                "of the race at that point, creating enough of a gap to rejoin ahead of "
                "both Tsunoda and Piastri. The numbers are stark: Antonelli gained 0.8 "
                "seconds on his out-lap alone compared to what Tsunoda had managed on fresh "
                "tyres, a testament to how well he had preserved his rubber through the "
                "opening stint. The red flag on lap 40 reset the race and created a new "
                "dynamic, but Antonelli's restart management was equally impressive — he "
                "held off Leclerc through turns 1 and 2 with textbook defensive driving, "
                "then pulled a 1.5-second gap within five laps to secure the win — the 70th of his career, putting him in an exclusive club of drivers to reach that milestone."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Driver Interview",
            "title": f"Gasly's P21-to-P9 Charge: 'I Passed More Cars Tonight Than in My Whole Career'",
            "source": "JAX VANDERBILT, Paddock Insider",
            "reporter": "JAX VANDERBILT", "publication": "Paddock Insider",
            "content": (
                "Pierre Gasly crossed the line in ninth place at Las Vegas, climbed out of "
                "his Kick Sauber, and stood beside the car for a long moment, breathing "
                "hard. He had just completed one of the most remarkable charges in recent "
                "memory — from 21st on the grid to a points-paying ninth, executing 30 "
                "overtakes in a race that saw more passing than any other this season. "
                "\"I don't think I've ever passed that many cars in my entire career, let "
                "alone one race,\" Gasly said, still catching his breath. \"Every lap was "
                "a battle. I was fighting from the first corner to the last.\" The Frenchman's "
                "drive was built on a series of bold moves in the opening laps, where he "
                "gained seven positions before the first pit window. His tyre management "
                "through the middle stint was exceptional — he ran 22 laps on a set of "
                "intermediates that most teams expected to last only 18, gaining track "
                "position as his rivals were forced into earlier stops. \"The car was "
                "incredible tonight,\" Gasly said. \"We made some changes after qualifying "
                "that transformed the balance. I could push in sectors where I had no "
                "confidence yesterday. That's the difference.\" The result is Gasly's "
                "first points finish since joining Kick Sauber mid-season, and it moves "
                "the Swiss team to ninth in the constructors' championship — ahead of Haas "
                "for the first time in 2031. \"This is why you never give up,\" he added. "
                "\"If you'd asked me after qualifying if points were possible, I'd have "
                "said no. But racing is 300 kilometres, not one lap. And tonight, we "
                "proved that.\""
            ),
            "reporterQuote": reporter_quotes["JAX VANDERBILT"],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Sainz's Vegas Masterclass: From P15 to P5 for Williams' Best Result of 2031",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "Carlos Sainz has been quietly rebuilding his career at Williams Racing "
                "since leaving Ferrari at the end of 2030. But in Las Vegas, the Spanish "
                "driver delivered a performance that served as a reminder to the entire "
                "paddock that he remains one of the most complete drivers on the grid. "
                "Starting 15th after a difficult qualifying session that saw him fail to "
                "set a time in Q2 due to a mechanical issue, Sainz sliced through the "
                "field with relentless precision, executing 26 overtakes and making 23 "
                "defensive moves to cross the line in fifth place — Williams' best result "
                "of the 2031 season. \"This one feels special,\" Sainz said, his race suit "
                "still dripping with sweat. \"When you start that far back, you have to "
                "take risks. Every overtake is a gamble. But the car was hooked up tonight, "
                "and I was in a rhythm where I felt like I could pass anyone.\" His charge "
                "included a spectacular four-car pass on lap 23, where Sainz used the "
                "slipstream down the Strip to sweep past three midfield cars in a single "
                "braking zone — a move that drew gasps from the Williams pit wall and "
                "was immediately replayed on the broadcast feed. \"Carlos drove with "
                "absolute commitment tonight,\" Williams team principal James Vowles said. "
                "\"He's been delivering performances like this all season, but tonight "
                "was the first time the result fully reflected the talent. This is the "
                "Carlos Sainz we signed.\" The result moves Sainz to 17 points for the "
                "season and lifts Williams to 81 points in the constructors' championship, "
                "firmly in sixth place and closing on VCARB ahead. For a team that was "
                "ninth at the halfway point, the trajectory is unmistakable."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Antonelli Answers: Championship Lead Back to 49 After Dominant Vegas Win",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "After two weekends of questions about whether his championship lead was "
                "shrinking, Kimi Antonelli delivered the only answer that matters in Vegas: "
                "a race win. The Italian's eighth victory of the 2031 season — the 70th of his career — extends his "
                "lead over Max Verstappen to 49 points — 346 to 297 — and restores the "
                "status quo after Verstappen's Albert Park win had cut the gap to 39. "
                "The constructors' championship picture is shifting too. Red Bull still "
                "lead with 527 points, but Ferrari's double finish (Leclerc P2, Piastri "
                "P4) has closed the gap to 126 points, while Audi's win moves them to "
                "351 points in third — just 50 behind Ferrari. \"We needed this,\" "
                "Antonelli admitted. \"Not just for the points, but for the momentum. "
                "Vegas could have been a difficult weekend after qualifying, but the "
                "team executed perfectly and we came away with maximum points.\" For "
                "Verstappen, third place was damage limitation after a qualifying that "
                "left him sixth on the grid. \"We didn't have the pace to win tonight,\" "
                "he said. \"The car was better than yesterday, but not good enough. We "
                "need to understand why.\" The midfield battle continues to deliver "
                "stories. Pierre Gasly's ninth place for Kick Sauber moves the Swiss "
                "team ahead of Haas in the constructors' for the first time this season, "
                "while Esteban Ocon's sixth place for Aston Martin lifts them to eighth "
                "in the standings. Carlos Sainz's fifth place was Williams' best result "
                "of the year and moves him to 12th in the driver's championship. With "
                "eight races remaining, the season is entering its decisive phase."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133309.png"
        })

    elif is_qualifying:
        # ──────── QUALIFYING ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Qualifying Report",
            "title": f"Tsunoda Stuns Vegas: Mercedes Ace Takes Pole on the Strip",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Yuki Tsunoda delivered the standout moment of the 2031 season so far, "
                "claiming a brilliant pole position under the Las Vegas lights with "
                "a stunning 1:33.648 — his fourth career pole and a lap that left the Mercedes garage in disbelief "
                "and sent shockwaves through the paddock. The Japanese driver's Q3 effort "
                "was 0.726 seconds clear of Oscar Piastri's Ferrari, a margin unheard of "
                "at this level of the sport. \"I nearly cried on the in-lap,\" Tsunoda "
                "admitted, his voice trembling. \"I've been waiting for this my whole "
                "career. To do it here, in Vegas, under the lights — it's everything.\" "
                "Tsunoda's lap was a masterclass in low-grip management, perfectly "
                "negotiating the slippery Vegas surface that had caught out several of "
                "his rivals. His sector-two time through the high-speed sweeps was three "
                "tenths faster than anyone else — a margin that proved decisive on a "
                "circuit where track evolution played a significant role throughout the "
                "session. Kimi Antonelli qualified third for Audi, while Max Verstappen "
                "could only manage sixth after struggling with rear grip through the "
                "slower corners. For Williams, George Russell continued his remarkable "
                "season with fourth place, and Logan Sargeant's tenth marked another Q3 "
                "appearance for the resurgent Kick Sauber team."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Qualifying Deep Dive",
            "title": f"Vegas Sector Analysis: How Tsunoda Found Time No One Else Could",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The timing screens from Las Vegas qualifying reveal a performance that "
                "deserves to be studied. Yuki Tsunoda's pole lap of 1:33.648 was not just "
                "quick — it was dominant in a way that single-lap qualifying rarely produces. "
                "His advantage of 0.726 seconds over Oscar Piastri in second place was the "
                "largest pole margin of the 2031 season by a significant margin. Telemetry "
                "data shows Tsunoda's advantage was concentrated in sector two, where he "
                "gained three tenths on the field through the high-speed sweeps. The "
                "Mercedes driver carried an average of 5 km/h more through the flat-out "
                "kink at turn 7 than any other driver, a margin that points to exceptional "
                "confidence in the car's rear stability. \"I could feel the rear was planted "
                "from the first lap of Q3,\" Tsunoda explained. \"In Vegas, if you don't "
                "trust the rear, you lose a tenth in every corner. Today I trusted it "
                "completely.\" Kimi Antonelli's third place was a damage-limitation exercise "
                "after Audi struggled with front graining through the slow-speed sections, "
                "while Max Verstappen's sixth place was his worst qualifying result since "
                "Imola. The Red Bull driver lost time in sector three, where the tight "
                "walls and low-grip surface punished his aggressive corner-entry style. "
                "Logan Sargeant's tenth place for Kick Sauber was another quiet statement "
                "from the American, whose consistency across the three qualifying segments "
                "has become one of the underrated stories of the season."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Pole Reaction",
            "title": f"Tsunoda on Vegas Pole: 'I've Dreamed of This Since I Was a Kid'",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "The moment Yuki Tsunoda crossed the line in Q3, the timing screen flashed "
                "P1 and the Mercedes garage exploded. Engineers hugged. Toto Wolff punched "
                "the air. And in the cockpit, Tsunoda sat motionless for ten seconds, his "
                "helmet still on, processing what he had just done. \"I couldn't move,\" "
                "Tsunoda said, finally pulling his helmet off to reveal a face streaked "
                "with tears and sweat. \"I just sat there thinking about every single step "
                "that got me here. My parents. My first go-kart. Every engineer who believed "
                "in me when the results weren't coming.\" The moment was particularly "
                "significant given Tsunoda's journey to this point. After a difficult start "
                "to his F1 career with VCARB, he moved to Mercedes in 2028 and spent three "
                "seasons as the team's second driver, scoring podiums but never quite "
                "reaching the top step. \"People wrote me off so many times,\" he said. "
                "\"They said I was too emotional, too inconsistent, that I'd never be a "
                "front-runner. I kept those articles. I read them when I need motivation.\" "
                "Toto Wolff called the pole \"one of the most emotional moments I've "
                "experienced in this sport\" and confirmed that Tsunoda's contract extension, "
                "announced earlier this month, now looks like \"the best decision we've made "
                "in years.\" For Mercedes, Tsunoda's pole is a statement of intent — the "
                "team that has been fourth in the constructors' championship all season "
                "suddenly looks like a genuine threat for race wins."
            ),
            "reporterQuote": reporter_quotes['CHLOE "CHLO" MARTINEZ'],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Sargeant's Quiet Q3 Streak: How Sauber Became the Midfield's Biggest Surprise",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "While the spotlight in Las Vegas fell on Yuki Tsunoda's historic pole, "
                "a quieter but no less remarkable story unfolded further down the timing "
                "screens. Logan Sargeant qualified tenth for the second consecutive weekend, "
                "extending Kick Sauber's unexpected Q3 streak and cementing the American "
                "driver's reputation as one of the most improved performers on the grid. "
                "\"Two Q3 appearances in a row — that's not luck anymore,\" Sargeant said "
                "with a satisfied smile. \"That's consistency. The car is getting better "
                "every weekend, and I'm understanding how to extract the maximum from it.\" "
                "Sauber's turnaround has been one of the quietest but most impressive "
                "stories of the 2031 season. At the halfway point, the team had zero points "
                "and looked destined for last place in the constructors' championship. Now, "
                "with 12 points and two consecutive Q3 appearances, they sit level with Haas "
                "and within striking distance of Aston Martin. \"The upgrade package we "
                "introduced in Singapore has transformed the car,\" technical director "
                "James Key explained. \"The correlation between the wind tunnel data and "
                "on-track performance has been the best I've seen in my career. Logan's "
                "feedback has been instrumental in fine-tuning the setup.\" For Sargeant, "
                "the upturn in form has personal significance. The 31-year-old American "
                "has faced persistent speculation about his future in the sport, with "
                "several young drivers waiting in the wings. \"I don't think about the "
                "noise,\" he said. \"I think about the next corner, the next session, the "
                "next race. If I deliver performances like this, everything else takes care "
                "of itself.\" Sauber's resurgence adds another layer to a midfield battle "
                "that is shaping up to be one of the closest in recent memory."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Verstappen's Vegas Struggle: Championship Window Cracks Open for Antonelli",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "Max Verstappen's sixth-place qualifying in Las Vegas is not a disaster "
                "in isolation — he started eighth at Spa and finished third — but the "
                "pattern is becoming harder to ignore. The Red Bull driver has now been "
                "outqualified by teammate Oliver Bearman in four of the last six races, "
                "and his gap to the front row in Vegas — over a full second — was his "
                "largest of the season. \"We're missing something on the low-grip "
                "circuits,\" Verstappen admitted. \"The car has pace on high-downforce "
                "tracks, but when the surface is slippery, we can't get the rear to "
                "behave. We need to understand why.\" The timing of Verstappen's struggles "
                "is particularly significant. With Kimi Antonelli starting third and "
                "championship rival Oscar Piastri second, the gap at the top of the "
                "standings could shift dramatically on Sunday. Antonelli leads Verstappen "
                "by 39 points — a margin that could grow to 46 points if he finishes "
                "ahead of the Dutchman in Vegas. \"Every weekend Verstappen doesn't "
                "maximise the result, the door opens a little wider for Antonelli,\" "
                "one senior paddock analyst noted. \"The question is whether Red Bull "
                "can solve their low-grip issues before the title slips away.\" For "
                "the constructors' championship, the picture is more stable. Red Bull "
                "still hold a 141-point lead over Ferrari, and even a difficult weekend "
                "in Vegas is unlikely to threaten that advantage. But with nine races "
                "remaining, the driver's championship is suddenly looking like a contest "
                "again — and Verstappen knows he cannot afford many more weekends like this."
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
# 7. Redistribute images
# ──────────────────────────────────────────────
subprocess.run([sys.executable, 'cleanup_images.py'], cwd=script_dir)

# ──────────────────────────────────────────────
# 8. Rebundle
# ──────────────────────────────────────────────
subprocess.run([sys.executable, 'rebundle.py'], cwd=script_dir)

# ──────────────────────────────────────────────
# 9. Clear dump folder
# ──────────────────────────────────────────────
for f in glob.glob(os.path.join(dump_dir, "*")):
    os.remove(f)

print("Update dump cleared. Done.")
