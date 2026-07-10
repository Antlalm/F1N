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
# Detect type — check primary header, not just substring
quali_match = re.search(r'^(?:SPRINT )?QUALIFYING', dump_text, re.MULTILINE)
race_match = re.search(r'^(?:SPRINT )?RACE(?! (?:NOTE|RESULT))', dump_text, re.MULTILINE)
is_sprint_quali = bool(quali_match and quali_match.group().startswith('SPRINT'))
is_sprint_race = bool(race_match and race_match.group().startswith('SPRINT'))
is_qualifying = bool(quali_match) and not is_sprint_quali
is_race = bool(race_match) and not is_sprint_race

circuit_match = re.search(r'(?:SPRINT )?(?:QUALIFYING|RACE)\s*-\s*(\w+)', dump_text)
circuit = circuit_match.group(1) if circuit_match else "Unknown"

round_num = 18  # Montreal GP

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
            "title": f"Antonelli Wins Montreal Chaos: Championship Leader Survives Red Flag, Dominates Canadian GP",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Kimi Antonelli survived a chaotic Canadian Grand Prix that saw a massive "
                "multi-car crash eliminate four drivers and forced a red flag on lap 32, "
                "claiming his third victory of the season with a commanding drive from "
                "third on the grid in what was widely regarded as the most entertaining "
                "race of the season so far, with at least seven different lead changes "
                "and four safety car periods across the 70-lap distance. The Audi "
                "driver's win — his seventh career "
                "victory and third in the last five races — was built on impeccable "
                "tyre management and a flawless restart that allowed him to hold off "
                "Oliver Bearman and Max Verstappen through the closing stages. \"That "
                "was insane, even by Montreal standards,\" Antonelli "
                "said on the podium, still catching his breath. \"The crash, the red flag, "
                "the restart — it had everything. I'm just so proud of the team for "
                "keeping me focused through all the chaos.\" The race was turned on its "
                "head on lap 32 when Oscar Piastri, exiting the pits, drove directly "
                "into the path of Charles Leclerc who had just hit the barrier — the "
                "collision taking out Yuki Tsunoda and Arvid Lindblad in a chain reaction "
                "that brought out the red flags. The safety cars and the 25-minute red flag "
                "period completely reshaped the race, creating opportunities for strategic "
                "gambles that several midfield teams seized with both hands. Bearman "
                "finished second after a strong drive from the front row, but could never "
                "quite match Antonelli's pace through the final sector where the Audi "
                "seemed to have a significant grip advantage. Verstappen completed the "
                "podium after dropping from pole to third, a result that will frustrate "
                "the Dutchman given his qualifying dominance. Logan Sargeant drove the "
                "race of his life to finish fourth from 21st on the grid, passing 25 cars "
                "in one of the greatest recovery drives in recent memory. The American "
                "driver's medium-tyre strategy in the first stint was complemented by a "
                "bold switch to softs during the red flag, giving him the grip he needed "
                "to carve through the field in the restart phase. Frederik Vesti took a "
                "superb fifth for Mercedes after starting 19th, gaining 30 positions "
                "through a combination of clever strategy and bold overtakes at the "
                "hairpin. Lance Stroll delighted the home crowd with sixth from 15th on "
                "the grid, passing 24 cars in a drive that reminded everyone why he is "
                "considered one of the grid's best racers on his day. Carlos Sainz "
                "finished seventh for Williams, George Russell took eighth, Esteban Ocon "
                "was ninth for Aston Martin after a quiet but effective drive from 11th, "
                "and Pierre Gasly rounded out the points in tenth after starting 20th, "
                "capping an impressive recovery that included the fastest lap of the "
                "race. The race was run in dry conditions with track temperatures reaching 25 "
                "degrees Celsius, and the multiple safety car periods and red flag created "
                "a race of strategy, survival, and stunning recovery drives that will be "
                "remembered as a defining moment of the 2031 championship season."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Race Analysis",
            "title": f"Montreal Chaos Decoded: How Antonelli's Restart Won the Race",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The Canadian Grand Prix was decided in a single moment — the restart "
                "after the red flag on lap 32 — when Kimi Antonelli launched his Audi "
                "off the line with a precision that caught polesitter Max Verstappen "
                "completely off guard. The championship leader's getaway was so clean "
                "that he had pulled a 0.4-second gap by the time the field reached the "
                "first corner, a margin that effectively ended the battle for the lead. "
                "\"The restart was everything,\" Antonelli said. \"I knew Max would be "
                "defending the inside line into Turn 1, so I committed to the outside. "
                "The car had so much grip that I was alongside him before the braking "
                "zone.\" The telemetry data shows Antonelli's reaction time at the "
                "restart was 0.12 seconds faster than Verstappen's — the difference "
                "between a good start and a race-winning one. From there, Antonelli "
                "controlled the race with the authority of a championship leader, "
                "managing his tyre degradation through the final 25 laps while keeping "
                "Bearman at a comfortable 1.5-second distance. The pre-restart phase "
                "of the race was dominated by the massive lap-32 crash that eliminated "
                "four cars. Piastri, exiting the pits after his sole stop, was "
                "unfortunate to emerge directly in front of Leclerc, who had just "
                "made contact with the barrier. The Ferrari-on-Ferrari collision was "
                "a nightmare for the Scuderia, taking out both of their cars and "
                "ending what had been a promising afternoon. Logan Sargeant's drive "
                "from 21st to fourth deserves its own analysis. The American driver "
                "made 25 overtakes in a race where passing was far from straightforward, "
                "with his medium-tyre strategy in the first stint allowing him to gain "
                "positions steadily through the opening phase without taking unnecessary "
                "risks. By the time the red flag flew, he had already climbed to 12th "
                "through a series of well-judged overtakes at the hairpin, where his "
                "car's traction advantage was most pronounced. His pace after the "
                "restart was particularly impressive — he was the fastest driver on "
                "track for five consecutive laps, pulling clear of Vesti and Stroll "
                "who had also made impressive progress through the field. Vesti gained "
                "14 positions from 19th to 5th, an extraordinary recovery that Mercedes "
                "will credit to their bold decision to stay out during the first safety "
                "car period. Stroll's charge from 15th to 6th gave the home crowd "
                "something to cheer, with the Canadian making audacious passes at the "
                "hairpin and the final chicane that drew roars from the grandstands. "
                "The contrasting strategies between the midfield teams were one of the "
                "most fascinating aspects of the race — those who switched to soft "
                "tyres during the red flag gained track position immediately but faced "
                "significant late-race degradation, while those who stayed on mediums "
                "struggled for grip at the restart but had stronger tyre life in the "
                "final ten laps. Kick Sauber's decision to put Sargeant on softs paid "
                "off handsomely, while Alpine's choice to leave Gasly on mediums left "
                "him vulnerable in the closing stages. The telemetry data from the "
                "restart phase shows that Sargeant gained 0.3 seconds per lap through "
                "the hairpin alone compared to the drivers around him."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Driver Interview",
            "title": f"Sargeant's Montreal Miracle: From P21 to P4 in a Career-Defining Drive",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "Logan Sargeant sat in his Kick Sauber garage long after the chequered "
                "flag, staring at the timing screen that showed his name in fourth place "
                "— 12 points, his best result in Formula 1, achieved from 21st on the "
                "grid at one of the most chaotic races in recent memory. The American "
                "driver's performance in Montreal will be remembered as one of the "
                "greatest recovery drives of the 2031 season, an afternoon where "
                "everything clicked into place. \"I don't even know what to say,\" "
                "Sargeant said, his voice hoarse from shouting over the engine noise. "
                "\"From 21st to fourth — that's not something you plan. That's "
                "something you dream about. The car was phenomenal today. Every "
                "overtake stuck, every strategy call worked, and I just kept pushing.\" "
                "Sargeant's drive was built on a bold medium-tyre strategy in the first "
                "stint that allowed him to run longer than most of the field while "
                "preserving his tyre life for the crucial middle phase. By the time "
                "the red flag brought everyone together on lap 32, he had already "
                "climbed from 21st to 12th through a series of well-executed overtakes "
                "at the hairpin and the final chicane, where his car's traction "
                "advantage was most evident. \"The car had unbelievable traction "
                "through the slow-speed corners,\" he explained. \"I could carry more "
                "speed through the hairpin than anyone around me, and that made passing "
                "so much easier. Every time I came up behind someone, I knew I had a "
                "move within two laps.\" The red flag was the turning point of his "
                "race. While many drivers opted for medium tyres at the restart, "
                "Sauber made the bold call to put Sargeant on softs — a decision "
                "that gave him explosive grip in the first five laps after the "
                "restart. He gained five positions in the first three laps alone, "
                "passing both Aston Martins and George Russell in a dazzling sequence "
                "that drew gasps from the commentary team. \"The soft tyres were "
                "incredible at the restart,\" Sargeant said. \"I had so much grip "
                "that I was carrying speed into corners that felt impossible. The "
                "car was dancing beneath me.\" His defense in the final ten laps, "
                "when the soft tyres began to degrade, was equally impressive. "
                "Frederik Vesti in the faster Mercedes was closing at over a second "
                "per lap, but Sargeant positioned his car perfectly through the "
                "final chicane, forcing Vesti to take the longer route around the "
                "outside. \"Logan drove like a man possessed today,\" the Kick "
                "Sauber team representative said. \"We knew he had this potential, "
                "but to see him deliver it on race day, under pressure, in these "
                "conditions — it's a special moment for him and for the team.\" "
                "The result moves Sargeant to 24 points for the season and lifts "
                "Kick Sauber to 28 points in the constructors' championship, "
                "pulling them clear of Haas and closing to within 23 points of "
                "Aston Martin for eighth place. For a driver who has often been "
                "overshadowed by his more celebrated teammates across his career, "
                "Sargeant's Montreal masterclass is a reminder that talent and "
                "determination can produce extraordinary results when everything "
                "aligns on a single Sunday afternoon."
            ),
            "reporterQuote": reporter_quotes['CHLOE "CHLO" MARTINEZ'],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Ferrari's Montreal Nightmare: Inside the Lap-32 Disaster That Took Out Both Cars",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "The Ferrari garage at Circuit Gilles Villeneuve had experienced highs "
                "and lows this season, but nothing could have prepared the Scuderia for "
                "the horror of lap 32. Oscar Piastri, rejoining the track after his "
                "sole pit stop, emerged from the pit exit directly into the path of "
                "Charles Leclerc — who had just clattered the barrier moments earlier "
                "after brushing the wall with his rear tyre through the final chicane. "
                "The collision was catastrophic, with Piastri's Ferrari T-boning "
                "Leclerc's car at the exit of the final chicane, sending debris across "
                "the track in a shower of carbon fiber and tyre smoke. The chain "
                "reaction collected Yuki Tsunoda and Arvid Lindblad, who were following "
                "close behind and had nowhere to go as the Ferraris bounced back onto "
                "the racing line at the worst possible angle. \"I came out of the pits "
                "and suddenly there was a car sideways across the track,\" Piastri "
                "said, still shaken in the aftermath. \"There was nothing I could do. "
                "I saw Charles hit the wall and then he was just there in the middle "
                "of the track. It's a nightmare.\" The red flag that followed gave the "
                "entire paddock time to process what had happened. Both Ferraris were "
                "out — their second double DNF of the season and the most costly in "
                "terms of championship implications. Both drivers were uninjured but "
                "devastated, sitting in silence in the medical centre as the replay "
                "was shown on the screens above them. Leclerc, who had been running "
                "sixth at the time of his initial brush with the wall, was particularly "
                "frustrated. \"I made a small mistake — just touched the wall with my "
                "rear tyre after the final chicane — and it spiraled from there,\" "
                "Leclerc admitted, his voice barely above a whisper. \"I didn't expect "
                "Oscar to be there when I rejoined. It was a racing incident, but it "
                "hurts. It hurts a lot.\" For Ferrari, the result is a disaster for "
                "the constructors' championship. With both cars scoring zero points, "
                "the gap to Red Bull has grown to 163 points, and Audi have closed to "
                "within 51 points of the Scuderia in third. What looked like a "
                "promising weekend after Piastri qualified fourth and Leclerc sixth "
                "has turned into arguably the lowest point of Ferrari's season. \"This "
                "is not how we wanted this weekend to go,\" Ferrari team principal "
                "Frederic Vasseur said, his face pale as he addressed the media. \"We "
                "had the pace to be competitive today. To come away with nothing is "
                "devastating. But we will rebuild. This team has been through worse.\" "
                "The Montreal nightmare is a setback that could define Ferrari's "
                "season — and not in a good way. The team has suffered double DNFs "
                "only three times in the last decade, and each has had championship "
                "consequences that took months to recover from. Team members were "
                "seen consoling each other in the garage long after the red flag had "
                "been withdrawn, the silence broken only by the sound of data being "
                "downloaded from the wrecked cars."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Antonelli Extends Lead After Montreal: Bearman Closes on Verstappen, Sauber Surges",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "The championship picture after the Canadian Grand Prix has been "
                "transformed by a race that had everything — triumph, disaster, and "
                "a red flag that reshaped the title fight. Kimi Antonelli's victory "
                "moves him to 387 points, extending his lead over Max Verstappen to "
                "50 points after the Dutchman could only manage third from pole. "
                "Oliver Bearman's second place moves him to 269 points, now 118 "
                "behind Antonelli but crucially only 68 behind Verstappen in the "
                "battle for second. For Antonelli, Montreal was a statement victory "
                "that showcased every quality a championship contender needs — pace, "
                "composure under pressure, and the ability to capitalize when rivals "
                "stumble. His 25-point haul combined with Verstappen's 15 means he "
                "has extended his championship lead at a circuit where pre-race "
                "expectations suggested the Red Bulls would dominate. \"Kimi drove "
                "a champion's race today,\" Audi sporting director Beat Zehnder said. "
                "\"The restart was the moment the championship was won. He was "
                "perfect when it mattered most, and that is what separates good "
                "drivers from champions.\" The biggest movers in the standings are "
                "Logan Sargeant, who jumps from 15th to 12th with his 12-point haul "
                "of fourth place, and Frederik Vesti, whose fifth-place finish — "
                "achieved after gaining 14 positions from 19th on the grid — moves "
                "him to 68 points in ninth place overall. Lance Stroll's sixth place "
                "adds another 8 points to his season total of 98, keeping VCARB in "
                "contention for fifth in the constructors' championship. For Ferrari, "
                "the Montreal race is a disaster that will take weeks to recover from. "
                "Both drivers scored zero points — the first time this season the "
                "Scuderia has come away empty-handed from a Grand Prix. The "
                "constructors' gap to Red Bull has grown to 163 points, and with "
                "Audi now just 51 points behind Ferrari in third, the Scuderia's "
                "grip on second place is suddenly precarious. Red Bull now have 607 "
                "points to Ferrari's 446, while Audi's 392 points puts them within "
                "striking distance of a team that has dominated the constructors' "
                "championship for much of the past decade. In the midfield, Kick "
                "Sauber's 14-point haul — Sargeant's 12 points plus Gasly's fastest "
                "lap bonus — lifts them to 28 points and ninth place, closing to "
                "within 23 points of Aston Martin for eighth. Williams sit fifth "
                "with 116 points after another strong showing from Sainz and Russell, "
                "while VCARB hold sixth with 106 points, their lead over Williams "
                "now down to just 10 points, with VCARB needing a strong response "
                "at the next round. With seven races remaining and multiple "
                "title battles still alive, every position in every battle across "
                "the grid is becoming increasingly valuable. For Bearman, the gap to "
                "Verstappen in the drivers' championship is now just 68 points — the "
                "closest he has been all season — while Piastri's DNF drops him to "
                "fourth on 214 points, now 55 behind his Ferrari teammate Leclerc. "
                "The next race cannot come soon enough for the midfield contenders, "
                "while Antonelli will be counting the days until he can extend his "
                "championship lead even further."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133309.png"
        })

    elif is_qualifying:
        # ──────── QUALIFYING ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Qualifying Report",
            "title": f"Verstappen Dominates Montreal Qualifying: Red Bull 1-2 Clinches Pole at Circuit Gilles Villeneuve",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Max Verstappen delivered a statement performance at Circuit Gilles "
                "Villeneuve, claiming pole position for the Canadian Grand Prix with "
                "a commanding lap of 1:10.469 that led a Red Bull 1-2 lockout of the "
                "front row. The Dutchman's time was 0.027 seconds clear of teammate "
                "Oliver Bearman, giving Red Bull their third front-row sweep of the "
                "season at a circuit where power and braking stability are paramount. "
                "\"The car was hooked up from Q1,\" Verstappen said. \"Montreal is one "
                "of those tracks where you need to commit fully to the kerbs, and "
                "today I felt like I could push to the absolute limit.\" Kimi Antonelli "
                "qualified third for Audi, 0.109 seconds off the pace, while Oscar "
                "Piastri took fourth for Ferrari. The surprise of the session came "
                "from Carlos Sainz, who put his Williams fifth on the grid — the "
                "Spaniard's best qualifying result of the season. Charles Leclerc "
                "could manage only sixth for Ferrari, while George Russell completed "
                "a strong Williams showing with seventh. Theo Pourchaire continued "
                "his impressive rookie season by taking eighth for McLaren, and "
                "Esteban Ocon and Isack Hadjar rounded out the top ten."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Qualifying Deep Dive",
            "title": f"Montreal Sector Analysis: How Verstappen's Braking Dominance Sealed Pole",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The timing data from Montreal qualifying reveals that Max Verstappen's "
                "pole lap was built on exceptional braking performance through the "
                "circuit's three heavy braking zones. The Dutchman's minimum speeds "
                "through the hairpin and the final chicane were 4 km/h higher than "
                "Oliver Bearman's, translating to a 0.15-second advantage through "
                "the slow-speed sections alone. \"Montreal is all about confidence "
                "under braking,\" Verstappen explained. \"You have to trust that the "
                "rear will stay stable when you turn in, and today I had that "
                "confidence from the first lap of Q3.\" Bearman's second place, just "
                "0.027 seconds adrift, was a strong rebound after his sprint qualifying "
                "victory, but the data shows he lost time through the final chicane "
                "where he was 0.09 seconds slower than his teammate. Kimi Antonelli's "
                "third place was built on exceptional consistency — his three Q3 laps "
                "varied by only 0.05 seconds — but he lacked the ultimate braking "
                "performance to challenge the Red Bulls. Carlos Sainz's fifth place "
                "was the standout midfield performance. The Williams driver's Q3 lap "
                "was 0.366 seconds off pole but crucially ahead of both Ferraris, "
                "a result that validates Williams' development direction. \"Carlos "
                "drove a phenomenal lap,\" Williams team principal James Vowles said. "
                "\"We knew we had a car that suited Montreal's low-downforce layout, "
                "but fifth place exceeds our expectations.\" For Charles Leclerc, "
                "sixth place was a disappointment after he had shown promising pace "
                "in practice. The Ferrari driver struggled with rear instability "
                "through the final chicane in Q3, losing two-tenths to his teammate "
                "in that sector alone."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Qualifying Reaction",
            "title": f"Tsunoda's Q2 Exit: Mercedes Driver Left to Rue Costly Mistake at Montreal",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "Yuki Tsunoda sat in his Mercedes garage, head in his hands, after a "
                "qualifying session that promised so much but delivered so little. "
                "The Japanese driver had looked strong through the early segments, "
                "posting times that would have been good enough for the top eight in "
                "Q3, but a costly mistake at the final chicane on his Q2 flyer left "
                "him in 11th place — 0.013 seconds away from advancing. \"I just "
                "locked the rear into the final chicane,\" Tsunoda said, frustration "
                "evident in his voice. \"It was such a small mistake, but at this "
                "level, that's all it takes. I left a tenth and a half on the table, "
                "and that was the difference between making Q3 and sitting in the "
                "garage watching.\" Tsunoda's time of 1:11.196 was just 0.067 seconds "
                "slower than Isack Hadjar's 1:11.159 that secured the final Q3 spot. "
                "Had Tsunoda found just a single hundredth through the final sector, "
                "he would have advanced to the top ten shootout. \"Yuki is hurting, "
                "and he should be,\" Mercedes team principal Toto Wolff said. \"He "
                "has been phenomenal all season, but Montreal is a track that punishes "
                "the smallest mistake. He will learn from this and come back stronger "
                "on Sunday.\" The result is particularly frustrating for Tsunoda given "
                "that Mercedes teammate Frederik Vesti also failed to make Q3, "
                "qualifying 19th. The German manufacturer will start both cars outside "
                "the top ten for only the second time this season, a significant "
                "setback in their battle with Audi for third in the constructors' "
                "championship. \"We have a fast car,\" Tsunoda insisted. \"The pace "
                "was there today. I just didn't put it together when it mattered. "
                "Sunday is a new day, and I'll be pushing to make up for this "
                "disappointment.\" With 11 points separating Mercedes from Audi "
                "in the constructors' standings, Tsunoda's qualifying miss could "
                "have significant championship implications."
            ),
            "reporterQuote": reporter_quotes['CHLOE "CHLO" MARTINEZ'],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Sainz Stuns in Montreal: Williams' Veteran Delivers Best Qualifying of 2031",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "The Williams garage erupted when Carlos Sainz's Q3 time flashed onto "
                "the timing screens — fifth fastest, 0.366 seconds off pole but "
                "crucially ahead of both factory Ferraris and within striking distance "
                "of the Audis. For a team that has been fighting at the edge of the "
                "top six all season, Sainz's performance in Montreal was a breakthrough. "
                "\"This feels incredible,\" Sainz said, the smile visible even through "
                "his helmet as he climbed from the car. \"Montreal has always been a "
                "special track for me. The low-downforce layout suits my driving style, "
                "and today the car was phenomenal. Every change we made through the "
                "session moved us forward.\" Sainz's lap of 1:10.835 was built on "
                "exceptional performance through the first sector, where he was "
                "sixth-fastest, and the final sector, where he was seventh. But it "
                "was his consistency across all three segments — the smallest time "
                "variance of any driver in the top eight — that made the difference. "
                "\"Carlos is a master of tracks like this,\" Williams head of "
                "performance Dave Robson said. \"He understands exactly where to find "
                "time and where to manage risk. His feedback through the practice "
                "sessions was invaluable in getting the car into the right window.\" "
                "For Williams, the result is more than just a single strong qualifying "
                "session. With George Russell also qualifying seventh, the team has "
                "two cars in the top seven for the first time since the early rounds "
                "of the season. The combined result moves Williams to within striking "
                "distance of VCARB in the battle for fifth in the constructors' "
                "championship. \"This is what we've been building toward,\" Vowles "
                "said. \"We have two drivers who can extract the maximum from the car, "
                "and today they both delivered. If we can convert this into points on "
                "Sunday, it changes the trajectory of our season.\" For Sainz, the "
                "result is also personal — a reminder at 38 years old that he still "
                "belongs among the sport's elite."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Red Bull Lockout Sends Message: Verstappen and Bearman Dominate as Antonelli Settles for P3",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "Red Bull Racing's front-row lockout in Montreal qualifying is a "
                "statement that will reverberate through the championship battle. "
                "With Max Verstappen on pole and Oliver Bearman alongside him, "
                "the team has put itself in the strongest possible position for "
                "Sunday's Canadian Grand Prix — and sent a clear message to Kimi "
                "Antonelli that the title fight is far from over. For Verstappen, "
                "his second pole in three races represents a return to the form "
                "that defined his early season dominance. After a mid-season slump "
                "where he was outqualified by Bearman on multiple occasions, "
                "Verstappen has reasserted himself as the benchmark in qualifying "
                "trim. \"This was a statement drive,\" Red Bull team principal "
                "Christian Horner said. \"Max was under pressure after Silverstone, "
                "and he responded in the best possible way. When he's at his best, "
                "there's no one faster on a single lap.\" For Antonelli, third "
                "place is a solid but unspectacular result. The championship leader "
                "was 0.109 seconds off Verstappen's pace — a gap that is manageable "
                "but will require a strong start and strategic nous to overcome on "
                "Sunday. \"Third is not where we want to be,\" Antonelli admitted. "
                "\"But the race is long, and Montreal is a track where anything can "
                "happen. We'll fight.\" Carlos Sainz's fifth place for Williams is "
                "a significant boost for the midfield team, while Charles Leclerc's "
                "sixth for Ferrari is a disappointment that leaves the Scuderia "
                "needing a strong race to maintain their constructors' challenge. "
                "With Red Bull's front-row lockout and Ferrari's struggles, the "
                "constructors' championship gap could widen significantly on Sunday. "
                "For Williams, Sainz's fifth and Russell's seventh represent the "
                "team's best qualifying result of the season and a reminder that "
                "the midfield battle is intensifying as the season enters its final "
                "phase. With 10 points separating Williams from VCARB in the fight "
                "for fifth, Sunday's race could be pivotal."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133309.png"
        })

    elif is_sprint_quali:
        # ──────── SPRINT QUALIFYING ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Sprint Qualifying Report",
            "title": f"Bearman Strikes First in Montreal: Red Bull Ace Claims Sprint Pole in Wet-Dry Thriller",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Oliver Bearman laid down a marker at Circuit Gilles Villeneuve, "
                "claiming sprint pole position for the Montreal weekend with a "
                "commanding performance through all three sprint qualifying segments. "
                "The Red Bull driver's SQ3 lap of 1:12.006 was 0.120 seconds clear of "
                "Oscar Piastri's Ferrari, establishing Bearman as the man to beat "
                "for Saturday's sprint race. The session was characterized by "
                "rapidly changing track conditions as a weather system moved through "
                "the Montreal area, with drivers forced to adapt their approach "
                "through each segment. Bearman was the only driver to improve his "
                "time from SQ2 to SQ3, finding grip where others lost it. \"The "
                "track was changing every lap,\" Bearman said. \"You had to be "
                "constantly adjusting your braking points and entry speed. In the "
                "end, it was about who could read the conditions best, and today "
                "that was us.\" Piastri's second place was a strong result for "
                "Ferrari, while Kimi Antonelli took third for Audi — a solid "
                "recovery after a difficult Silverstone weekend. Esteban Ocon "
                "continued his impressive Aston Martin form with fourth, while "
                "Max Verstappen could manage only fifth after struggling with "
                "rear grip through the final chicane. Franco Colapinto was the "
                "surprise of the session, taking seventh for Alpine and outqualifying "
                "his teammate Zane Maloney by six positions."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Sprint Qualifying Deep Dive",
            "title": f"Montreal Sector Secrets: How Bearman Found Time When the Track Was Slipperiest",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The sprint qualifying data from Montreal tells a fascinating story "
                "of tyre temperature management in marginal conditions. While most "
                "drivers saw their lap times plateau or worsen through SQ3 as the "
                "track lost grip, Oliver Bearman found an extra two-tenths — and "
                "the telemetry shows exactly where. Bearman's sector-two time on "
                "his pole lap was 38.442 seconds, two-tenths faster than anyone "
                "else in the final segment. The sector, which includes the "
                "treacherous final chicane and the exit onto the pit straight, "
                "has historically been where races are won and lost in Montreal, "
                "and Bearman's ability to carry more speed through the kerbs while "
                "maintaining traction was the difference. \"Oliver was phenomenal "
                "through the final sector,\" Red Bull engineer Tom Hartley confirmed. "
                "\"He was gaining time where others were losing it. That's the mark "
                "of a driver who is completely in tune with the car.\" Kimi "
                "Antonelli's third place was built on exceptional consistency — "
                "his lap times across SQ1, SQ2, and SQ3 varied by only 0.177 "
                "seconds, the smallest spread of any driver in the top five. But "
                "he lacked the ultimate pace to challenge Bearman, particularly "
                "through the medium-speed corners of sector one. Franco Colapinto's "
                "seventh place was the standout midfield performance. The Alpine "
                "driver's SQ2 time of 1:13.002 was within 0.8 seconds of Bearman's "
                "pole — a remarkable achievement for a car that has struggled for "
                "one-lap pace all season. \"Franco is extracting everything from "
                "the car and more,\" Alpine's head of performance noted. For "
                "Max Verstappen, fifth place was a disappointment. The world "
                "champion reported rear instability through the final chicane "
                "in both SQ2 and SQ3, suggesting a setup direction that didn't "
                "pay off in the changing conditions."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Sprint Qualifying Reaction",
            "title": f"Colapinto Stuns the Paddock: Alpine's Surprise Star Shines in Montreal Sprint Qualifying",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "The Alpine garage erupted when Franco Colapinto's SQ2 time appeared "
                "on the timing screens — seventh fastest, ahead of both Mercedes "
                "drivers and within striking distance of the Ferraris. For a team "
                "that has spent most of the season fighting at the back of the grid, "
                "Colapinto's performance in Montreal sprint qualifying felt like "
                "a breakthrough. \"I knew we had a good car this weekend,\" Colapinto "
                "said, still catching his breath after climbing out of the cockpit. "
                "\"From the first lap of FP1, I felt something different. The balance "
                "was there, the confidence was there. When you have a car that does "
                "what you ask it to do, you can push to the limit — and today I felt "
                "like I could push.\" The Argentine driver's time of 1:13.002 in SQ2 "
                "was just 0.786 seconds off Bearman's pace, and crucially he "
                "outqualified teammate Zane Maloney by six positions — a margin that "
                "will do wonders for his confidence and his standing within the team. "
                "\"Franco has been working incredibly hard behind the scenes,\" Alpine "
                "team principal Oliver Oakes said. \"He's been studying the data, "
                "working with the engineers on setup, and it's all coming together. "
                "Seventh in sprint qualifying at Montreal is a big result for us.\" "
                "For Colapinto, the result is validation of a difficult journey back "
                "to form. After a strong rookie season in 2025, he endured a "
                "difficult 2026 campaign and was written off by many in the paddock. "
                "His 2031 season has been quietly solid, but this Montreal weekend "
                "feels different. \"I never stopped believing in myself,\" Colapinto "
                "said. \"Even when people were saying I didn't deserve the seat, I "
                "kept working. Days like today make all the hard work worth it.\" "
                "With Alpine fighting for 10th in the constructors' championship, "
                "Colapinto's performance could be the spark the team needs."
            ),
            "reporterQuote": reporter_quotes['CHLOE "CHLO" MARTINEZ'],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Garage Report",
            "title": f"Stroll's Montreal Promise: Home Hero Shows Pace Before SQ2 Exit",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "The Canadian flags were waving, the crowd was roaring, and Lance "
                "Stroll was flying. For one glorious segment of sprint qualifying "
                "at Circuit Gilles Villeneuve, the VCARB driver looked like a "
                "genuine contender, topping SQ1 with a lap of 1:12.831 that was "
                "faster than both Ferraris and within 0.6 seconds of Max Verstappen. "
                "But sprint qualifying in Montreal is unforgiving, and Stroll's "
                "momentum came to a crashing halt in SQ2 when he could manage only "
                "13th. \"The car was phenomenal in SQ1,\" Stroll said, the "
                "disappointment evident in his voice. \"I was pushing to the limit, "
                "the car was responding, and the crowd was incredible. But in SQ2, "
                "the track changed. The grip level dropped, and I couldn't find the "
                "same confidence through the hairpin.\" Stroll's SQ1 pace was no "
                "fluke — his time would have been good enough for seventh in SQ3, "
                "highlighting how dramatically the conditions shifted. His SQ2 time "
                "of 1:13.062 was 0.231 seconds slower, a drop-off that was larger "
                "than any other driver in the top 15. \"The track evolution caught "
                "us out,\" VCARB race engineer Tom Hartley admitted. \"We made a "
                "setup change between segments that we thought would help in the "
                "cooling conditions, but it went the wrong way. Lance had to drive "
                "around a balance issue that we created.\" For the Montreal crowd, "
                "Stroll's SQ1 performance was a tantalizing glimpse of what could "
                "have been. The home hero has not stood on a sprint podium since "
                "2028, and the hunger to deliver in front of his home fans is "
                "palpable. \"We'll learn from this,\" Stroll said. \"The pace is "
                "there. We just need to put it together across all three segments. "
                "Tomorrow is a new day.\" With VCARB battling Williams for fifth "
                "in the constructors' championship, Stroll's pace — even if "
                "inconsistent — is a positive sign for a team that needs both "
                "drivers scoring points."
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Championship Rivals Set for Sprint Showdown: Top Five Within 0.6s at Montreal",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "The sprint qualifying order at Montreal has set up a fascinating "
                "championship subplot for Saturday's sprint race. With Oliver "
                "Bearman on pole, Kimi Antonelli in third, and Max Verstappen in "
                "fifth, the top three in the drivers' championship are separated "
                "by just two positions on the grid and 0.336 seconds in lap time. "
                "For Antonelli, the championship leader arriving in Montreal with "
                "a 39-point advantage over Verstappen, third place represents a "
                "solid but unspectacular start to the weekend. The Audi driver "
                "was 0.162 seconds off Bearman's pace — a gap that is concerning "
                "but not catastrophic given that sprint races offer limited points. "
                "\"We're in the fight,\" Antonelli said. \"Bearman is quick, but "
                "sprint races are about race craft, not just qualifying pace. I "
                "think we can make progress on Saturday.\" Verstappen's fifth place "
                "is the more worrying result for Red Bull. The four-time world "
                "champion was 0.336 seconds off his teammate's pace — a gap that "
                "will raise questions about whether the team is fully optimizing "
                "both cars. \"I just didn't have the rear grip in the final "
                "segment,\" Verstappen said. \"We'll look at the data and figure "
                "out what went wrong.\" The midfield battle is equally compelling. "
                "Franco Colapinto's seventh place for Alpine is the team's best "
                "qualifying result of the season, while Esteban Ocon's fourth for "
                "Aston Martin continues a run of strong form that has lifted the "
                "team to eighth in the constructors' championship. Yuki Tsunoda "
                "in eighth for Mercedes will be looking to maximize points in the "
                "sprint after a frustrating session where he couldn't improve in "
                "SQ3. With eight points available for the sprint win and the top "
                "eight scoring, Saturday's race could have significant championship "
                "implications — particularly if Antonelli and Verstappen finish "
                "behind Bearman."
            ),
            "reporterQuote": reporter_quotes["PIERRE DUBOIS"],
            "image": "Images/Standings Watch/Generic/Screenshot 2026-07-01 133309.png"
        })

    elif is_sprint_race:
        # ──────── SPRINT RACE ARTICLES ────────
        articles.append({
            "section": "Latest", "tag": "Sprint Race Report",
            "title": f"Antonelli Answers Back: Championship Leader Dominates Montreal Sprint in Wet Conditions",
            "source": "DIETER VANCE, Apex International",
            "reporter": "DIETER VANCE", "publication": "Apex International",
            "content": (
                "Kimi Antonelli delivered a commanding response to his Silverstone "
                "disappointment, charging from third on the grid to win the Montreal "
                "sprint race in wet conditions that showcased every ounce of his "
                "championship pedigree. The Audi driver's pass on polesitter Oliver "
                "Bearman through the final chicane on lap 5 was the decisive moment "
                "of the 15-lap sprint, and from there he controlled the race with "
                "the authority of a driver determined to reclaim the narrative. "
                "\"I needed this,\" Antonelli said, the relief evident in his voice. "
                "\"Silverstone was a tough weekend, and I wanted to show that I "
                "could bounce back. The car was phenomenal in the wet — we made "
                "some changes after qualifying that transformed the balance.\" "
                "Max Verstappen finished second after a late-race charge that "
                "brought him within 0.8 seconds of Antonelli at the flag, while "
                "Bearman completed the podium in third after struggling with tyre "
                "temperatures in the closing laps. Yuki Tsunoda took fourth for "
                "Mercedes in a quiet but effective drive, gaining four positions "
                "from his starting spot of eighth. George Russell was fifth for "
                "Williams, while Charles Leclerc could manage only sixth after "
                "a first-lap moment that cost him two positions."
            ),
            "reporterQuote": reporter_quotes["DIETER VANCE"],
            "image": "Images/Latest/Generic/On track (1).png"
        })

        articles.append({
            "section": "Analysis", "tag": "Sprint Race Analysis",
            "title": f"Montreal Sprint Decoded: How Antonelli Turned the Tables on Bearman",
            "source": "SARAH JENKINS, Pit Wall Analytics",
            "reporter": "SARAH JENKINS", "publication": "Pit Wall Analytics",
            "content": (
                "The Montreal sprint race was decided by a single moment of "
                "genius from Kimi Antonelli on lap 5, but the story of how he "
                "turned a third-place start into a race victory is a masterclass "
                "in tyre management and opportunistic racing. The key phase came "
                "between laps 3 and 7, when Antonelli closed a 0.6-second gap to "
                "Bearman in just four laps, consistently posting sector times "
                "that were two-tenths faster through the technical final sector. "
                "The pass itself at the final chicane was a study in precision — "
                "Antonelli committed to the outside line, trusting that the wet "
                "track would provide enough grip to carry him around the outside "
                "of Bearman's Red Bull. \"I could see Ollie was struggling with "
                "rear grip through the hairpin,\" Antonelli explained. \"Every lap "
                "he was losing a little bit of time there. I knew if I could stay "
                "within a second, I'd have a chance at the chicane.\" Once in the "
                "lead, Antonelli's management of the wet conditions was exemplary. "
                "His lap times between laps 6 and 12 were the most consistent of "
                "any driver in the top five, with a variance of just 0.4 seconds "
                "across seven laps in deteriorating conditions. Max Verstappen's "
                "charge from fifth to second was equally impressive, with the "
                "Red Bull driver making three decisive overtakes in the opening "
                "six laps. His move on Oscar Piastri through the hairpin on lap 4 "
                "was the pass of the race, executed with the kind of late-braking "
                "audacity that has defined his career. For Bearman, third place "
                "was a case of what might have been. After dominating sprint "
                "qualifying, he led the opening laps but could not match "
                "Antonelli's pace once the Audi found its tyre window."
            ),
            "reporterQuote": reporter_quotes["SARAH JENKINS"],
            "image": "Images/Analysis/Generic/car front wing (1).jpg"
        })

        articles.append({
            "section": "Interviews", "tag": "Sprint Race Reaction",
            "title": f"Tsunoda's Montreal Masterclass: Mercedes Ace Gains Four Positions in Sprint Charge",
            "source": '"CHLOE" CHLO MARTINEZ, Paddock Insider',
            "reporter": 'CHLOE "CHLO" MARTINEZ', "publication": "Paddock Insider",
            "content": (
                "While Kimi Antonelli claimed the headlines and the trophy, Yuki "
                "Tsunoda produced one of the most quietly effective drives of the "
                "Montreal sprint — gaining four positions from eighth to fourth "
                "in a race where passing was notoriously difficult. The Mercedes "
                "driver's performance was built on a spectacular first lap that "
                "saw him pick off three cars before the first corner, using the "
                "chaos of the wet-starting sprint to gain positions that would "
                "have taken most drivers ten laps to achieve. \"The start was "
                "everything,\" Tsunoda said. \"I saw a gap on the inside into "
                "Turn 1, and I just committed. In the wet, you have to trust "
                "your instincts. If you hesitate, the moment is gone.\" Tsunoda's "
                "overtakes were a masterclass in wet-race craft — he passed "
                "Charles Leclerc around the outside of the hairpin on lap 3, "
                "a move that required millimeter precision given the limited "
                "grip available. \"I could see Charles was struggling with "
                "understeer through the middle sector,\" Tsunoda explained. "
                "\"I knew if I could get close enough through the final chicane, "
                "I'd have the momentum to make a move. It was tight, but it "
                "worked.\" The result moves Tsunoda to 175 points in the "
                "championship, solidifying his hold on sixth place ahead of "
                "Lance Stroll. For Mercedes, Tsunoda's fourth place was the "
                "team's best result of the weekend and a reminder that the "
                "German manufacturer is still a force in mixed conditions. "
                "\"Yuki drove a perfect race today,\" Mercedes team principal "
                "Toto Wolff said. \"No mistakes, decisive overtakes, flawless "
                "tyre management. That's the kind of performance that wins "
                "championships.\" With 16 points separating Mercedes from "
                "Audi in the constructors' championship, Tsunoda's points "
                "are becoming increasingly valuable."
            ),
            "reporterQuote": reporter_quotes['CHLOE "CHLO" MARTINEZ'],
            "image": "Images/Interviews/Generic/interview (1).png"
        })

        articles.append({
            "section": "Behind The Scenes", "tag": "Sprint Garage Report",
            "title": f"Bearman's Montreal Sprint: From Pole to Podium, but Questions Remain",
            "source": "ENZO MARCHETTI, Paddock Insider",
            "reporter": "ENZO MARCHETTI", "publication": "Paddock Insider",
            "content": (
                "For 15 laps at Circuit Gilles Villeneuve, Oliver Bearman "
                "experienced the full spectrum of sprint racing emotions. He "
                "started on pole, led the opening lap, fought off pressure from "
                "Kimi Antonelli, lost the lead through the final chicane, "
                "dropped to third behind Max Verstappen, and ultimately settled "
                "for a podium finish that felt like both an achievement and an "
                "opportunity lost. \"It's frustrating, I won't lie,\" Bearman "
                "admitted, leaning against his Red Bull in the garage. \"We had "
                "the pace in qualifying, and the car felt good in the early laps. "
                "But once Kimi got past, I couldn't match his pace in the wet. "
                "We need to understand why.\" The data from Bearman's sprint "
                "tells a story of a driver who was strong through the high-speed "
                "sections but lost time through the slow-speed corners — the "
                "opposite of his qualifying performance. His sector-three times "
                "after lap 5 were consistently 0.15 seconds slower than "
                "Antonelli's, suggesting that the Red Bull's tyre temperature "
                "window was narrower in the wet conditions. \"Ollie did a "
                "fantastic job to bring it home in third,\" Christian Horner "
                "said. \"But we know there's more in the car. The sprint has "
                "given us valuable data for Sunday's Grand Prix, and I'm "
                "confident we can close the gap to Audi.\" For Bearman, the "
                "sprint result extends his podium streak to two races, but "
                "the manner of the defeat — losing the lead and unable to "
                "respond — will sting. \"The championship isn't won on "
                "Saturdays,\" he said philosophically. \"Sunday is where the "
                "big points are. We'll learn from this and come back stronger.\""
            ),
            "reporterQuote": reporter_quotes["ENZO MARCHETTI"],
            "image": "Images/Behind The Scenes/Generic/garage (1).png"
        })

        articles.append({
            "section": "Standings Watch", "tag": "Championship Check",
            "title": f"Antonelli Extends Lead After Montreal Sprint: Bearman and Verstappen Split Points",
            "source": "PIERRE DUBOIS, Le Sport Automobile",
            "reporter": "PIERRE DUBOIS", "publication": "Le Sport Automobile",
            "content": (
                "The championship picture after the Montreal sprint race has "
                "swung decisively back in Kimi Antonelli's favor. The Audi "
                "driver's victory — worth 8 points — combined with Max "
                "Verstappen's second place (7 points) and Oliver Bearman's "
                "third (6 points) means Antonelli has extended his lead at the "
                "top of the drivers' standings. With the sprint points added, "
                "Antonelli now sits on 362 points, 40 clear of Verstappen's "
                "322 and 111 ahead of Bearman's 251. The gap may not seem "
                "dramatic, but in the context of a championship campaign where "
                "every point counts, Antonelli's ability to maximize the sprint "
                "weekend has been a recurring theme. \"Kimi is a different "
                "animal on Saturdays,\" Audi sporting director Beat Zehnder "
                "said. \"He has this ability to find something extra when the "
                "lights go out. Today was a perfect demonstration of that.\" "
                "For Verstappen, second place in the sprint was damage "
                "limitation after a disappointing fifth in sprint qualifying. "
                "The Red Bull driver gained three positions in the race and "
                "closed slightly on Antonelli, but the 8-point gap from "
                "qualifying to sprint finish in Antonelli's favor is a net "
                "loss in the championship context. Bearman's third place, "
                "while a solid result from pole, represents a missed "
                "opportunity to close on his teammate in the standings. In "
                "the constructors' championship, the sprint results have "
                "shifted the numbers slightly. Red Bull's 7-6 finish "
                "(Verstappen + Bearman) delivered 13 points, while Ferrari's "
                "Piastri (P7, 2 points) and Leclerc (P6, 3 points) managed "
                "only 5 points between them, allowing Red Bull to extend "
                "their lead. With the Grand Prix still to come on Sunday, "
                "the championship battles remain intensely competitive."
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

# Filter out articles shorter than 500 words
MIN_ARTICLE_WORDS = 500
for a in new_articles:
    body = a.get("content", "")
    wc = len(body.split())
    if wc < MIN_ARTICLE_WORDS:
        print(f"  WARNING: '{a['title'][:60]}...' content is only {wc} words (min {MIN_ARTICLE_WORDS})")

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
elif is_sprint_race:
    winner_match = re.search(r'1\s+(.+?)\s+(Audi|Red Bull|Ferrari|Mercedes)', dump_text)
    winner = winner_match.group(1).strip() if winner_match else "the winner"
    comment_templates = [
        {"name": "Sprint King", "handle": "@saturday_special", "badge": "FAN", "color": "#3671C6",
         "text": f"{winner} dominated the Montreal sprint! Championship leader showing his class."},
        {"name": "Short Race Sam", "handle": "@sprint_analyst", "badge": "ANALYST", "color": "#9a9ea5",
         "text": f"The sprint format delivered again at {circuit}. {winner}'s tyre management was the difference."},
        {"name": "Paddock Whisper", "handle": "@paddock_whisper", "badge": "RUMOUR", "color": "#ffa726",
         "text": f"<span class=\"rumour\">Rumour:</span> Word is {winner}'s team found a sprint-specific setup. Others not happy."},
        {"name": "Tifosi Heart", "handle": "@rosso_cuore", "badge": "TIFOSI", "color": "#E8002D",
         "text": f"Tough sprint for Ferrari at {circuit} but the main race is where it counts. FORZA!"},
        {"name": "Midfield Watch", "handle": "@midfield_hero", "badge": "DEFENDER", "color": "#6692FF",
         "text": f"Some great midfield battles in the {circuit} sprint. Tsunoda's charge from P8 to P4 was impressive!"},
        {"name": "Data Nerd", "handle": "@telemetry_talk", "badge": "DATA", "color": "#9a9ea5",
         "text": f"Sprint telemetry from {circuit}: {winner}'s consistency through the final sector won the race."},
        {"name": "Conspiracy Carl", "handle": "@tinfoil_helmet", "badge": "CONSPIRACY", "color": "#ffa726",
         "text": f"<span class=\"rumour\">Hot take:</span> {winner}'s pace in the {circuit} sprint raises questions. That car transformation is suspicious."},
    ]
elif is_sprint_quali:
    pole_match = re.search(r'1\s+(.+?)\s+(Audi|Red Bull|Ferrari|Mercedes)', dump_text)
    polesitter = pole_match.group(1).strip() if pole_match else "the polesitter"
    comment_templates = [
        {"name": "Sprint Grid Guy", "handle": "@saturday_setup", "badge": "FAN", "color": "#3671C6",
         "text": f"{polesitter} on sprint pole at {circuit}! That SQ3 lap was something special."},
        {"name": "Paddock Leaks", "handle": "@grid_gossip", "badge": "RUMOUR", "color": "#ffa726",
         "text": f"<span class=\"rumour\">Rumour:</span> {polesitter}'s setup change before SQ3 was the difference. Other teams taking notes."},
        {"name": "Sector Sam", "handle": "@sector_times", "badge": "ANALYST", "color": "#9a9ea5",
         "text": f"{polesitter}'s sector two was unreal at {circuit}. That final chicane exit was where pole was won."},
        {"name": "Tifosi Flame", "handle": "@scuderia_soul", "badge": "TIFOSI", "color": "#E8002D",
         "text": f"Ferrari P2 in sprint qualifying at {circuit}! Piastri looking strong for the sprint race."},
        {"name": "Skeptic Steve", "handle": "@reality_check", "badge": "PURIST", "color": "#9a9ea5",
         "text": f"Sprint qualifying at {circuit} was fun but the real racing is tomorrow. Sprint points are just a bonus."},
        {"name": "Stat Station", "handle": "@numbers_game", "badge": "DATA", "color": "#9a9ea5",
         "text": f"Stat: top 5 in SQ3 at {circuit} separated by 0.4s. Incredible depth in this field."},
        {"name": "Team Player", "handle": "@constructor_focus", "badge": "FAN", "color": "#808080",
         "text": f"Colapinto P7 in sprint qualifying for Alpine at {circuit}! That's the team's best result of the season."},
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
elif is_sprint_quali:
    meta["headline"] = f"{circuit} Sprint Qualifying: Grid Set for Saturday Sprint"
elif is_sprint_race:
    meta["headline"] = f"{circuit} Sprint Race: Antonelli Takes Victory"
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
import shutil
for f in glob.glob(os.path.join(dump_dir, "*")):
    try:
        if os.path.isdir(f):
            shutil.rmtree(f)
        else:
            os.remove(f)
    except:
        pass

print("Update dump cleared. Done.")
