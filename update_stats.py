#!/usr/bin/env python3
"""Update driver career stats after a race weekend.
Usage:
  python update_stats.py          # Process all unprocessed rounds
  python update_stats.py 14       # Process round 14 specifically (for re-run)
"""
import json, os, sys

script_dir = os.path.dirname(os.path.abspath(__file__))
stats_path = os.path.join(script_dir, 'driver_stats.json')
results_path = os.path.join(script_dir, 'results.json')

stats = json.load(open(stats_path, encoding='utf-8'))
results = json.load(open(results_path, encoding='utf-8'))

# Track last processed round to avoid double-counting
last_done = stats.get('_meta', {}).get('lastProcessedRound', 0)

if len(sys.argv) > 1:
    rounds = [int(sys.argv[1])]
else:
    rounds = sorted([r['round'] for r in results if r['round'] > last_done])

if not rounds:
    print("No new rounds to process (last processed: round {})".format(last_done))
    sys.exit(0)

for rnd in rounds:
    entry = next((r for r in results if r['round'] == rnd), None)
    if not entry:
        print(f"Round {rnd} not found in results.json")
        continue

    grid = entry.get('startingGrid', [])
    race = entry.get('raceResults', [])
    sprint = entry.get('sprintResults', [])

    for g in grid:
        name = g['driver']
        if name in stats:
            stats[name]['races'] += 1

    if grid:
        pole_name = grid[0]['driver']
        if pole_name in stats:
            stats[pole_name]['poles'] += 1
            print(f"  Pole: {pole_name}")

    for r in race:
        name = r['driver']
        if r['pos'] == 1:
            if name in stats:
                stats[name]['wins'] += 1
                stats[name]['podiums'] += 1
                print(f"  Win:  {name}")
        elif r['pos'] == 2:
            if name in stats:
                stats[name]['podiums'] += 1
                print(f"  P2:   {name}")
        elif r['pos'] == 3:
            if name in stats:
                stats[name]['podiums'] += 1
                print(f"  P3:   {name}")

    for s in sprint:
        name = s['driver']
        if s['pos'] in (1, 2, 3):
            if name in stats:
                stats[name]['podiums'] += 1
                labels = {1: "Sprint Win", 2: "Sprint P2", 3: "Sprint P3"}
                print(f"  {labels[s['pos']]}: {name}")

    print(f"Round {rnd} processed.")

# Update meta tracking
if '_meta' not in stats:
    stats['_meta'] = {}
stats['_meta']['lastProcessedRound'] = max(rounds + [last_done])

json.dump(stats, open(stats_path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print(f"\nStats written to driver_stats.json (last processed: round {stats['_meta']['lastProcessedRound']})")
