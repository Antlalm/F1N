#!/usr/bin/env python3
"""Imola GP qualifying — articles, comments, rebundle."""
import json, os, random, subprocess, sys, glob

script_dir = os.path.dirname(os.path.abspath(__file__))
R = 14

# ── Articles ──
articles = json.load(open(os.path.join(script_dir, 'articles_full.json'), encoding='utf-8'))
existing_titles = {a['title'] for a in articles}
new_articles = []

new_articles.append({
    "section": "Latest", "tag": "Qualifying",
    "title": "Russell Stuns Imola: Williams' First Pole Since 2025 as Brit Edges Leclerc by 0.016s",
    "source": 'JAX VANDERBILT, Paddock Pass Live (Video & Social)',  # comedic voice
    "reporter": 'JAX VANDERBILT',
    "publication": "Paddock Pass Live (Video & Social)",
    "content": (
        "George Russell has done it again. The Williams driver snatched pole position at Imola "
        "with a 1:12.899 lap — 0.016 seconds faster than Charles Leclerc — giving the Grove "
        "team its first pole since the 2025 season. If you had 'Williams on pole in 2031' on "
        "your bingo card, congratulations, you're either a time traveler or you've been paying "
        "more attention than the rest of us.\n\n"
        "Russell's lap was a masterclass in commitment through Imola's high-speed sections. "
        "His entry speed into Piratella was 2 km/h faster than any other driver, and the "
        "car held the line through the compression with almost no understeer — a feat of "
        "setup engineering that left Williams' garage speechless. The team principal's radio "
        "message to Russell after the lap was, appropriately, nearly incoherent with joy.\n\n"
        "'That's the best qualifying lap of my career,' Russell said, barely catching his "
        "breath. 'The car was perfect through every sector. In Q2 we struggled with rear "
        "stability, but the guys made some adjustments and in Q3 it just clicked. When I "
        "crossed the line and saw the time, I knew it was special.'\n\n"
        "Leclerc, who has now taken pole or front row in four of the last six Grands Prix, "
        "was philosophical about missing out. 'Sixteen thousandths of a second. That's the "
        "difference between a perfect lap and an almost-perfect lap. George did a fantastic "
        "job, and Williams deserve this moment. But we know our race pace is strong.'\n\n"
        "Verstappen (P3) and Antonelli (P4) will start just behind, setting up what promises "
        "to be a fascinating opening lap. The big question: can Russell convert pole into a "
        "win for Williams, or will the Red Bulls and Ferraris overwhelm him with race pace?"
    ),
    "reporterQuote": (
        "GEORGE RUSSELL ON POLE! Willams — sorry, WILLIAMS — on pole at Imola! The "
        "reaction in the paddock was like watching a golden retriever catch a frisbee "
        "for the first time. Pure joy. Meanwhile Sargeant put the Sauber P8 and my "
        "brain is still trying to process that information."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 132604.png"
})

new_articles.append({
    "section": "Analysis", "tag": "Qualifying",
    "title": "Sargeant P8: Kick Sauber's Miracle Qualifying at Imola Shocks the Grid",
    "source": "DIETER VANCE, Apex International",
    "reporter": "DIETER VANCE",
    "publication": "Apex International",
    "content": (
        "Logan Sargeant qualified eighth for the Imola Grand Prix. Let that sentence sink in. "
        "The Kick Sauber driver — whose team has scored 8 points all season and whose teammate "
        "Pierre Gasly has been eliminated in Q1 in five consecutive weekends — was 0.318 seconds "
        "off pole position in a car that has been a backmarker since February.\n\n"
        "The data tells a story of a driver extracting maximum performance from a car that "
        "finally responded to setup changes. Sargeant's sector times in Q3 were a masterclass "
        "in adaptability: he was only 0.1 seconds off the leaders in the slow-speed middle "
        "sector, where Sauber's aerodynamic deficiencies are usually most exposed. The team "
        "found a rear suspension setup that gave Sargeant the turn-in confidence he has lacked "
        "all season, and he delivered a lap that ranks among the best by any driver this year.\n\n"
        "'I'm not going to pretend I expected this,' Sargeant admitted. 'We've been struggling "
        "with a fundamental lack of rear grip in high-speed corners all year, but the guys "
        "found something in the dampers after FP3 that transformed the car. The lap in Q3 "
        "was the first time all season I felt like I could push without waiting for the rear "
        "to step out.'\n\n"
        "For Kick Sauber, the result is a desperately needed morale boost. The team's 2027 "
        "championship-winning Audi collaboration feels like a distant memory, and the current "
        "car is widely regarded as the second-slowest on the grid. A P8 qualifying performance — "
        "outpacing a Red Bull (Bearman P7 was faster, but Sargeant beat Vesti and Sainz) — is "
        "the kind of outlier that keeps hope alive in a difficult season.\n\n"
        "The question now is whether Sauber can convert this into points on Sunday. The "
        "car's race pace has been consistently 0.6-0.8 seconds per lap slower than its "
        "qualifying pace throughout 2031, and Sargeant has never scored points from a "
        "single-lap performance that overdelivered. But at Imola, where overtaking is "
        "difficult, track position could be worth more than raw pace."
    ),
    "reporterQuote": (
        "Antonelli is a phenomenal talent, yes, but let's not pretend he didn't inherit "
        "a spaceship. If you want to see a true masterclass of modern driving, look "
        "at Piastri dragging that Ferrari into a title fight, or Verstappen still "
        "extracting wins out of a Red Bull that hasn't been the class of the field in years."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 133248.png"
})

new_articles.append({
    "section": "Analysis", "tag": "Qualifying",
    "title": "Bearman's Imola Puzzle: From Sprint Pole to P7 in Grand Prix Qualifying",
    "source": "SARAH JENKINS, The Technical Edge (UK)",
    "reporter": "SARAH JENKINS",
    "publication": "The Technical Edge (UK)",
    "content": (
        "Oliver Bearman's Imola weekend has been a study in contrasts. On Friday, he topped "
        "sprint qualifying with a dominant 1:12.757 — fastest of the entire weekend. On Saturday, "
        "he could only manage seventh in Grand Prix qualifying, 0.286 seconds off Russell's "
        "pole time and notably slower than his Red Bull teammate Verstappen, who qualified "
        "third. What changed?\n\n"
        "The answer appears to be in the setup convergence between sprint and Grand Prix "
        "specifications. The sprint format requires teams to lock in a setup after FP1, with "
        "no changes permitted between sprint qualifying and the sprint race. Bearman's car "
        "was optimized for the cooler track conditions of the sprint qualifying session, which "
        "started at 14:00 local time. Grand Prix qualifying, starting two hours later on a "
        "warmer track surface, exposed the limitations of that setup compromise.\n\n"
        "Telemetry shows Bearman losing 0.15 seconds in the final sector alone — the Variante "
        "Alta and Variante Bassa chicane complex where rear tyre temperatures are critical. "
        "His rear tyre degradation was 2°C higher than Verstappen's through the final sector, "
        "suggesting the setup changes the team made after the sprint race pushed the balance "
        "toward rear instability that Bearman struggled to manage.\n\n"
        "'We made some adjustments between the sprint and GP qualifying to optimize for the "
        "longer race distance,' a Red Bull engineer explained. 'Ollie's feedback was that the "
        "car felt more nervous under braking, and the data confirms that. Max seemed to adapt "
        "better to the new balance, which is why he was further up.'\n\n"
        "The intra-team dynamic at Red Bull is becoming a story in itself. Bearman has been "
        "the quicker driver in six of the last eight competitive sessions, but Verstappen's "
        "experience advantage in adapting to setup changes showed at Imola. If Bearman can "
        "learn to manage the setup trade-offs between sprint and Grand Prix formats, he could "
        "challenge Verstappen more consistently on Saturdays."
    ),
    "reporterQuote": (
        "F1 is an engineering championship decided by drivers, not the other way "
        "around. If you look at the 2027 overlay, Audi's drag-reduction was the real "
        "champion. Antonelli just executed the simulations perfectly."
    ),
    "image": "Images/RedBull/car on track9.png"
})

new_articles.append({
    "section": "Behind The Scenes", "tag": "Qualifying",
    "title": "Double Q3 for Williams: How Grove Turned a Midfield Car into a Pole Contender at Imola",
    "source": "ALISTAIR STERLING, The Paddock Chronicle",
    "reporter": "ALISTAIR STERLING",
    "publication": "The Paddock Chronicle",
    "content": (
        "Williams Racing arrived at Imola with 55 points in the constructors' championship — "
        "solidly sixth, with no realistic chance of catching VCARB in fifth or fending off "
        "McLaren's charge from seventh. By the end of qualifying, they had pole position, "
        "both cars in Q3, and a garage buzzing with an energy that has been absent from "
        "the Grove headquarters since 2025.\n\n"
        "Russell's pole was the headline, but Carlos Sainz's P10 — his second consecutive "
        "Q3 appearance after the sprint recovery — was arguably just as important for the "
        "team. The Spaniard has struggled to find consistent performance in the FW47, but "
        "the setup changes that unlocked Russell's pace appear to have translated to Sainz's "
        "car as well. For a team that has often built cars that only one driver can extract "
        "performance from, this represents genuine progress.\n\n"
        "The secret to Williams' Imola pace lies in a suspension geometry change that the "
        "team brought as a late-specification upgrade. The new rear wishbone configuration "
        "allowed both drivers to run a lower rear ride height without triggering the bouncing "
        "that has plagued the FW47 in high-speed corners all season. The result was a "
        "significant reduction in drag — Williams calculated a 0.12-second improvement in "
        "top speed through the speed traps — and a car that could carry more speed through "
        "Piratella and Acque Minerali.\n\n"
        "Team principal James Vowles was measured but clearly moved. 'This is the result "
        "of a lot of hard work from everyone at Grove. We've been chipping away at the "
        "car's weaknesses all season, and at this track, the pieces fell into place. But "
        "qualifying is one thing — we need to convert this into a strong race result.'\n\n"
        "The challenge now is race pace. Williams has scored points in only 8 of 13 race "
        "weekends this season, and their tyre degradation on high-fuel runs remains a "
        "weakness. But from pole position at Imola, with a clear air start and a driver "
        "of Russell's caliber, the opportunity for a landmark result is real."
    ),
    "reporterQuote": (
        "The PR departments want you to think Piastri and Antonelli were best friends, "
        "but I saw the telemetry from 2027—they loathed losing to each other. Now look "
        "at the grid. Carlos Sainz is wasting his twilight years at Williams, while "
        "Mercedes is content fighting for minor points with Tsunoda and Vesti. The sport "
        "needs its teeth back."
    ),
    "image": "Images/Generic tracks/Screenshot 2026-07-01 132950.png"
})

new_articles.append({
    "section": "Standings Watch", "tag": "Qualifying",
    "title": "Imola GP Qualifying Roundup: Russell Shocks the World, Sargeant Stuns, and the Title Battle Tightens",
    "source": "CHLOE \"CHLO\" MARTINEZ, F1 Grid Unlocked (Digital & Social Media)",
    "reporter": "CHLOE \"CHLO\" MARTINEZ",
    "publication": "F1 Grid Unlocked (Digital & Social Media)",
    "content": (
        "Let me be honest with you: I did not have George Russell on pole at Imola on my "
        "qualifying predictions. I did not have Logan Sargeant in P8. I did not have Bearman "
        "outside the top five. Qualifying at Imola was a curveball factory, and here's what "
        "it all means for Sunday.\n\n"
        "CHAMPIONSHIP IMPLICATIONS: Antonelli (P4) qualified behind Verstappen (P3), which "
        "means the championship leader will need to overtake a Red Bull to gain meaningful "
        "points on Sunday. The good news for Audi: Antonelli's race pace has been consistently "
        "stronger than his qualifying pace, and he has overtaken Verstappen in three of the "
        "last four Grands Prix. The bad news: starting behind a Ferrari (Leclerc P2) and a "
        "Red Bull (Verstappen P3) on a track where overtaking is limited is a serious challenge.\n\n"
        "WILLIAMS' BIG MOMENT: Russell's pole is Williams' first since 2025 and gives the "
        "team a genuine shot at victory. The last time Williams won a Grand Prix was 2024. "
        "The last time they won from pole was... a long time ago. If Russell can convert, "
        "it would be the story of the season.\n\n"
        "SAUBER'S HERO: 8 points in the constructors' championship, P8 on the grid. Sargeant "
        "has scored points in a car that has no business scoring points. Watch him on the "
        "opening laps — if he holds position, the points are there for the taking.\n\n"
        "BEARMAN'S MYSTERY: From sprint pole to P7 in GP qualifying. The young Red Bull "
        "driver needs to find consistency across formats. The talent is undeniable, but the "
        "gap between his peak and his baseline is too large.\n\n"
        "SUNDAY PREDICTION: Verstappen wins from P3, Antonelli P2, Leclerc P3. Russell holds "
        "on for P4. But I've been wrong about everything today, so take that with a grain "
        "of salt."
    ),
    "reporterQuote": (
        "Can we talk about Kimi Antonelli? 69 wins at 24 years old! The tech-boomers "
        "want to credit the Audi factory, but Kimi is dragging that car to P1 in "
        "2031. Also, keep your eyes on Pourchaire—McLaren is cooking something "
        "special, and he's the one to deliver it."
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
    {"name": "Pole Position Pete", "handle": "@paddock_pete", "badge": "FAN", "color": "#00594F", "round": R,
     "text": "GEORGE RUSSELL ON POLE! WILLIAMS! AT IMOLA! I just woke up my entire building. The FW47 is a rocket in Q3. If Russell wins tomorrow it's the feel-good story of the decade."},
    {"name": "Sauber Surprise", "handle": "@sauber_fan_4life", "badge": "FAN", "color": "#66BB6A", "round": R,
     "text": "LOGAN SARGEANT P8! IN A KICK SAUBER! I have no idea how this happened and I don't care. This is the best qualifying for the team since... I honestly can't remember. Please let him score points tomorrow."},
    {"name": "Bearman Believer", "handle": "@ollie_rising", "badge": "FAN", "color": "#3671C6", "round": R,
     "text": "Sprint polesitter to P7 in GP qualifying. What happened to Bearman? The Red Bull setup changes didn't work for him but worked for Verstappen. That's a worrying pattern — Max is still the reference at Red Bull when it matters."},
    {"name": "Strategy Sam", "handle": "@strategy_call", "badge": "ANALYST", "color": "#9a9ea5", "round": R,
     "text": "Key stat: Russell's pole lap was faster than Bearman's sprint pole (1:12.899 vs 1:12.757). Wait, that's slower. I'm confused. Track evolution or different fuel loads? Either way, Williams finding 0.5s between Q2 and Q3 is suspiciously good."},
    {"name": "Leclerc Loyalist", "handle": "@leclerc_forever", "badge": "TIFOSI", "color": "#E8002D", "round": R,
     "text": "Leclerc 0.016s off pole. SIXTEEN THOUSANDTHS. That's a sneeze. That's a blink. That's the difference between front row and pole against a Williams at Imola. The race pace is better. Charles wins from P2. Trust the process 🇮🇹"},
    {"name": "Conspiracy Carl", "handle": "@tinfoil_helmet", "badge": "CONSPIRACY", "color": "#ffa726", "round": R,
     "text": "<span class=\"rumour\">Hot take:</span> Williams' sudden pace at Imola is suspicious. They bring a 'late-spec suspension upgrade' and jump from midfield to pole? Either the FIA needs to check that rear wishbone or James Vowles sold his soul. In a year where Audi's parts quality is apparently terrible, Williams finding half a second overnight is... convenient."},
    {"name": "Imola Local", "handle": "@tifosi_del_sabato", "badge": "FAN", "color": "#E8002D", "round": R,
     "text": "The atmosphere in the grandstands when Russell crossed the line was electric. Even the tifosi were cheering — and we NEVER cheer for a Williams. This is what F1 is about. Tomorrow is going to be carnage through Tamburello on lap one."},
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
meta["headline"] = "Russell Stuns Imola: Williams on Pole, Sargeant P8, Bearman Only P7"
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
