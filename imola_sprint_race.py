#!/usr/bin/env python3
"""Imola sprint race — articles, standings update, comments."""
import json, os, random, subprocess, sys, glob

script_dir = os.path.dirname(os.path.abspath(__file__))
R = 14

# ── Update standings ──
driver_pts = {"Kimi Antonelli": 283, "Oliver Bearman": 191, "Charles Leclerc": 128,
              "Yuki Tsunoda": 128, "George Russell": 48, "Theo Pourchaire": 39,
              "Lance Stroll": 63, "Carlos Sainz": 7, "Max Verstappen": 224,
              "Oscar Piastri": 158, "Frederik Vesti": 50, "Isack Hadjar": 11,
              "Esteban Ocon": 35, "Franco Colapinto": 1, "Doriane Pin": 5,
              "Mick Schumacher": 12, "Arvid Lindblad": 0, "Liam Lawson": 1,
              "Zane Maloney": 0, "Logan Sargeant": 8, "Pierre Gasly": 0, "Vittorio Dai": 0}
constructor_pts = {"Red Bull Racing": 415, "Audi": 288, "Ferrari": 286,
                   "Mercedes": 178, "VCARB": 74, "Williams Racing": 55,
                   "McLaren": 39, "Aston Martin": 35, "Haas F1": 13,
                   "Kick Sauber": 8, "Alpine": 1}

standings = json.load(open(os.path.join(script_dir, 'standings.json'), encoding='utf-8'))
for d in standings['drivers']:
    if d['name'] in driver_pts:
        d['points'] = driver_pts[d['name']]
for c in standings['constructors']:
    if c['name'] in constructor_pts:
        c['points'] = constructor_pts[c['name']]
with open(os.path.join(script_dir, 'standings.json'), 'w', encoding='utf-8') as f:
    json.dump(standings, f, indent=2, ensure_ascii=False)
print("Standings updated")

# ── Articles ──
articles = json.load(open(os.path.join(script_dir, 'articles_full.json'), encoding='utf-8'))
existing_titles = {a['title'] for a in articles}
new_articles = []

new_articles.append({
    "section": "Latest", "tag": "Sprint Race",
    "title": "Antonelli Wins Imola Sprint: Championship Leader Strikes Back After Qualifying Blues",
    "source": 'CHLOE "CHLO" MARTINEZ, F1 Grid Unlocked (Digital & Social Media)',
    "reporter": 'CHLOE "CHLO" MARTINEZ',
    "publication": "F1 Grid Unlocked (Digital & Social Media)",
    "content": (
        "Kimi Antonelli did what Kimi Antonelli does: qualify fourth, win the race. The "
        "championship leader's sprint victory at Imola was a masterclass in opportunism and "
        "racecraft, converting a P4 starting position into 8 championship points with a "
        "decisive move on Oliver Bearman that swung the momentum of the entire weekend.\n\n"
        "The key moment came on lap 8 of the 19-lap sprint. Antonelli had shadowed Bearman "
        "through the opening laps, matching the Red Bull's pace through the high-speed "
        "Rivazza complex while saving his hybrid deployment for a critical attack. At the "
        "Variante Alta chicane, he feigned to the outside, forced Bearman to cover, then "
        "cut back underneath — a move that left the Red Bull driver with no defense and "
        "sent the Audi section of the crowd into delirium.\n\n"
        "'I could see he was struggling with rear degradation through the middle sector,' "
        "Antonelli explained. 'The car balance shifted after lap 6, and I knew if I could "
        "get close enough through Acque Minerali, I'd have the traction advantage onto the "
        "straight. It worked exactly as we planned.'\n\n"
        "The win is Antonelli's first sprint victory of the season and extends his "
        "championship lead to 59 points over Verstappen, who endured a nightmare sprint "
        "to finish 15th. More importantly, Audi's 8 points from the sprint — combined with "
        "Bearman's 7 — have lifted the German manufacturer back ahead of Ferrari in the "
        "constructors' standings by 2 points.\n\n"
        "Bearman, to his credit, was gracious in defeat. 'Kimi was the better driver today. "
        "Simple as that. I made a small mistake in the middle sector that cost me the traction "
        "I needed to defend, and he was there to punish it. That's what champions do.' The "
        "22-year-old still leads the intra-team battle at Red Bull this weekend, having "
        "outqualified Verstappen and finished second to only the championship leader.\n\n"
        "For the tifosi, the sprint offered a mixed afternoon. Leclerc's P3 was a solid "
        "result, but Piastri's mysterious drop from P3 to P9 — losing six positions without "
        "contact — raised eyebrows across the paddock. Ferrari will need answers before "
        "Sunday's Grand Prix qualifying if they hope to maintain their constructors' charge."
    ),
    "reporterQuote": (
        "Can we talk about Kimi Antonelli? 69 wins at 24 years old! The tech-boomers "
        "want to credit the Audi factory, but Kimi is dragging that car to P1 in "
        "2031. Also, keep your eyes on Pourchaire—McLaren is cooking something "
        "special, and he's the one to deliver it."
    ),
    "image": "Images/Generic celebrations/Screenshot 2026-07-01 133541.png"
})

new_articles.append({
    "section": "Analysis", "tag": "Sprint Race",
    "title": "Piastri's Sprint Disaster: P3 to P9 at Imola Raises Questions at Ferrari",
    "source": "SARAH JENKINS, The Technical Edge (UK)",
    "reporter": "SARAH JENKINS",
    "publication": "The Technical Edge (UK)",
    "content": (
        "Oscar Piastri started the Imola sprint from P3. He finished P9. There was no contact, "
        "no mechanical failure, no strategy error. He simply lost six positions over 19 laps "
        "in a car that his teammate Leclerc drove to P3. The data needs to answer a difficult "
        "question: what went wrong?\n\n"
        "The telemetry tells a story of rear tyre degradation that appeared suddenly and "
        "worsened exponentially. Piastri's lap times on the final 10 laps were an average of "
        "0.7 seconds slower than Leclerc's — a margin that cannot be explained by traffic or "
        "track position. The rear-left tyre temperature was consistently 8-10°C higher than "
        "Leclerc's, suggesting a setup difference that pushed the balance toward rear "
        "over-rotation.\n\n"
        "The critical moment came at the Variante Alta on lap 6, where Piastri's exit "
        "oversteer cost him 0.3 seconds and allowed Tsunoda to close within DRS range. From "
        "that point, the Mercedes driver was able to attack on every straight, forcing Piastri "
        "to defend through corners where he should have been focusing on entry speed. The "
        "vicious cycle of defending → overheating tyres → losing more pace → more defending "
        "is a familiar one in Formula 1, but seeing it happen to a driver of Piastri's "
        "caliber is unusual.\n\n"
        "Ferrari team principal Frederic Vasseur was measured in his response. 'We need to "
        "understand why Oscar's car degraded differently to Charles's. The setup was similar "
        "but not identical — Oscar preferred a slightly softer rear anti-roll bar setting "
        "that worked in qualifying but may have been a disadvantage over the sprint distance. "
        "We'll analyze the data and make adjustments for Sunday.'\n\n"
        "The championship impact is real but not catastrophic. Piastri remains fourth in the "
        "drivers' standings with 158 points, but the gap to Bearman in third has stretched "
        "to 33 points. In the constructors', Ferrari slipped behind Audi by 2 points — a "
        "margin that Piastri's lost positions directly contributed to.\n\n"
        "The immediate concern for Ferrari is psychological. Leclerc has now outscored "
        "Piastri in three of the last four competitive sessions, and the narrative of a "
        "number one driver emerging at Maranello is growing louder. Piastri's response on "
        "Sunday — in Grand Prix qualifying and the main race — will define his second half "
        "of the season."
    ),
    "reporterQuote": (
        "F1 is an engineering championship decided by drivers, not the other way "
        "around. If you look at the 2027 overlay, Audi's drag-reduction was the real "
        "champion. Antonelli just executed the simulations perfectly."
    ),
    "image": "Images/Ferrari/car on track3.png"
})

new_articles.append({
    "section": "Analysis", "tag": "Sprint Race",
    "title": "Verstappen's Imola Nightmare: Hydraulic Issue Lingers in Sprint Collapse",
    "source": "ALISTAIR STERLING, The Paddock Chronicle",
    "reporter": "ALISTAIR STERLING",
    "publication": "The Paddock Chronicle",
    "content": (
        "Max Verstappen started the Imola sprint from 10th. By the end of lap 1, he was "
        "12th. By the chequered flag, he was 15th — ahead of only the Haas cars and the "
        "backmarkers. For a four-time world champion who built his reputation on relentless "
        "recovery drives, this was not a recovery. This was a collapse.\n\n"
        "The hydraulic issue that prevented Verstappen from setting a time in SQ3 appears "
        "to have been a symptom of a deeper problem. Telemetry from the sprint shows "
        "anomalous rear suspension behavior through Imola's high-speed chicanes — the "
        "RB22's rear height was inconsistent under braking, costing Verstappen confidence "
        "and ultimately pace. His lap times were 1.2 seconds slower than Bearman's over "
        "the final sector, a deficit that cannot be explained by setup preferences alone.\n\n"
        "Red Bull team principal Christian Horner acknowledged the issue post-race. 'We "
        "suspected the hydraulic gremlin wasn't fully resolved after qualifying, and the "
        "sprint confirmed it. The car was not performing to its potential, and Max was "
        "driving with one hand tied behind his back. We'll have a full fix for Grand Prix "
        "qualifying.'\n\n"
        "The championship implications are severe. Verstappen scored zero points from the "
        "sprint, while Antonelli — the man he is chasing — scored 8. The championship "
        "lead has stretched to 59 points. With 10 rounds remaining after Imola, Verstappen "
        "needs to outscore Antonelli by an average of 5.9 points per weekend to take the "
        "title. For context, his average advantage over Antonelli in clean races this season "
        "is just 2.3 points.\n\n"
        "Bearman's P2 finish adds another layer of complexity for Red Bull. The younger "
        "driver has now outscored Verstappen in two consecutive sessions and is establishing "
        "himself as the team's form driver. If Verstappen's reliability issues continue, "
        "the conversation at Red Bull will inevitably shift from 'when will Max pass "
        "Antonelli?' to 'can Ollie beat Max to second in the championship?'\n\n"
        "The mechanics face an overnight race against time. The hydraulic system needs a "
        "full replacement — a six-hour job that will test the team's深夜-th shift capacity. "
        "If they succeed, Verstappen has a chance to reset on Sunday. If they don't, "
        "Imola could be remembered as the weekend the championship slipped away."
    ),
    "reporterQuote": (
        "The PR departments want you to think Piastri and Antonelli were best friends, "
        "but I saw the telemetry from 2027—they loathed losing to each other. Now look "
        "at the grid. Carlos Sainz is wasting his twilight years at Williams, while "
        "Mercedes is content fighting for minor points with Tsunoda and Vesti. The sport "
        "needs its teeth back."
    ),
    "image": "Images/RedBull/Building.png"
})

new_articles.append({
    "section": "Behind The Scenes", "tag": "Sprint Race",
    "title": "Sainz's Best Weekend of 2031: From P14 to P8 in the Imola Sprint",
    "source": "PIERRE DUBOIS, Équipe Vitesse (France)",
    "reporter": "PIERRE DUBOIS",
    "publication": "Équipe Vitesse (France)",
    "content": (
        "Carlos Sainz has endured a torrid 2031 season. The 38-year-old has been comprehensively "
        "outperformed by Williams teammate George Russell, scoring just 6 points to Russell's "
        "44, and has faced increasing speculation about his future in the sport. But the Imola "
        "sprint offered a glimpse of the driver who has won Grands Prix for Red Bull and Audi: "
        "starting 14th, he gained six positions to finish 8th, scoring his first point since "
        "the season opener.\n\n"
        "'It's been a long time coming,' Sainz admitted, the relief evident in his voice. "
        "'The car felt connected today in a way it hasn't all season. We made some changes "
        "after qualifying that transformed the balance through the high-speed corners, and "
        "I could finally push without fighting the car.'\n\n"
        "The data supports his optimism. Sainz's sector times in the final 10 laps were "
        "comparable to Russell's — a rarity this season — and his tyre degradation was among "
        "the best in the midfield. The Spaniard's defensive driving through the Villeneuve "
        "chicane, where he held off Esteban Ocon for six consecutive laps, was a reminder "
        "of the racecraft that defined his prime.\n\n"
        "For Williams, the result is a rare moment of parity between their two drivers. "
        "Russell's P5 was another excellent result, but Sainz's recovery suggests that the "
        "FW47 — inconsistent and difficult to set up — may be rewarding drivers who find "
        "the right window rather than simply favoring one style over another.\n\n"
        "The broader question for Williams remains unanswered: why has it taken 14 rounds "
        "for Sainz to find competitive pace? The team's data infrastructure issues are "
        "well-documented, and Sainz's struggles may reflect a car that is fundamentally "
        "difficult to understand rather than a driver in decline. If Imola represents a "
        "turning point, Williams could have two scoring drivers for the first time in 2031."
    ),
    "reporterQuote": (
        "The paddock forgets that Esteban Ocon is a proven race winner who has "
        "survived 290 Grands Prix in mostly substandard machinery. If Aston Martin "
        "gave him the resources they waste on others, he would be fighting Antonelli."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 132604.png"
})

new_articles.append({
    "section": "Standings Watch", "tag": "Sprint Race",
    "title": "Imola Sprint Fallout: Antonelli Extends Lead, Audi Retakes Second, Ferrari Left Wanting",
    "source": "DIETER VANCE, Apex International",
    "reporter": "DIETER VANCE",
    "publication": "Apex International",
    "content": (
        "The Imola sprint has reshuffled the championship picture in three significant ways. "
        "Here is the full breakdown.\n\n"
        "ANTONELLI STRIKES BACK: The championship leader's sprint win was a reminder of his "
        "race-day execution. Starting P4, he needed just 8 laps to find a way past Bearman, "
        "and once ahead, he controlled the race with the authority of a five-time champion. "
        "His lead over Verstappen now stands at 59 points — the largest it has been since "
        "the Barcelona round. If Antonelli can convert this momentum into Grand Prix victory "
        "on Sunday, the championship could be effectively settled before the summer break.\n\n"
        "AUDI RETAKES SECOND: The 8 points from Antonelli's win, combined with Bearman's "
        "7 for Red Bull and Leclerc's 6 for Ferrari, have lifted Audi to 288 points — 2 "
        "ahead of Ferrari and 127 behind Red Bull. The constructors' championship remains "
        "Red Bull's to lose, but the battle for second between Audi and Ferrari now has "
        "genuine stakes: the prize fund difference between P2 and P3 is estimated at $15 "
        "million.\n\n"
        "PIASTRI'S MYSTERY: Oscar Piastri's drop from P3 to P9 is the kind of result that "
        "starts conversations. The Australian has been Ferrari's most consistent performer "
        "this season, but a 0.7-second per lap deficit to Leclerc over the second half of "
        "the sprint requires answers. If the setup divergence was the cause, Ferrari's "
        "engineering team needs to ensure both cars can extract similar performance.\n\n"
        "VERSTAPPEN'S CRISIS: Zero points from a sprint weekend is a disaster for a title "
        "contender. The hydraulic issue is now a pattern — four technical problems in 14 "
        "rounds. Red Bull's reliability needs urgent attention.\n\n"
        "SAINZ'S RESURGENCE: One point may not seem significant, but for Carlos Sainz, "
        "it represents a psychological breakthrough. If Williams can extract consistent "
        "performance from both cars, their constructors' position (6th, 55 points) could "
        "be consolidated ahead of McLaren's charge."
    ),
    "reporterQuote": (
        "Antonelli is a phenomenal talent, yes, but let's not pretend he didn't inherit "
        "a spaceship. If you want to see a true masterclass of modern driving, look "
        "at Piastri dragging that Ferrari into a title fight, or Verstappen still "
        "extracting wins out of a Red Bull that hasn't been the class of the field in years."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 133248.png"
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
    {"name": "Kimi Supreme", "handle": "@tifosi_kimi", "badge": "FAN", "color": "#808080", "round": R,
     "text": "ANTONELLI WINS THE SPRINT! P4 to P1, championship lead to 59 points. The Almeida interview said they're building for 2032 but Kimi is winning NOW. Audi's parts might be the worst on the grid but their driver is the best. Deal with it."},
    {"name": "Red Flag", "handle": "@max_max_max", "badge": "FAN", "color": "#3671C6", "round": R,
     "text": "Verstappen P15 in a sprint is unacceptable. Four technical failures this season. The RB22 is a glass cannon — incredibly fast when it works but it never works when Max needs it. Red Bull is throwing away a championship through poor reliability."},
    {"name": "Ferrari Frustrated", "handle": "@rosso_amaro", "badge": "TIFOSI", "color": "#E8002D", "round": R,
     "text": "Piastri from P3 to P9. Leclerc P3. Same car, different race. That's a setup problem, not a driver problem. Ferrari's engineers need to figure out why one car works and the other doesn't. We can't afford to lose P2 in the constructors' to Audi because of setup mismatches."},
    {"name": "Data Dan", "handle": "@race_engineer_dan", "badge": "ANALYST", "color": "#9a9ea5", "round": R,
     "text": "The Antonelli-Bearman battle is the new must-watch rivalry. Two drivers under 25, different teams, different styles, both operating at elite level. Bearman has the faster car this weekend but Antonelli has the racecraft. The overtake at Variante Alta was championship-level."},
    {"name": "Sainz Comeback", "handle": "@smooth_operator_55", "badge": "FAN", "color": "#00594F", "round": R,
     "text": "Sainz FINALLY gets a point. P14 to P8 in the sprint at Imola, his best drive of the season. The old Carlos is still in there somewhere. If Williams can give him a car that works two weekends in a row, he can still compete."},
    {"name": "Conspiracy Carl", "handle": "@tinfoil_helmet", "badge": "CONSPIRACY", "color": "#ffa726", "round": R,
     "text": "<span class=\"rumour\">Hot take:</span> Verstappen's 'hydraulic issue' is the same problem Red Bull had at Barcelona. Two weekends in a row with the same failure means the fix isn't working. That's not bad luck — that's a design flaw. And if Red Bull can't fix it, the championship is Antonelli's by default."},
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
meta["headline"] = "Antonelli Wins Imola Sprint, Verstappen P15 After Hydraulic Nightmare"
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
