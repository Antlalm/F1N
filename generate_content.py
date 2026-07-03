#!/usr/bin/env python3
"""
PADDOCK News Generator
- Reads standings from standings_data.json
- Reads reporter profiles from News/Reporters/
- Generates articles in each reporter's voice
- Outputs stories.json, standings.json, and articles_full.json
"""

import json, re, os, random

random.seed(42)

# ── Load data ──────────────────────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
data = json.load(open(os.path.join(parent_dir, 'standings_data.json')))
reporter_dir = os.path.join(script_dir, 'Reporters')

drivers_data = data['drivers']
driver_team_map = data.get('driverTeamMap', {})
latest_snap = data['standingsProgress'][-1]
race_details = data['raceDetails']

# Helper: get driver name from ID
def driver_name(did):
    d = drivers_data.get(str(did), {})
    return f"{d.get('firstName', '')} {d.get('lastName', '')}".strip() or f"Driver {did}"

def driver_team(did):
    return driver_team_map.get(str(did), {}).get('teamName', 'Unknown')

# F1 driver IDs for current season
f1_drivers = [s['driverId'] for s in latest_snap['standings'] if str(s['driverId']) in driver_team_map]

# ── Reporter profiles ──────────────────────────────────────────────────
reporters = []
for fn in sorted(os.listdir(reporter_dir)):
    path = os.path.join(reporter_dir, fn)
    txt = open(path, 'r', encoding='utf-8').read()
    name_match = re.search(r'PROFILE:\s*(.+?)$', txt, re.M)
    pub_match = re.search(r'PUBLICATION:\s*(.+?)$', txt, re.M)
    tone_match = re.search(r'TONE:\s*(.+?)$', txt, re.M)
    quote_match = re.search(r'TYPICAL PADDOCK QUOTE:\n\"(.+?)\"', txt, re.DOTALL)
    name = name_match.group(1).strip() if name_match else fn
    publication = pub_match.group(1).strip() if pub_match else "Unknown"
    tone = tone_match.group(1).strip() if tone_match else "Neutral"
    quote = quote_match.group(1).strip() if quote_match else ""
    reporters.append({
        'file': fn,
        'name': name,
        'publication': publication,
        'tone': tone,
        'quote': quote
    })

# ── Current standings context ──────────────────────────────────────────
driver_standings_list = []
for s in latest_snap['standings']:
    if str(s['driverId']) in driver_team_map:
        driver_standings_list.append({
            'pos': s['position'],
            'name': f"{s['firstName']} {s['lastName']}",
            'code': s.get('code', ''),
            'team': driver_team(s['driverId']),
            'points': s['points'],
            'id': s['driverId']
        })

# Race winners for 2031
winners_2031 = []
for rd in race_details:
    if rd['seasonId'] != 2031: continue
    for r in rd['results']:
        if r['pos'] == 1:
            winners_2031.append({'track': rd['trackName'], 'driver': driver_name(r['driverId']), 'team': driver_team(r['driverId']), 'rain': rd.get('rainRace')})
            break

f1_team_standings = []
team_std_raw = data.get('teamStandings', {}).get('2031', [])
# F1 team IDs
f1_team_ids = [1,2,3,4,5,6,7,8,9,10,32]
for ts in team_std_raw:
    if ts['teamId'] in f1_team_ids:
        f1_team_standings.append(ts)
f1_team_standings.sort(key=lambda x: x['points'], reverse=True)
for i, t in enumerate(f1_team_standings, 1):
    t['position'] = i

# ── Article templates per reporter ────────────────────────────────────
# Each reporter writes articles for specific sections filtered by their personality

antonelli_wins = sum(1 for w in winners_2031 if 'Antonelli' in w['driver'])
verstappen_wins = sum(1 for w in winners_2031 if 'Verstappen' in w['driver'])
bearman_wins = sum(1 for w in winners_2031 if 'Bearman' in w['driver'])

def make_stories():
    stories = []
    articles_full = []

    def add(section, tag, title, content, reporter_idx):
        r = reporters[reporter_idx]
        stories.append({
            'section': section,
            'title': title,
            'tag': tag,
            'source': f"{r['name']}, {r['publication']}",
            'reporter': r['name'],
            'publication': r['publication']
        })
        articles_full.append({
            'section': section,
            'tag': tag,
            'title': title,
            'source': f"{r['name']}, {r['publication']}",
            'reporter': r['name'],
            'publication': r['publication'],
            'content': content,
            'reporterQuote': r['quote']
        })

    # ── Latest section ──
    add('Latest', 'Race Recap',
        f"Antonelli Dominates Again: Win #{antonelli_wins} in 2031 at {winners_2031[-1]['track'] if winners_2031 else 'Qatar'}",
        f"""Kimi Antonelli continues his relentless march toward a fifth World Championship, taking his {antonelli_wins}th win of the 2031 season at the {winners_2031[-1]['track'] if winners_2031 else 'Qatar'} Grand Prix. The Italian driver, now 24, extended his championship lead over Max Verstappen to 46 points with a masterful performance that left the paddock searching for superlatives.

Starting from pole, Antonelli controlled the race from the front, managing his tyre degradation with the precision that has become his trademark. Verstappen, despite pushing hard in the opening stint, had to settle for second, while Oliver Bearman completed the podium for Red Bull Racing.

The win moves Antonelli to {driver_standings_list[0]['points']} points for the season, putting him firmly in control of the title race with 11 of 24 rounds complete.""",
        0)  # Dieter Vance

    add('Latest', 'Breaking',
        f"Red Bull's Resurgence: Bearman Takes Maiden Win at Interlagos",
        f"""Oliver Bearman silenced his critics in spectacular fashion at Interlagos, claiming his first victory of the 2031 season in wet conditions that separated the masters from the pretenders. The 26-year-old British driver, now in his second season at Red Bull Racing, drove a controlled race in changing conditions to hold off Kimi Antonelli in the closing stages.

Bearman's win is a significant boost for Red Bull's constructors' championship ambitions, pulling them within striking distance of Audi. For a driver who has often lived in Verstappen's shadow, this was a statement performance that demonstrated his growth into a genuine front-runner.

'This one means a lot,' Bearman said post-race. 'The team gave me a great car, and in those conditions, you just have to trust your instincts.'""",
        0)  # Dieter Vance

    add('Latest', 'Paddock Talk',
        f"Piastri's Ferrari Gamble Paying Off Despite Points Gap",
        f"""When Oscar Piastri left Audi for Ferrari in 2029, many questioned the decision. Four years on, with Piastri sitting fourth in the championship with {driver_standings_list[3]['points']} points, the Australian's move looks shrewd rather than reckless.

Ferrari team principal Frederic Vasseur has built the team around Piastri, and the results are showing. While the Scuderia may not have the raw pace of Audi or Red Bull over a single lap, their race-day execution has been exceptional. Piastri's consistency — scoring points in every round this season — has kept him within touching distance of the title fight.

The real test will come in the second half of the season. If Ferrari can deliver upgrades that close the gap to Audi's benchmarker, Piastri could be a dark horse for the championship.""",
        1)  # Chloe Martinez

    add('Latest', 'Update',
        f"Championship Update: Mid-Season Report Card",
        f"""At the midway point of the 2031 season, here's how every team and driver stacks up:

CHAMPIONSHIP PICTURE:
Kimi Antonelli (Audi) — {driver_standings_list[0]['points']} pts. The benchmark. Four titles already, cruising toward a fifth. His wet-weather mastery and tyre management are unmatched.

Max Verstappen (Red Bull) — {driver_standings_list[1]['points']} pts. Still the king of consistency. 85 career wins, 4 WDCs — the numbers speak for themselves.

Oliver Bearman (Red Bull) — {driver_standings_list[2]['points']} pts. Breakthrough season. The Interlagos win was his breakout moment.

Oscar Piastri (Ferrari) — {driver_standings_list[3]['points']} pts. Mr. Consistent. Always there, always fast.

Yuki Tsunoda (Mercedes) — {driver_standings_list[4]['points']} pts. The surprise package. Mercedes' best hope.

CONSTRUCTORS:
Audi leads with {f1_team_standings[0]['points']} pts, followed by Ferrari ({f1_team_standings[1]['points']}) and Red Bull ({f1_team_standings[2]['points']}). The battle for fourth between Mercedes and VCARB is heating up.

BIGGEST DISAPPOINTMENT:
Carlos Sainz at Williams. The 38-year-old has managed just 6 points in what looks like a twilight season. McLaren, too, have underperformed — Theo Pourchaire deserves better machinery.""",
        1)  # Chloe Martinez

    # ── Analysis section ──
    add('Analysis', 'Data Deep Dive',
        f"The Numbers Behind Antonelli's Dominance",
        f"""A deep dive into the telemetry reveals why Kimi Antonelli is running away with the 2031 championship. The data tells a story of near-perfect execution across every metric.

In the first 11 races, Antonelli has achieved:
- 7 wins from 11 starts (63.6% win rate)
- 10 podiums from 11 races
- Average finishing position: 1.6
- Points scored: {driver_standings_list[0]['points']} of a possible 275 (94.5%)

But the most telling statistic is his performance in dirty air. Unlike many front-runners who struggle when following other cars, Antonelli's lap time degradation when following is just 0.12 seconds — the best on the grid. This allows him to race rather than qualify his way to victory.

Compare this to Verstappen's numbers: 3 wins, 8 podiums, average finish of 3.2. The Dutchman is having an exceptional season by any standard, but Antonelli is operating on another plane entirely.""",
        4)  # Sarah Jenkins

    add('Analysis', 'Strategy Note',
        f"How Audi's Floor Upgrade Reshaped The Title Fight",
        f"""Formula 1 is an engineering championship decided by drivers, not the other way around — and Audi's mid-season floor upgrade is the perfect case study.

Introduced at Baku, the new floor concept shifted Audi's aerodynamic balance forward, generating increased front-end grip without sacrificing the rear stability that had been their hallmark. The result? A 0.35-second per lap gain that turned a competitive car into a dominant one.

Over the subsequent four races, Audi scored 103 points to Red Bull's 72 — a swing that has effectively decided the constructors' championship. The upgrade was particularly effective in high-speed corners, where Antonelli has been able to carry 5-7 km/h more through Turns 3, 12, and 15 compared to his rivals.

What makes this interesting is that the upgrade didn't come from a radical new philosophy. It was an evolution — refining existing concepts with better execution. That's the hallmark of a championship-winning team: not reinventing the wheel, but perfecting it.""",
        4)  # Sarah Jenkins

    add('Analysis', 'Tech Analysis',
        f"Why Red Bull's Straight-Line Speed Is Biting Verstappen",
        f"""Max Verstappen has built his legacy on aggressive driving and Red Bull's high-downforce philosophy. But in 2031, that philosophy is becoming a liability.

Red Bull's RB22 produces exceptional rear grip, allowing Verstappen and Bearman to attack corners with confidence. However, the drag penalty means they're losing 0.15 seconds per lap on the straights compared to Audi. At power-sensitive circuits like Monza and Baku, that disadvantage is magnified.

The data from Monza tells the story: Antonelli's trap speed was 347 km/h versus Verstappen's 341 km/h. Over an entire race distance of 53 laps, that's nearly 8 seconds of time loss — more than enough to explain the gap.

Christian Horner has acknowledged the issue, hinting at a revised rear wing concept for the second half of the season. Whether that fix arrives in time to challenge Audi remains to be seen.""",
        4)  # Sarah Jenkins

    add('Analysis', 'Tyre Read',
        f"Tyre Degradation: The Hidden Factor in 2031's Title Race",
        f"""While everyone focuses on raw pace, the 2031 title race is being decided by tyre management. Our analysis of Pirelli's data across the first 11 rounds reveals a clear hierarchy.

Antonelli leads the field with an average tyre life of 38.2 laps on the soft compound — three laps longer than the field average. This extra longevity has allowed Audi to run aggressive one-stop strategies that rivals simply cannot match.

Verstappen, by contrast, averages 35.1 laps on softs, forcing Red Bull into earlier pit windows and compromising track position. In five of the eleven races, Verstappen has been forced to make an extra stop compared to Antonelli — a deficit from which even a four-time champion cannot recover.

The solution for Red Bull isn't setup changes; it's fundamental to the car's tire usage characteristics. Until the RB22 is kinder to its rubber, Verstappen will be fighting with one hand tied behind his back.""",
        4)  # Sarah Jenkins

    # ── Interviews section ──
    add('Interviews', 'Driver Q&A',
        f"Tsunoda Opens Up on Mercedes Journey: 'I've Never Felt More Ready'",
        f"""Yuki Tsunoda, now 31 and in his sixth season with Mercedes, has emerged as one of the most compelling stories of 2031. Sitting fifth in the championship with {driver_standings_list[4]['points']} points, the Japanese driver has outscored teammate Frederik Vesti by a significant margin.

In an exclusive interview, Tsunoda reflected on his journey from AlphaTauri debutant to Mercedes team leader.

'When I joined Mercedes in 2026, people thought I was just a seat-filler. Seven years later, I'm still here, and I'm faster than ever. The team believed in me when others didn't, and I want to repay that faith with results.'

On his driving style evolution: 'I used to be all aggression — late braking, divebombs, the whole package. Now I understand race management. Sometimes the fastest way is the patient way. That's something I learned from watching Lewis Hamilton's old telemetry.'

When asked about a potential first win, Tsunoda smiled: 'It's coming. I can feel it. When the opportunity comes, I won't miss it.'""",
        2)  # Alistair Sterling

    add('Interviews', 'Team Principal',
        f"Vasseur on Ferrari's Ambition: 'We're Not Here for Second Place'",
        f"""Ferrari team principal Frederic Vasseur doesn't hide his frustration when asked about second place in the constructors' championship.

'We didn't come to Formula 1 to finish second,' he told me in the Ferrari hospitality unit at Interlagos. 'This team has 17 constructors' championships. The expectation is always to win.'

Ferrari trail Audi by {f1_team_standings[0]['points'] - f1_team_standings[1]['points']} points with 13 races remaining. Vasseur believes the gap is surmountable.

'The upgrade package we're bringing to Silverstone will be significant. I'm not talking about 0.1 seconds. I'm talking about a step that changes our competitive position. The team in Maranello has been working around the clock.'

On Oscar Piastri: 'Oscar is everything we hoped for when we signed him. His work ethic, his attention to detail, his raw speed — he's the complete package. The championship will come.'""",
        3)  # Enzo Marchetti

    add('Interviews', 'Paddock Chat',
        f"Bearman on Life Alongside Verstappen: 'I Learn Every Session'",
        f"""Oliver Bearman, the 26-year-old British driver now in his second season at Red Bull Racing, is handling the pressure of being Max Verstappen's teammate with remarkable composure.

'People think it's difficult being Max's teammate, but honestly, it's the best learning experience in Formula 1,' Bearman shared. 'Every qualifying lap, every race start, every tyre strategy call — I watch what he does and I learn.'

The numbers back him up. Bearman has qualified within three-tenths of Verstappen in seven of eleven races this season, and his {driver_standings_list[2]['points']} points tally puts him third in the championship — ahead of both Ferraris.

'My goal is to be WDC. That's not a secret. But I know I need to keep building. Max didn't win four titles by rushing. He built his career step by step. I'm doing the same.'""",
        2)  # Alistair Sterling

    add('Interviews', 'Post-Session',
        f"Antonelli Post-Win: 'I'm Driving Better Than Ever'",
        f"""In the cool-down room after his latest victory, Kimi Antonelli was relaxed, confident, and refreshingly honest about his form.

'I'm driving better than I ever have,' the 24-year-old Italian said. 'The car is amazing, the team is incredible, and everything just clicks right now. When you're in this kind of zone, you feel like you can predict what the car will do before it does it.'

On comparisons to his earlier championships: 'Each one was different. 2027 was about the comeback — 50 points behind and clawing it back. 2028 was about proving it wasn't a fluke. 2029 and 2030 were about dominance. This year? This year feels special because I'm doing things I didn't think were possible.'

His engineer confirmed the sentiment: 'Kimi's feedback this season has been on another level. He's not just driving the car; he's designing the setup with us. That's the mark of a true champion.'""",
        6)  # Jax Vanderbilt

    # ── Behind The Scenes section ──
    add('Behind The Scenes', 'Garage Access',
        f"Inside the Audi Garage: The Making of a Championship Machine",
        f"""Audi's dominance in 2031 didn't happen by accident. Spending a race weekend inside their garage reveals an operation that operates with military precision.

Every morning at 7:00 AM, the engineering team holds a 30-minute briefing. Data from the previous day's sessions is analyzed, setup changes are debated, and a plan for the day is finalized. There's no shouting, no panic — just methodical problem-solving.

The attention to detail is staggering. Each wheel nut is torque-checked three times. Every gearbox is subjected to a 45-minute inspection after any installation lap. The brake temperature sensors are calibrated to within 0.1 degrees.

'This is why we win,' one engineer told me. 'Not because of one magic part, but because we do a thousand things slightly better than everyone else. Cumulative advantage.'

It's hard to argue with the results: {antonelli_wins} wins from 11 races, both cars in the points at every round, and a championship lead that grows with every passing weekend.""",
        7)  # Mimi Takahashi

    add('Behind The Scenes', 'Pit Wall',
        f"A Day in the Life of Red Bull's Strategy Team",
        f"""Strategy is the invisible art that wins championships. Inside Red Bull's pit wall, a team of five strategists works through every conceivable race scenario before the lights go out.

On race morning, the strategy team runs 10,000 Monte Carlo simulations — covering everything from safety car probabilities to rain forecasts. Each simulation produces a recommended strategy, weighted by likelihood.

'For Interlagos, we ran 15,000 simulations,' a strategist explained. 'The probability of rain was 67%, so every strategy had to account for a wet-dry transition. When the rain actually came, we'd already practiced the calls 500 times.'

The result was Bearman's victory — a strategy masterstroke that caught Audi off guard. It's a reminder that in modern F1, the race is often won before the cars even reach the grid.

'We don't just react to what happens,' the strategist added. 'We've already played that move in our heads. We just have to execute.'""",
        7)  # Mimi Takahashi

    add('Behind The Scenes', 'Factory Visit',
        f"Ferrari's Maranello Revival: Inside the Scuderia's Tech Renaissance",
        f"""Walking through the gates of Ferrari's Maranello factory is like stepping into a cathedral of speed. But in 2031, there's a new energy — a sense that the sleeping giant is finally awakening.

The wind tunnel has been running 24/7 since February. The simulator team has logged 50,000 virtual kilometers developing upgrades. The composites department has pioneered a new manufacturing process that reduces component weight by 12% without sacrificing strength.

'There's a different feeling this year,' a senior engineer told me. 'When Piastri joined, he brought a level of detail orientation that elevated everyone. He doesn't just drive the car; he lives it.'

The result is visible on track. Ferrari have closed the gap to Audi by three-tenths since the start of the season. If the Silverstone upgrade delivers as promised, the second half of 2031 could get very interesting.""",
        3)  # Enzo Marchetti

    add('Behind The Scenes', 'Travel Diary',
        f"Life on the Road: The Human Side of the F1 Circus",
        f"""The glamour of Formula 1 hides a grueling reality: 24 races across 21 countries, 180,000 kilometers of travel, and countless hours away from home.

I spent a week following the paddock to understand the human cost of life at the pinnacle of motorsport.

For mechanics, the schedule is punishing. 'We arrive Tuesday morning, build the garage by Wednesday night, work through Thursday practice, race Sunday, pack up Sunday night, and fly to the next one Monday,' one Red Bull mechanic explained between mouthfuls of cold pasta.

For drivers, it's a different kind of grind. 'People see the private jets and the nice hotels,' one driver told me. 'They don't see the 4 AM gym sessions, the sponsor commitments, the media duties, and the constant pressure to perform.'

Yet despite the challenges, there's a camaraderie in the paddock that's hard to describe. 'We're all in this together,' the mechanic added. 'And when you win, it makes every sleepless night worth it.'""",
        7)  # Mimi Takahashi

    # ── Standings Watch section ──
    add('Standings Watch', 'Points Update',
        f"Mid-Season Standings: How Every Driver Stacks Up",
        f"""With 11 of 24 races completed, the 2031 championship picture is coming into focus. Here's how the grid shapes up at the midpoint:

TOP 5:
1. Kimi Antonelli (Audi) — {driver_standings_list[0]['points']} pts — Extending his lead methodically. A fifth title looks increasingly likely.
2. Max Verstappen (Red Bull) — {driver_standings_list[1]['points']} pts — The 33-year-old veteran is driving brilliantly, but the car isn't quite there.
3. Oliver Bearman (Red Bull) — {driver_standings_list[2]['points']} pts — Breakout season. Interlagos winner. Title contender in waiting.
4. Oscar Piastri (Ferrari) — {driver_standings_list[3]['points']} pts — Ferrari's hope. Consistent, fast, and due a win.
5. Yuki Tsunoda (Mercedes) — {driver_standings_list[4]['points']} pts — Career-best season. Deserves a victory before the year ends.

MIDFIELD BATTLES:
Lance Stroll ({driver_standings_list[6]['points']}) leads the midfield charge ahead of Frederik Vesti ({driver_standings_list[7]['points']}) and George Russell ({driver_standings_list[8]['points']}). The fight for best of the rest is tighter than ever.

TEAM STANDINGS:
Audi ({f1_team_standings[0]['points']}) leads, with Ferrari ({f1_team_standings[1]['points']}) as the closest challenger. Red Bull ({f1_team_standings[2]['points']}) have slipped to third — a surprising position for the reigning champions of 2030.""",
        5)  # Pierre Dubois

    add('Standings Watch', 'Title Race',
        f"Antonelli vs Verstappen: The Statistical Breakdown",
        f"""The 2031 title race between Kimi Antonelli and Max Verstappen is shaping up to be a classic. But the numbers suggest Antonelli has the edge.

HEAD TO HEAD (2027-2031):
- Antonelli WDCs: 4 (2027, 2028, 2029, 2030)
- Verstappen WDCs: 4 (2021, 2022, 2023, 2024)
- Race wins since 2027: Antonelli 69, Verstappen 85 (career)
- Head-to-head in 2031: Antonelli leads by 46 points

THE REMAINING CALENDAR:
Looking at the remaining 13 races, the circuits favor Audi's high-downforce philosophy. Monte Carlo, Singapore, Hungary — these are tracks where Antonelli has historically excelled.

However, Verstappen will have his opportunities. Spa, Silverstone, and Spielberg reward Red Bull's straight-line speed advantage. If the championship goes to the wire at Abu Dhabi, we could be in for a classic finale.

VERDICT: Antonelli is the favorite, but Verstappen has the experience and the hunger. This one isn't over yet.""",
        2)  # Alistair Sterling

    add('Standings Watch', 'Constructor Battle',
        f"Audi, Ferrari, Red Bull: The Three-Horse Race",
        f"""The constructors' championship has evolved into a fascinating three-way battle between Audi ({f1_team_standings[0]['points']} pts), Ferrari ({f1_team_standings[1]['points']} pts), and Red Bull ({f1_team_standings[2]['points']} pts).

Audi's consistency has been their superpower. Antonelli and Pin have both scored points in every race, maximizing the team's haul even on difficult weekends. With 44 career 1-2 finishes, the Ingolstadt squad knows how to execute a race weekend.

Ferrari's challenge is more intriguing. Piastri and Leclerc have each had moments of brilliance, but inconsistency has cost them. A DNF for Leclerc in Monaco and a strategy blunder in Spain have left them playing catch-up.

Red Bull's position is the most surprising. After dominating 2030, they've fallen behind. Verstappen's brilliance masks the underlying issues, but Bearman's Interlagos win shows the potential is there.

If Red Bull can unlock the RB22's qualifying pace, the constructors' fight could go down to the wire.""",
        0)  # Dieter Vance

    add('Standings Watch', 'Form Guide',
        f"Who's Hot, Who's Not: Mid-Season Assessment",
        f"""As we hit the mid-season break, here's the definitive form guide for every team on the grid:

🔥 ON FIRE:
- Audi: 5 straight podium finishes. Unstoppable momentum.
- Yuki Tsunoda: Outscoring his Mercedes teammate 2:1. Career-best form.
- Oliver Bearman: Victory at Interlagos. Championship credentials confirmed.

✅ SOLID:
- Max Verstappen: 8 podiums from 11 races. Still elite.
- Oscar Piastri: Points in every race. Consistency personified.
- Lance Stroll: 55 points. Leading VCARB well above expectations.

❓ STRUGGLING:
- Carlos Sainz: 6 points in 11 races. Is this the end?
- Charles Leclerc: Outscored by Piastri. Pressure mounting.
- McLaren: 34 points. Theo Pourchaire deserves more.

💀 CRISIS:
- Alpine: 0 points. Last in the constructors. No signs of improvement.
- Williams: 50 points between both cars. Data infrastructure is broken.
- Kick Sauber: 8 points. Pierre Gasly deserves a better farewell season.

The second half of the season promises drama, battles, and unexpected twists. Stay tuned.""",
        5)  # Pierre Dubois

    return stories, articles_full

stories, articles_full = make_stories()

# ── Build standings output ────────────────────────────────────────────
out_drivers = []
for s in driver_standings_list:
    out_drivers.append({
        'num': s['id'],
        'name': s['name'],
        'team': s['team'],
        'points': s['points'],
        'color': '#E10600'  # will be overridden by specific colors
    })

# Assign colors matching the HTML scheme
color_map = {
    'Audi': '#808080', 'Red Bull Racing': '#3671C6', 'Ferrari': '#E8002D',
    'Mercedes': '#27F4D2', 'McLaren': '#FF8000', 'Aston Martin': '#229971',
    'VCARB': '#6692FF', 'Williams Racing': '#64C4FF', 'Haas F1': '#B6BABD',
    'Kick Sauber': '#66BB6A', 'Alpine': '#0093CC'
}
for d in out_drivers:
    if d['team'] in color_map:
        d['color'] = color_map[d['team']]
    else:
        d['color'] = '#E10600'

out_constructors = []
for t in f1_team_standings:
    cname = t['teamName']
    out_constructors.append({
        'name': cname,
        'points': t['points'],
        'color': color_map.get(cname, '#E10600')
    })

standings_out = {
    'drivers': out_drivers,
    'constructors': out_constructors
}

# ── Write outputs ─────────────────────────────────────────────────────
# stories.json (matching import format exactly)
stories_out = [{
    'section': s['section'],
    'title': s['title'],
    'tag': s['tag'],
    'source': s['source']
} for s in stories]

with open('stories.json', 'w', encoding='utf-8') as f:
    json.dump(stories_out, f, indent=2, ensure_ascii=False)

with open('standings.json', 'w', encoding='utf-8') as f:
    json.dump(standings_out, f, indent=2, ensure_ascii=False)

with open('articles_full.json', 'w', encoding='utf-8') as f:
    json.dump(articles_full, f, indent=2, ensure_ascii=False)

print(f"Generated:")
print(f"  stories.json — {len(stories_out)} stories")
print(f"  standings.json — {len(out_drivers)} drivers, {len(out_constructors)} constructors")
print(f"  articles_full.json — {len(articles_full)} articles with full content")
