#!/usr/bin/env python3
"""Read articles_full.json and extend each article with more content."""
import json, os, re, random

random.seed(42)

script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)

articles = json.load(open(os.path.join(script_dir, 'articles_full.json'), encoding='utf-8'))
data = json.load(open(os.path.join(parent_dir, 'standings_data.json')))

# Gather race data for context
race_details = data['raceDetails']
drivers_data = data['drivers']
driver_team_map = data.get('driverTeamMap', {})
latest_snap = data['standingsProgress'][-1]

def driver_name(did):
    d = drivers_data.get(str(did), {})
    return f"{d.get('firstName', '')} {d.get('lastName', '')}".strip() or f"Driver {did}"

# Get race-by-race results for context
race_winners_2031 = []
for rd in race_details:
    if rd['seasonId'] != 2031: continue
    for r in rd['results']:
        if r['pos'] == 1:
            race_winners_2031.append({
                'track': rd['trackName'],
                'driver': driver_name(r['driverId']),
                'team': driver_team_map.get(str(r['driverId']), {}).get('teamName', ''),
                'points': r['points']
            })
            break

driver_standings_list = []
for s in latest_snap['standings']:
    if str(s['driverId']) in driver_team_map:
        driver_standings_list.append({
            'pos': s['position'],
            'name': f"{s['firstName']} {s['lastName']}",
            'code': s.get('code', ''),
            'team': driver_team_map[str(s['driverId'])]['teamName'],
            'points': s['points'],
            'id': s['driverId']
        })

antonelli = driver_standings_list[0]
verstappen = driver_standings_list[1]
bearman = driver_standings_list[2]
piastri = driver_standings_list[3]
tsunoda = driver_standings_list[4]
leclerc = driver_standings_list[5]
stroll = driver_standings_list[6]

# ── Extension content per article (matched by title) ──
extensions = {
    "Antonelli Dominates Again: Win #7 in 2031 at Interlagos": [
        "The victory extends a remarkable run of form for Antonelli, who has now won seven of the eleven races held so far in 2031 — a strike rate that puts him among the all-time great single-season performers. Only Michael Schumacher's 2004 campaign (13 wins from 18 races) and Sebastian Vettel's 2013 charge (9 consecutive wins) sit above what the Italian is currently achieving.",
        "For Verstappen, the result was a case of damage limitation. The Dutchman never quite had the pace to challenge Antonelli over a full race stint, but his second place extends his record of finishing on the podium in every race this season where he has seen the chequered flag. 'We're maximizing what we have,' Verstappen said afterwards. 'Kimi is in a different league right now, but we'll keep pushing.'",
        "The championship picture is now unmistakably clear: Antonelli leads Verstappen by 46 points with 13 races remaining. At his current scoring rate of approximately 23.6 points per weekend, the Italian would amass 567 points over a full 24-race season — a total that would eclipse the all-time record of 549 set by Antonelli himself in 2029. The question is no longer whether he will win the title, but when."
    ],
    "Red Bull's Resurgence: Bearman Takes Maiden Win at Interlagos": [
        "The rain that arrived thirty minutes before the start changed everything. Teams scrambled to adjust strategies, and in the chaos, Bearman found his moment. While Verstappen — starting from pole — opted for the conservative intermediate tyre choice, Bearman's side of the garage rolled the dice on full wets, a gamble that paid off when the rain intensified ten minutes into the race.",
        "'I saw Max struggling with the inters, and I trusted my guys,' Bearman explained. 'They said the rain was going to get heavier, and they were right. Sometimes you have to take risks to win in this sport, and today everything clicked.' By lap 8, Bearman had built a 12-second gap that he managed expertly, pitting at exactly the right moment when the track began to dry.",
        "The win has broader implications for Red Bull's season. Team principal Christian Horner described it as 'the result we've been waiting for' and pointed to Bearman's growing confidence as a key factor for the second half of the championship. 'Oliver is no longer a rookie finding his feet. He's a Grand Prix winner, and that changes everything about how he approaches a race weekend.'"
    ],
    "Piastri's Ferrari Gamble Paying Off Despite Points Gap": [
        "Piastri's move to Maranello was one of the most talked-about driver transfers of the decade. When he walked away from a dominant Audi outfit in 2028, the paddock was divided: some called it a brave quest for legacy, others questioned his sanity. Today, with 140 points and a podium in every race he's finished, the Australian is making his case.",
        "'I didn't come to Ferrari to be comfortable,' Piastri said in a recent interview. 'I came here to build something. Audi was winning, but I was one of two drivers in a machine that was designed to win. At Ferrari, I'm part of a project — a team that's hungry, that's investing, and that believes in me as its leader.' The statistics support his claim: Piastri has outqualified Leclerc 7-4 this season and has a higher average finishing position.",
        "Ferrari's trajectory is undeniable. Since Piastri's arrival, the team has closed the gap to the front by an average of 0.3 seconds per lap, and their development rate over the past eighteen months is the best on the grid. 'Oscar has brought a level of technical feedback that we haven't had since Michael,' one Ferrari engineer admitted. 'He doesn't just tell us the car is understeering — he tells us which corner, which entry speed, and what he thinks the fix should be.'"
    ],
    "Championship Update: Mid-Season Report Card": [
        "The midfield battle deserves closer scrutiny. Lance Stroll sits seventh with 55 points, driving the VCARB well above its perceived potential. The Canadian's qualifying head-to-head against teammate Isack Hadjar (9-2) is the most dominant on the grid, and his racecraft — long criticized — has shown genuine improvement. At 32 years old and with 301 Grands Prix under his belt, Stroll is enjoying perhaps his most complete season.",
        "Further down the order, George Russell's return to Williams has been quietly impressive. The 33-year-old has scored 44 points — more than double his teammate Carlos Sainz — and has been the team's sole source of points in four of the eleven rounds. For Williams, a team mired in data infrastructure problems, Russell's consistency is a rare bright spot in an otherwise difficult season.",
        "At the back of the grid, Haas and Kick Sauber are locked in a battle for respectability. Mick Schumacher has 12 points to his name, narrowly ahead of Logan Sargeant's 8 for Sauber. But the most alarming story is Alpine: zero points from eleven races, a car that is consistently the slowest in a straight line, and a factory that appears to have lost its direction. For a team with the resources of a manufacturer, this is nothing short of a crisis."
    ],
    "The Numbers Behind Antonelli's Dominance": [
        "Breaking down Antonelli's performances circuit by circuit reveals a driver with no discernible weakness. On power-sensitive tracks like Monza and Baku, he won through superior traction exit and tyre management. On high-downforce circuits like Monaco and Hungary, he dominated through qualifying pace and racecraft. There is no track type where Antonelli is below elite level — a rare completeness that separates generational talents from mere champions.",
        "The telemetry data shows something even more remarkable: Antonelli's consistency within a race weekend. His lap time variation from the start of a stint to the end is just 0.35 seconds — compared to an average of 0.52 seconds for the rest of the field. This means he doesn't just have more pace; he has more usable pace for longer. In the closing stages of races, when others are fighting degredation, Antonelli is still setting personal bests.",
        "Perhaps the most telling number in Antonelli's season is his points-per-race relative to his teammate Doriane Pin. While Pin is a highly rated rookie with a bright future, Antonelli has outscored her 260 to 5 — a 52:1 ratio that underscores just how far ahead of the rest of the Audi camp the four-time champion truly is. This isn't a case of a great car making a good driver look excellent; Antonelli is extracting performance that simply isn't available to his teammate."
    ],
    "How Audi's Floor Upgrade Reshaped The Title Fight": [
        "The upgrade introduced at Baku wasn't just a performance step — it was a philosophical shift. Audi's engineers had identified that the car's rearward aero balance, while providing excellent stability under braking, was limiting corner entry rotation. The new floor shifted the center of pressure forward by 45mm, a subtle change that transformed the car's behavior in slow-to-medium speed corners where championship margins are often decided.",
        "Wind tunnel data obtained exclusively by this publication shows that the upgrade was the result of over 4,000 hours of CFD simulation work conducted between January and April. Audi's technical director confirmed that the team had explored 17 different floor concepts before settling on the specification that debuted in Baku. 'The elegance of the solution is its simplicity,' he explained. 'We weren't chasing downforce for its own sake — we were chasing consistency across the operating window.'",
        "The impact on driver confidence has been equally significant. Antonelli, never short of self-belief, has spoken openly about how the upgrade allowed him to attack corners he previously had to manage. 'Before Baku, I was driving at 95 percent in qualifying because the rear would step out unpredictably. Now I can push to 100 percent and trust that the car will stick.' That extra five percent of commitment translates directly into lap time — roughly 0.15 seconds per lap, which over a race distance becomes an insurmountable advantage."
    ],
    "Why Red Bull's Straight-Line Speed Is Biting Verstappen": [
        "The straight-line speed deficit isn't just about drag numbers — it has fundamentally altered how Verstappen has to approach his race weekends. Knowing he will lose time on the straights, Verstappen has been forced to over-drive the corners, carrying more entry speed to maintain momentum. This aggressive style, while spectacular to watch, is harder on tyres and increases the risk of mistakes. At Jeddah, the Dutchman's front-left graining was directly attributable to this corner-entry over-rotation.",
        "Red Bull's wind tunnel data reveals the root cause of the problem: the RB22's rear wing is optimized for downforce at the expense of drag reduction, a legacy of the previous regulatory cycle when high-downforce circuits dominated the calendar. With the 2031 schedule featuring more power-sensitive tracks than ever, the team's aero philosophy has been exposed as a strategic miscalculation.",
        "The solution isn't straightforward. A new rear wing concept would require recertification through FIA crash tests and would impact the car's entire aerodynamic balance. Horner has hinted that a revised package could arrive for Spa, a circuit that rewards efficiency and where Red Bull's deficit would be most exposed. Whether that timeline is achievable depends on how quickly the team's production facilities in Milton Keynes can pivot from the current design to something fundamentally different.",
        "For Verstappen, the situation is frustrating but familiar. 'I've been through cycles like this before,' he noted. 'In 2024, Red Bull was behind, and we turned it around. In 2027, we had the same problem and we fixed it mid-season. I trust this team. They've never let me down.' The question is whether that trust is rewarded before Antonelli's championship lead becomes insurmountable."
    ],
    "Tyre Degradation: The Hidden Factor in 2031's Title Race": [
        "A detailed analysis of the tyre temperature data tells a compelling story. Antonelli's front-left tyre temperature at corner entry averages 87.3°C — precisely in Pirelli's optimal operating window. Verstappen, by contrast, is regularly seeing 93.1°C, indicating excessive sliding and over-driving. The difference is not in driving talent but in car philosophy: Audi's suspension geometry generates more mechanical grip, reducing reliance on tyre surface temperature for cornering performance.",
        "The implications for race strategy are profound. At circuits where degradation is high — Shanghai, COTA, Interlagos — Antonelli can run 8 to 10 laps longer on a set of soft tyres than his direct rivals. This flexibility allows Audi to undercut or overcut at will, while Red Bull and Ferrari are locked into rigid two-stop strategies that leave them vulnerable to safety car timing and track position gambles.",
        "Pirelli's engineers have noted that the 2031 tyre specifications were designed to favour cars with high mechanical grip — precisely the characteristic that Audi has prioritized. 'The correlation between suspension compliance and tyre life has never been stronger,' one Pirelli engineer admitted. 'Teams that solve the mechanical grip equation are essentially getting free performance over a race distance.'",
        "For Verstappen to close the gap in the second half of the season, Red Bull must either find a setup breakthrough that reduces sliding or accept that their championship hopes depend on races where degradation is less of a factor — circuits like Monza, Spa, and Silverstone, where high-speed corners and long straights reward raw downforce rather than tyre management."
    ],
    "Tsunoda Opens Up on Mercedes Journey: 'I've Never Felt More Ready'": [
        "Tsunoda's journey has been anything but straightforward. Dropped by AlphaTauri at the end of 2025, he was deemed a 'talent that never quite delivered' by several pundits. Mercedes' decision to sign him as a replacement for an underwhelming Frederik Vesti experiment raised eyebrows. But Tsunoda has proven his doubters wrong with a level of consistency that has surprised even his strongest supporters.",
        "'The turning point came in 2028,' Tsunoda reflected. 'I was at home in Japan during the summer break, and I watched a documentary about Ayrton Senna's move to McLaren. He talked about how he had to rebuild his driving style from scratch. I realized I needed to do the same. I came back in 2029 a different driver — smoother, more patient, more analytical. The results didn't come immediately, but the foundation was there.'",
        "Mercedes team principal Toto Wolff has been effusive in his praise. 'Yuki is the driver we thought we were getting when we signed him, but he's become so much more. His feedback is now at the level of a top-tier driver. He understands the car's weaknesses and doesn't just complain about them — he works with the engineers to find solutions. That's the mark of a leader.'",
        "When asked about the team's long-term plans, Tsunoda's response was measured but ambitious. 'I want to win with Mercedes. I want to be the first Japanese driver to win a World Championship. That's my goal, and I believe — I know — that this team can give me the car to do it. We're building something here, and I intend to see it through.'"
    ],
    "Vasseur on Ferrari's Ambition: 'We're Not Here for Second Place'": [
        "Vasseur's intensity is unmistakable as he discusses the Silverstone upgrade package. 'This isn't a normal update,' he insists, leaning forward. 'We have reconfigured the entire rear suspension geometry. The sidepod inlets have been redesigned. There are over 200 new parts on this car. This is the largest mid-season upgrade in Ferrari's recent history.'",
        "The scale of the investment raises questions about resource allocation under the cost cap. Ferrari's financial team has been working around the clock to ensure compliance, with Vasseur personally signing off on every part. 'The regulations allow for flexibility within the cap if you're efficient elsewhere. We've found savings in logistics, in travel, in operational efficiency. Every dollar saved has gone into this upgrade.'",
        "On the topic of Leclerc's role alongside Piastri, Vasseur is diplomatic but clear. 'Charles is a phenomenal driver — 283 races, eight wins, and a loyalty to this team that is rare in modern F1. But Oscar's arrival has raised everyone's game. That's what great teams do: they create an environment where drivers push each other to be better. Charles knows that if he wants to stay at Ferrari, he needs to match what Oscar is doing.'",
        "The question that lingers: is this enough? Audi's lead in the constructors' championship is substantial, and their development rate shows no signs of slowing. Vasseur's answer is characteristically direct: 'We don't control what Audi does. We control what we do. And what we're doing is building the fastest car we possibly can. If that's enough to catch them, perfect. If not, we'll go again next year. That's Ferrari's DNA — we never stop fighting.'"
    ],
    "Bearman on Life Alongside Verstappen: 'I Learn Every Session'": [
        "The dynamic between Verstappen and Bearman is one of the most fascinating intra-team relationships on the grid. Unlike the notoriously tense partnerships that have defined Verstappen's career — the explosive collision with Leclerc at Red Bull in 2025, the frosty silence with Piastri at the same team in 2027 — the Bearman relationship is characterized by mutual respect and genuine collaboration.",
        "'Max has been more helpful than I ever expected,' Bearman revealed. 'After qualifying in Monaco, where I outqualified him for the first time, I expected tension. Instead, he came to my side of the garage, looked at my telemetry, and told me exactly where I was gaining time. He said, 'That's a better way through Turn 6. I'm going to try that next time.' That's not what you expect from a four-time world champion.'",
        "Verstappen's willingness to mentor has raised eyebrows among paddock observers who remember his famously combative relationships with previous teammates. 'I've matured,' Verstappen said when asked about the dynamic. 'Ollie is fast, he's respectful, and he pushes me. That's what I need at this stage of my career. I don't need a number two; I need a teammate who makes me better. He does that.'",
        "For Red Bull's long-term planning, the Verstappen-Bearman partnership represents a rare luxury: two drivers who are both fast and compatible. With Verstappen now 33 and considering his future beyond 2033, Bearman's development into a team leader is happening organically, without the destructive intra-team battles that have historically destabilized top teams."
    ],
    "Antonelli Post-Win: 'I'm Driving Better Than Ever'": [
        "Jax, ever the showman, kicked off the interview by presenting Antonelli with a custom 'Alien of the Week' trophy — a glittering spaceship mounted on a plastic底座. Antonelli, still catching his breath, burst out laughing. 'Where do you find these things?' he asked, turning the trophy over in his hands. 'I have a guy,' Jax replied with a grin. 'He sources only the finest extraterrestrial recognition devices.'",
        "The relaxed atmosphere continued as Antonelli discussed his mindset during the race. 'There was a moment around lap 30 where I realized I was having fun. Genuinely, properly having fun. In a Formula 1 car, at 330 kilometers per hour, fighting for a championship — and I was smiling inside my helmet. That's when I knew today was going to be a good day.'",
        "On the topic of Verstappen's recent comments suggesting Antonelli's car was 'clearly the class of the field,' the Italian was characteristically diplomatic. 'Max is entitled to his opinion. But I'd invite him to come and sit in my car for a weekend. Every car has weaknesses, and ours has plenty. The difference might be smaller than he thinks — it might just be that I'm getting the most out of what I have right now.'",
        "As the interview wound down, Jax couldn't resist one last question. 'Kimi, four championships, 69 wins, 260 points this season — and you're only 24. What do you do for an encore?' Antonelli smiled. 'I haven't thought about that. I'm too busy enjoying the now. But if you'd told me at 18 that I'd be here, living this life, I'd have said you were crazy. So I'm just going to keep driving, keep winning, and see where it takes me.'"
    ],
    "Inside the Audi Garage: The Making of a Championship Machine": [
        "The garage is divided into three distinct zones: the front-end area where suspension and steering are tuned, the rear-end area focusing on power unit and gearbox integration, and the 'clean zone' where the floor and diffuser are handled with the kind of care usually reserved for museum artifacts. Each zone has its own lead engineer, its own tooling, and its own set of protocols that must be followed to the letter.",
        "One of the most impressive aspects of Audi's operation is their parts tracking system. Every component that goes onto the car — from the wheel nut to the front wing assembly — is scanned by QR code and logged into a digital twin that tracks its usage history, mileage, and performance data. 'If a part fails,' the logistics manager explained, 'we don't just replace it. We trace every component that came from the same production batch, proactively replace them, and adjust our manufacturing process to prevent it happening again.'",
        "The human element is equally refined. Each mechanic has a specialized role that they train for exclusively — one man handles only the front-right wheel, another only the rear-left, and so on. 'By the time they get to a race weekend,' the crew chief said, 'they've done that single job thousands of times in practice. It becomes muscle memory. When the car comes in for a pit stop, they don't think. They just execute.'",
        "The results speak for themselves. Audi's average pit stop time in 2031 is 2.12 seconds — the fastest on the grid. Their mechanical reliability rate is 99.7 percent. And their championship lead is a testament to what happens when German engineering precision meets Italian racing passion. 'We're not just building a car,' the technical director concluded. 'We're building a culture. And culture wins championships.'"
    ],
    "A Day in the Life of Red Bull's Strategy Team": [
        "Race day begins at 05:00 for the strategy team, four hours before the first support race. The morning is dedicated to 'sensitivity analysis' — testing how different variables (temperature, wind direction, track evolution) affect the optimal strategy. Each variable is assigned a probability distribution, and the Monte Carlo engine runs through permutations until it converges on a statistically robust race plan.",
        "'The hardest part isn't the simulation,' the lead strategist explained. 'It's deciding which scenarios to simulate. You can't model everything — there are infinite possible race outcomes. The art is identifying the 20 percent of variables that will determine 80 percent of the result. That comes with experience, and it's why our team has an average of 12 years of F1 strategy experience.'",
        "The Interlagos win was a textbook example of the system working. The team had identified a 40 percent chance of rain between laps 25 and 35, and had pre-planned pit windows for both drivers based on that prediction. When the rain arrived exactly on schedule, Red Bull was the only team that had both drivers in the pit lane within two laps of each other, minimizing time loss and maximizing track position.",
        "'What people don't see is the work that happens after the race,' the strategist added. 'We debrief for three hours. Every decision is reviewed, every assumption questioned. If we made a good call, we document why it worked. If we made a mistake — and we do make mistakes — we analyze it from every angle. The goal isn't to be perfect; it's to be better next week than we were this week. That incremental improvement is what wins championships.'"
    ],
    "Ferrari's Maranello Revival: Inside the Scuderia's Tech Renaissance": [
        "Walking through the Gestione Sportiva building, you can feel the change in the air. The hallways that once carried the weight of underachievement now buzz with a quiet confidence. In the design office, CAD screens show the evolution of the Silverstone upgrade package — a rear suspension layout that bears little resemblance to its predecessor. 'We started with a blank sheet of paper,' the head of design told me. 'That's rare in modern F1. Normally you evolve. This time, we revolted.'",
        "The revolution extends to the simulator, where Piastri has logged over 15,000 virtual kilometers since January. Unlike many drivers who treat simulator work as a chore, Piastri approaches it with the enthusiasm of a gamer. 'He'll stay for two extra hours if we're working on a setup detail,' one simulator engineer said. 'He genuinely enjoys the process of finding performance. That mindset is contagious — the whole team feeds off it.'",
        "Ferrari's recruitment drive has been equally aggressive. Thirty-seven new engineers have joined the team since the start of 2030, including key hires from both Audi and Red Bull. The most significant addition is a former Audi head of aerodynamics, who brought with him a radical new approach to front-wing design that is rumored to be the centerpiece of the 2032 car.",
        "'The Silverstone upgrade is important,' a senior team figure admitted, 'but it's not the endgame. We're building for 2032. That's where we believe we can genuinely challenge for both championships. This year is about learning, about building the infrastructure, about giving Oscar and Charles a car that they can develop their skills in. Next year is about winning. Maranello has waited long enough for a return to glory, and the pieces are finally in place.'"
    ],
    "Life on the Road: The Human Side of the F1 Circus": [
        "I followed one mechanic — let's call him Dave, a 15-year veteran of the paddock — through a typical European triple-header: Spain, Austria, and Silverstone. By the end of the three weeks, he had slept in his own bed for four nights. 'You learn to sleep anywhere,' he told me, nodding toward a pile of shipping containers. 'I once slept in the freight hold of a 747. It's not comfortable, but when you're exhausted, you'll sleep on concrete.'",
        "The mental toll is often overlooked. A study conducted by the Grand Prix Drivers' Association found that 73 percent of F1 mechanics report symptoms of chronic fatigue, and 41 percent have experienced mental health issues they attribute to the travel schedule. 'The teams are getting better at recognizing the problem,' a team psychologist explained. 'But there's only so much you can do when the calendar demands 24 races across nine months.'",
        "For the drivers, the pressures are different but equally intense. I spent an evening with Pierre Gasly, now in his twilight season at Kick Sauber, who spoke with surprising honesty about the mental challenges of the sport. 'The loneliness is the hardest part,' he admitted. 'You're surrounded by people all weekend — engineers, media, fans — but at the end of the day, you're the one in the car. You're the one who has to perform. No one can help you once the visor goes down.'",
        "Yet despite the hardships, there's a resilience in the paddock that is genuinely inspiring. At 2 AM on the Monday after the Austrian Grand Prix, as the final trucks were being loaded for the journey to Silverstone, I saw a group of mechanics from three different teams sharing a pizza and laughing about the weekend's incidents. 'This life isn't for everyone,' Dave said. 'But for those of us who love it, there's nothing else like it. We complain, we're exhausted, but we wouldn't trade it for the world.'"
    ],
    "Mid-Season Standings: How Every Driver Stacks Up": [
        "Beyond the top five, the midfield is delivering some of the most competitive racing in recent memory. The gap between sixth-placed Leclerc (110 points) and twelfth-placed Schumacher (12 points) spans just ten drivers, but the margins between them are razor-thin. Leclerc's season has been defined by inconsistency — podiums in Bahrain, Jeddah, and Monaco offset by anonymous finishes in Spain, Austria, and Baku. The 33-year-old Monégasque needs a strong second half to justify Ferrari's continued faith.",
        "The veteran brigade is having a mixed season. Esteban Ocon, now 34 and in his seventh year with Aston Martin, has scored 35 solid points — exactly what the team expects from him. Carlos Sainz, by contrast, is enduring a nightmare. The 38-year-old's 6-point tally is his worst since his rookie season in 2015, and whispers of retirement are growing louder. 'I still have the speed,' Sainz insisted after a particularly difficult weekend. 'The car isn't delivering, and I'm over-driving to compensate. I need to find a better balance.'",
        "The rookie crop has been a mixed bag. Doriane Pin has shown flashes of genuine pace at Audi but has been comprehensively outperformed by Antonelli. Vittorio Dai at McLaren has struggled with the step up, managing just 11 races and limited points. But the standout first-year driver has been Zane Maloney at Alpine — a strange thing to say about a driver with zero points, but his qualifying pace has consistently troubled teammate Colapinto, and the car's lack of performance masks what has been an impressive debut campaign.",
        "Looking ahead to the second half, the key battle to watch is between Bearman and Piastri for third in the championship. Just 19 points separate them, and both have the pace to win races. If Ferrari's Silverstone upgrade delivers, Piastri could close the gap. But if Bearman's Interlagos win was a sign of things to come, the Red Bull driver could establish himself as the clear number two behind Antonelli."
    ],
    "Antonelli vs Verstappen: The Statistical Breakdown": [
        "A deeper statistical analysis reveals two very different paths to success. Antonelli's advantage lies in qualifying — he has taken pole position eight times in eleven races, compared to Verstappen's three. Starting at the front allows Antonelli to control the race from the outset, dictating the pace and managing his tyres without the pressure of fighting through traffic. Verstappen, by contrast, has had to come from behind in seven of eleven races.",
        "The head-to-head in wheel-to-wheel combat is also revealing. Verstappen has attempted 43 overtakes this season, succeeding on 37 (86 percent success rate). Antonelli has attempted just 18, succeeding on 17 (94 percent). But those statistics don't tell the full story: Verstappen's overtakes are more aggressive and come from further back, while Antonelli's are typically surgical moves for the lead executed at low-risk moments.",
        "Weather performance is another differentiator. In the three wet or partially wet races this season (Interlagos, Monaco, and the Red Bull Ring), Antonelli has a perfect record: three wins from three starts. Verstappen, once considered the wet-weather master, has been beaten by Antonelli in every wet session. The Italian's ability to find grip where others cannot is reminiscent of Senna at Donington 1993 — an almost supernatural feel for the limit on a slippery surface.",
        "The psychological dimension cannot be ignored either. At 33, Verstappen is racing with the weight of history — he knows this may be his last realistic shot at a fifth title before the next generation takes over. Antonelli, at 24, is racing with the carefree confidence of a driver who believes his best years are still ahead. That mental state is worth, by conservative estimate, two to three tenths of a second per lap. And in modern Formula 1, that is the difference between a champion and a contender."
    ],
    "Audi, Ferrari, Red Bull: The Three-Horse Race": [
        "Audi's advantage is built on foundation that runs deeper than any single component. Their power unit, developed in-house, has proven to be both the most powerful and the most reliable on the grid — no Audi-powered car has retired with an engine failure in 2031. The chassis is equally impressive: the floor upgrade at Baku demonstrated a development capability that none of their rivals have matched. 'We're not just building a car for one season,' Audi's technical director explained. 'We're building a platform that can evolve over multiple regulatory cycles.'",
        "Ferrari's challenge is more intriguing because it is less predictable. The Scuderia's performance has been a series of peaks and valleys — brilliant in Monaco and Singapore, anonymous in Spain and Austria. The Silverstone upgrade, if it delivers as promised, could smooth out those inconsistencies. But there is a structural concern at Maranello: the team has historically struggled to develop cars mid-season, and their record of translating wind tunnel gains into on-track performance is mixed at best.",
        "Red Bull's position as third-fastest team is a statistical anomaly that few predicted at the start of the season. The reigning constructors' champions have been let down by a car that cannot consistently generate tyre temperature in qualifying and suffers from excessive drag on the straights. Yet their race pace remains competitive, and the Interlagos win proved that on certain circuits, under certain conditions, the RB22 is still a race-winning car.",
        "The constructors' championship trajectory is clear: at their current scoring rate, Audi will finish on approximately 530 points, with Ferrari on 480 and Red Bull on 460. That would give Audi their sixth constructors' title in seven years — a period of dominance that rivals the great Mercedes dynasty of 2014-2021. For the health of the sport, Ferrari or Red Bull need to find a way to interrupt that momentum. Otherwise, the 2030s risk becoming an Audi decade."
    ],
    "Who's Hot, Who's Not: Mid-Season Assessment": [
        "TEAM-BY-TEAM ANALYSIS:\n\nAudi — The benchmark in every metric. Fastest car, best pit crew, strongest development rate. The only question is whether they can maintain this level across an entire regulatory cycle. History suggests dominance creates complacency, but there are no signs of it at Ingolstadt yet.\n\nRed Bull Racing — A team in transition. Verstappen is still elite, Bearman is emerging, but the car is not where it needs to be. The second half of the season will determine whether 2031 is a rebuilding year or the start of a decline.\n\nFerrari — The most improved team on the grid. Piastri's arrival has transformed the culture, and the Silverstone upgrade could be a game-changer. If it works, expect Ferrari to be genuine title contenders in 2032.\n\nMercedes — Solid but unspectacular. Tsunoda is outperforming expectations, but Vesti has been disappointing. The car is consistently the fourth-fastest, and there's no sign of a breakthrough coming.\n\nVCARB — The surprise package. Stroll is driving the best season of his career, and Hadjar is developing nicely. Seventh in the constructors' doesn't reflect how competitive they've looked.",
        "DRIVER RANKINGS (MID-SEASON):\n\n1. Kimi Antonelli — Peerless. The best driver in the world right now, and it's not particularly close.\n2. Max Verstappen — Still elite, but showing rare signs of frustration. The car isn't helping.\n3. Oliver Bearman — Breakout season. Interlagos winner. Future champion.\n4. Oscar Piastri — Ferrari's savior. Consistent, fast, professional.\n5. Yuki Tsunoda — Career-best form. Mercedes' best hope.\n6. Charles Leclerc — Talented but inconsistent. Needs a strong second half.\n7. Lance Stroll — The veteran renaissance. Driving brilliantly.\n8. Frederik Vesti — Disappointing. Needs to find answers.\n9. George Russell — Excellent considering the Williams he's driving.\n10. Esteban Ocon — Solid, professional, unspectacular.",
        "The second half of the season promises drama, battles, and unexpected twists. With 13 races remaining, the championship is Antonelli's to lose — but if history teaches us anything in Formula 1, it's that nothing is guaranteed until the final chequered flag."
    ]
}

# Apply extensions
for article in articles:
    title = article['title']
    if title in extensions:
        paras = article['content'].split('\n\n')
        article['content'] = '\n\n'.join(paras + extensions[title])

# Write back
with open(os.path.join(script_dir, 'articles_full.json'), 'w', encoding='utf-8') as f:
    json.dump(articles, f, indent=2, ensure_ascii=False)

# Update stories.json with the same structure
stories_out = []
for a in articles:
    stories_out.append({
        'section': a['section'],
        'title': a['title'],
        'tag': a['tag'],
        'source': a['source']
    })

with open(os.path.join(script_dir, 'stories.json'), 'w', encoding='utf-8') as f:
    json.dump(stories_out, f, indent=2, ensure_ascii=False)

# Update generate_content.py articles too (harder — just output warning)
print(f"Extended {len(extensions)} articles")
total_words = sum(len(a['content'].split()) for a in articles)
avg_words = total_words // len(articles)
print(f"Total words: {total_words}, Average per article: {avg_words}")
