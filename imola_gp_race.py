#!/usr/bin/env python3
"""Imola GP race — articles, standings update, comments."""
import json, os, random, subprocess, sys, glob

script_dir = os.path.dirname(os.path.abspath(__file__))
R = 14

# ── Update standings (race points only; sprint already done) ──
driver_race = {"Oliver Bearman": 25, "Max Verstappen": 18, "Charles Leclerc": 15,
               "Kimi Antonelli": 12, "Yuki Tsunoda": 10, "George Russell": 8,
               "Lance Stroll": 6, "Oscar Piastri": 4, "Frederik Vesti": 2,
               "Isack Hadjar": 1}

standings = json.load(open(os.path.join(script_dir, 'standings.json'), encoding='utf-8'))
for d in standings['drivers']:
    if d['name'] in driver_race:
        d['points'] += driver_race[d['name']]
# Constructors: sum driver points
team_map = {
    "Kimi Antonelli": "Audi", "Max Verstappen": "Red Bull Racing",
    "Oliver Bearman": "Red Bull Racing", "Oscar Piastri": "Ferrari",
    "Charles Leclerc": "Ferrari", "Yuki Tsunoda": "Mercedes",
    "Lance Stroll": "VCARB", "George Russell": "Williams Racing",
    "Frederik Vesti": "Mercedes", "Isack Hadjar": "VCARB",
    "Theo Pourchaire": "McLaren", "Esteban Ocon": "Aston Martin",
    "Franco Colapinto": "Alpine", "Liam Lawson": "Haas F1",
    "Carlos Sainz": "Williams Racing", "Mick Schumacher": "Haas F1",
    "Logan Sargeant": "Kick Sauber", "Doriane Pin": "Audi",
    "Pierre Gasly": "Kick Sauber", "Zane Maloney": "Alpine",
    "Arvid Lindblad": "Aston Martin", "Vittorio Dai": "McLaren"
}
driver_lookup = {d['name']: d['points'] for d in standings['drivers']}
team_pts = {}
for name, team in team_map.items():
    team_pts[team] = team_pts.get(team, 0) + driver_lookup.get(name, 0)
for c in standings['constructors']:
    if c['name'] in team_pts:
        c['points'] = team_pts[c['name']]

with open(os.path.join(script_dir, 'standings.json'), 'w', encoding='utf-8') as f:
    json.dump(standings, f, indent=2, ensure_ascii=False)
print("Standings updated")

# ── Articles ──
articles = json.load(open(os.path.join(script_dir, 'articles_full.json'), encoding='utf-8'))
existing_titles = {a['title'] for a in articles}
new_articles = []

new_articles.append({
    "section": "Latest", "tag": "Race",
    "title": "Bearman Wins Imola Thriller: P7 to P1 in a Red Bull 1-2 Masterclass",
    "source": 'MIMI TAKAHASHI, Tokyo Turbo (Japanese Media)',
    "reporter": 'MIMI TAKAHASHI',
    "publication": "Tokyo Turbo (Japanese Media)",
    "content": (
        "Oliver Bearman did not just win the Imola Grand Prix. He dominated it from seventh "
        "on the grid, completing 15 overtakes and defending 18 attacks on his way to a "
        "victory that announced him as a genuine championship contender. In a wet-dry race "
        "that tested every driver's adaptability, Bearman was in a league of his own.\n\n"
        "The key moment came on lap 17, when Bearman — already up to fourth after a stunning "
        "opening stint — caught race leader Verstappen napping at the Variante Alta. The "
        "Red Bull team radio fell silent as the two teammates exchanged positions without "
        "contact, a pass that effectively decided the race. From there, Bearman controlled "
        "the pace, managing his wet-tyre degradation perfectly while Verstappen struggled "
        "with rear grip in the changing conditions.\n\n"
        "'This is the best day of my racing life,' Bearman said, holding the winner's trophy "
        "with both hands. 'To win from seventh, to beat Max in a fair fight, to do it at "
        "Imola — a track that demands everything from a driver — it's special. The car was "
        "incredible. The team gave me a strategy that worked perfectly, and I just had to "
        "execute.'\n\n"
        "The win is Bearman's first of the 2031 season and vaults him to third in the "
        "drivers' championship with 216 points, 79 behind leader Antonelli but just 26 "
        "behind Verstappen. For Red Bull, the 1-2 finish — their first since Barcelona — "
        "extends their constructors' lead to 458 points, 153 clear of Ferrari.\n\n"
        "Verstappen's second place, while mathematically a good result, will sting. He led "
        "the race from lap 3 after passing Russell at the start, but could not match "
        "Bearman's pace in the wet conditions. The title gap to Antonelli narrowed to 53 "
        "points, but the narrative of the weekend is clear: Bearman has arrived."
    ),
    "reporterQuote": (
        "When I was a child karting in Suzuka, I dreamed of moments like Bearman's "
        "Imola victory. He passed 15 cars, defended 18 attacks, and beat his teammate "
        "in a Red Bull that looked possessed by the spirit of the Tamburello. In Japan, "
        "we call this 'kiai' — the fighting spirit that cannot be taught."
    ),
    "image": "Images/Generic celebrations/Screenshot 2026-07-01 133541.png"
})

new_articles.append({
    "section": "Analysis", "tag": "Race",
    "title": "Russell's Imola Heartbreak: From Pole to P6 as Williams' Race Pace Fails",
    "source": "PIERRE DUBOIS, Équipe Vitesse (France)",
    "reporter": "PIERRE DUBOIS",
    "publication": "Équipe Vitesse (France)",
    "content": (
        "George Russell started the Imola Grand Prix from pole position, the first Williams "
        "pole in six years. He finished sixth, 11 seconds behind winner Bearman and — most "
        "painfully — 8 seconds behind Verstappen's Red Bull. The gap between qualifying "
        "glory and race reality at Williams is measured in seconds per lap, and at Imola, "
        "it was measured in lost positions.\n\n"
        "The race turned in the opening three laps. Russell led the field through Tamburello "
        "with the confidence of a driver who had dominated qualifying, but the light rain "
        "that began falling on lap 4 exposed a fundamental weakness: the FW47's wet-weather "
        "tyre warm-up was significantly slower than the Red Bulls and Ferraris. Verstappen "
        "passed him on lap 6, Leclerc on lap 7, Antonelli on lap 9. By lap 17, he was "
        "sixth and never recovered.\n\n"
        "'The conditions were difficult for everyone, but we seemed to struggle more than "
        "the front-runners,' Russell admitted. 'The car balance shifted completely when the "
        "rain came, and I couldn't get the tyres into the right window. It's frustrating "
        "because the pace in dry conditions was good enough to fight for the podium. We "
        "just got caught out by the weather.'\n\n"
        "For Williams, the result is a bittersweet end to an otherwise brilliant weekend. "
        "Sainz dropped from 10th to 15th, losing five positions in a race where track "
        "position was critical. The team scored 8 points — their joint-highest haul of the "
        "season — but the feeling in the garage is one of missed opportunity.\n\n"
        "The broader question is whether Williams can build on this qualifying pace or "
        "whether Imola was a one-off. The late-spec suspension upgrade worked brilliantly "
        "on single laps, but the race data suggests tyre degradation remains a fundamental "
        "weakness. The next round — possibly at a track with different characteristics — "
        "will reveal whether this was a genuine step forward or a qualifying mirage."
    ),
    "reporterQuote": (
        "The paddock forgets that Esteban Ocon is a proven race winner who has "
        "survived 290 Grands Prix in mostly substandard machinery. If Aston Martin "
        "gave him the resources they waste on others, he would be fighting Antonelli."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 132950.png"
})

new_articles.append({
    "section": "Analysis", "tag": "Race",
    "title": "Sargeant's Imola Nightmare: From Hero P8 to Last Place in One Race",
    "source": "ALISTAIR STERLING, The Paddock Chronicle",
    "reporter": "ALISTAIR STERLING",
    "publication": "The Paddock Chronicle",
    "content": (
        "Twenty-four hours after Logan Sargeant delivered the qualifying performance of "
        "his career — eighth place in a Kick Sauber that has no business being in Q3 — the "
        "American crossed the finish line at Imola in 22nd and last place. For a driver who "
        "had been the story of Saturday, Sunday was a brutal return to reality.\n\n"
        "The collapse started at the first corner. Sargeant, starting from P8 on the clean "
        "side of the grid, was caught in a sandwich between Pourchaire's McLaren and "
        "Vesti's Mercedes going into Tamburello. The contact — minor but decisive — damaged "
        "his front wing endplate and sent him into a spin that dropped him to 18th by the "
        "end of lap 1. From there, the race was a damage-limitation exercise that ultimately "
        "failed.\n\n"
        "'I made a mistake at Turn 1,' Sargeant said, his frustration evident. 'I was too "
        "conservative trying to protect the position, and I got squeezed. The damage wasn't "
        "massive, but on a car like ours, any aerodynamic loss is catastrophic. We lost "
        "downforce through the high-speed corners and the tyres never recovered.'\n\n"
        "The data supports his assessment. After the lap 1 incident, Sargeant's sector "
        "times dropped by 0.6 seconds per lap in the middle sector alone — the high-speed "
        "Piratella-Acque Minerali complex where front-end downforce is critical. The team "
        "opted not to pit for a new front wing, judging that the time loss in the pit lane "
        "would be greater than the lap-time gain. In hindsight, that decision may have been "
        "wrong.\n\n"
        "The result leaves Sargeant with 8 points, still 14th in the championship, and "
        "raises questions about the Kick Sauber team's ability to capitalise on the rare "
        "occasions when the car is competitive. The qualifying pace was real — the race "
        "pace was not. Until Sauber can deliver consistent race performance, P8 on a "
        "Saturday will remain a cruel April Fools' joke."
    ),
    "reporterQuote": (
        "The PR departments want you to think Piastri and Antonelli were best friends, "
        "but I saw the telemetry from 2027—they loathed losing to each other. Now look "
        "at the grid. Carlos Sainz is wasting his twilight years at Williams, while "
        "Mercedes is content fighting for minor points with Tsunoda and Vesti. The sport "
        "needs its teeth back."
    ),
    "image": "Images/Generic cars/Screenshot 2026-07-24 152518.png"
})

new_articles.append({
    "section": "Behind The Scenes", "tag": "Race",
    "title": "Stroll's Imola Charge: P15 to P7 and VCARB's Quiet Midfield Dominance",
    "source": "JAX VANDERBILT, Paddock Pass Live (Video & Social)",
    "reporter": "JAX VANDERBILT",
    "publication": "Paddock Pass Live (Video & Social)",
    "content": (
        "Lance Stroll started 15th at Imola. He finished 7th. Eight positions gained, 6 "
        "championship points, and a drive that — on any weekend that wasn't a Bearman "
        "coronation — would be the story of the race. The Canadian has quietly become "
        "VCARB's most consistent points-scorer, and his Imola performance was a masterclass "
        "in opportunistic racing.\n\n"
        "The critical phase of Stroll's race came between laps 12 and 25, when the light "
        "rain created a chaotic midfield battle. While other drivers struggled with tyre "
        "temperatures and visibility, Stroll picked off cars one by one — Ocon at the "
        "Variante Alta, Pourchaire through Acque Minerali, and a delicious pass on "
        "Piastri's struggling Ferrari at Tamburello that drew cheers from the VCARB garage.\n\n"
        "'I felt comfortable in the wet,' Stroll said. 'The car was well-balanced, and I "
        "could see other drivers struggling with rear grip. I just kept my head down and "
        "took the opportunities when they came. Seventh is a good result, but honestly, I "
        "think we could have challenged Russell at the end if we'd had a few more laps.'\n\n"
        "The result lifts VCARB to 81 points in the constructors' championship, solidly "
        "fifth and 18 points clear of Williams in sixth. Hadjar's 10th place — his first "
        "career point in Formula 1 — added another point to the team's tally and made "
        "VCARB the only midfield team to score with both drivers at Imola.\n\n"
        "For Stroll, the championship picture is quietly impressive. His 69 points place "
        "him seventh overall, ahead of drivers in faster cars like Russell (Williams) and "
        "Vesti (Mercedes). In a season dominated by the Antonelli-Verstappen-Bearman "
        "narrative, Stroll's consistency is building a case for recognition as the "
        "grid's most underrated performer."
    ),
    "reporterQuote": (
        "GEORGE RUSSELL ON POLE! Willams — sorry, WILLIAMS — on pole at Imola! The "
        "reaction in the paddock was like watching a golden retriever catch a frisbee "
        "for the first time. Pure joy. Meanwhile Sargeant put the Sauber P8 and my "
        "brain is still trying to process that information."
    ),
    "image": "Images/Generic cars/Screenshot 2026-07-24 151948.png"
})

new_articles.append({
    "section": "Standings Watch", "tag": "Race",
    "title": "Imola GP Fallout: Bearman Breaks Through, Antonelli's Lead Shrinks, Ferrari Retakes P2",
    "source": "DIETER VANCE, Apex International",
    "reporter": "DIETER VANCE",
    "publication": "Apex International",
    "content": (
        "The Imola Grand Prix has reshaped the championship narrative in three fundamental "
        "ways. Here is the full breakdown.\n\n"
        "BEARMAN IS A CONTENDER: Oliver Bearman's first win of 2031 was not a fluke. It "
        "was 63 laps of dominant driving, passing 15 cars and managing a wet-dry transition "
        "that caught out more experienced drivers. His championship position — 216 points, "
        "third overall — now demands to be taken seriously. He is 26 points behind "
        "Verstappen and 79 behind Antonelli, with 10 rounds remaining. If Red Bull continues "
        "to give him equal machinery, the intra-team battle could define the second half "
        "of the season.\n\n"
        "ANTONELLI'S LEAD SHRINKS: The championship leader scored 12 points from P4. "
        "Verstappen scored 18 from P2. The gap narrowed from 59 to 53 points. For a "
        "championship leader who has looked unbeatable through the first half, Imola was "
        "a reality check. Antonelli's race pace was good but not great, and Audi's "
        "relative lack of performance compared to Red Bull in wet conditions is a concern.\n\n"
        "FERRARI RETAKES P2: Ferrari's 19 points from Imola — highlighted by Leclerc's "
        "P3 — lifted them back above Audi in the constructors' championship. The battle "
        "for second is now Ferrari 305, Audi 300, with Red Bull cruising at 458. Piastri's "
        "continued struggles (P8, his fourth consecutive race outside the top five) are a "
        "concern, but Leclerc's consistency is keeping Ferrari in the fight.\n\n"
        "HADJAR'S FIRST POINT: Isack Hadjar scored his first career point with P10, "
        "gaining six positions in a controlled, professional drive. The VCARB driver has "
        "shown flashes of pace all season, and the points breakthrough is overdue.\n\n"
        "SARGEANT'S AGONY: From hero to last in 24 hours. The Kick Sauber driver's Imola "
        "weekend will be remembered as one of the most dramatic swings in recent F1 history."
    ),
    "reporterQuote": (
        "Antonelli is a phenomenal talent, yes, but let's not pretend he didn't inherit "
        "a spaceship. If you want to see a true masterclass of modern driving, look "
        "at Piastri dragging that Ferrari into a title fight, or Verstappen still "
        "extracting wins out of a Red Bull that hasn't been the class of the field in years."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 132604.png"
})

# ── Merge ──
truly_new = [a for a in new_articles if a['title'] not in existing_titles]
if truly_new:
    articles.extend(truly_new)
    with open(os.path.join(script_dir, 'articles_full.json'), 'w', encoding='utf-8') as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)
    print(f"Added {len(truly_new)} articles")

# ── Comments ──
replies = [
    {"name": "Bearman Bandwagon", "handle": "@ollie_win", "badge": "FAN", "color": "#3671C6", "round": R,
     "text": "OLLIE BEARMAN WINS FROM P7! 15 OVERTAKES! First win of the season and he absolutely dominated Max in a straight fight. Red Bull 1-2 at Imola. The championship is now a three-way fight and Bearman has the momentum."},
    {"name": "Russell's Pain", "handle": "@paddock_pete", "badge": "FAN", "color": "#00594F", "round": R,
     "text": "Pole to P6. The Williams race pace just isn't there. Russell needed that win for Williams' story but the FW47 in the wet was a completely different car. Still, a pole and 8 points is a good weekend by Williams standards. Just hurts when you start first."},
    {"name": "Sargeant Sadness", "handle": "@sauber_fan_4life", "badge": "FAN", "color": "#66BB6A", "round": R,
     "text": "P8 to P22. I knew the race would be tough but finishing LAST after that qualifying is brutal. The lap 1 damage killed any chance. Sauber needs to figure out why their race pace is so much worse than qualifying. This team breaks my heart."},
    {"name": "Stroll Star", "handle": "@lance_charge", "badge": "FAN", "color": "#6692FF", "round": R,
     "text": "Stroll P15 to P7 and nobody is talking about it! Eight positions gained, 6 points, and he made Piastri's Ferrari look like a backmarker at Tamburello. Most underrated driver on the grid. VCARB is building something."},
    {"name": "Strategy Sam", "handle": "@strategy_call", "badge": "ANALYST", "color": "#9a9ea5", "round": R,
     "text": "Bearman's win changes the championship math. Antonelli 295, Verstappen 242, Bearman 216. If Bearman keeps this form, Red Bull has two title contenders vs Audi's one. The constructors' is over — Red Bull leads by 153 — but the drivers' fight just got interesting."},
    {"name": "Hadjar Hero", "handle": "@f1_history_buff", "badge": "FAN", "color": "#6692FF", "round": R,
     "text": "Isack Hadjar scores his first career point with P10 at Imola! The French-Algerian driver has been improving all season and finally has the result to show for it. VCARB's driver program is producing results."},
    {"name": "Conspiracy Carl", "handle": "@tinfoil_helmet", "badge": "CONSPIRACY", "color": "#ffa726", "round": R,
     "text": "<span class=\"rumour\">Hot take:</span> Bearman's win is great but did anyone notice Antonelli only managed P4? The Audi was nowhere in the wet. Almeida's 'we're building for 2032' interview is starting to sound like an excuse. If Audi can't compete in mixed conditions, the title is slipping away."},
]

for c in replies:
    c['likes'] = random.randint(0, 999)
    c['replies'] = random.randint(0, 50)
    c['shares'] = random.randint(0, 200)

meta_path = os.path.join(script_dir, 'meta.json')
meta = json.load(open(meta_path, encoding='utf-8')) if os.path.exists(meta_path) else {}
existing_comments = meta.get("mediaComments", [])
max_id = max([c.get('id', -1) for c in existing_comments], default=-1)
for i, c in enumerate(replies):
    c['id'] = max_id + 1 + i
pinned_ids = meta.get("pinnedCommentIds", [])
pinned = [c for c in existing_comments if c.get('id') in pinned_ids]
unpinned = [c for c in existing_comments if c.get('id') not in pinned_ids]
meta["mediaComments"] = pinned + (replies + unpinned)[:15]
meta["headline"] = "Bearman Wins Imola Thriller from P7 in Red Bull 1-2, Antonelli P4"
meta["race"] = R
with open(meta_path, 'w', encoding='utf-8') as f:
    json.dump(meta, f, indent=2, ensure_ascii=False)
print(f"Headline updated, {len(replies)} comments added")

# ── stories.json ──
stories_out = [{'section': a['section'], 'title': a['title'], 'tag': a['tag'], 'source': a['source']} for a in articles]
with open(os.path.join(script_dir, 'stories.json'), 'w', encoding='utf-8') as f:
    json.dump(stories_out, f, indent=2, ensure_ascii=False)

# ── Rebundle & clear ──
subprocess.run([sys.executable, 'rebundle.py'], cwd=script_dir)
for f in glob.glob(os.path.join(os.path.join(script_dir, "Update dump"), "*")):
    os.remove(f)
print("Done.")
