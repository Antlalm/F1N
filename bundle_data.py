#!/usr/bin/env python3
"""Bundle generated JSON into a data.js file for file:// loading in HTML"""
import json, os

script_dir = os.path.dirname(os.path.abspath(__file__))

articles = json.load(open(os.path.join(script_dir, 'articles_full.json'), encoding='utf-8'))
standings = json.load(open(os.path.join(script_dir, 'standings.json'), encoding='utf-8'))

# Build a data.js file
js_lines = [
    '// PADDOCK News — Auto-generated data bundle',
    '// Generated from save35.sav game data and reporter profiles',
    'const PADDOCK_DATA = {',
    f'  "articles": {json.dumps(articles, indent=2, ensure_ascii=False)},',
    f'  "standings": {json.dumps(standings, indent=2, ensure_ascii=False)}',
    '};',
    '',
    '// Also expose for import to match the story format',
    'const PADDOCK_STORIES = PADDOCK_DATA.articles.map(a => ({',
    '  section: a.section,',
    '  title: a.title,',
    '  tag: a.tag,',
    '  source: a.source',
    '}));',
    '',
    'const PADDOCK_DRIVERS = PADDOCK_DATA.standings.drivers;',
    'const PADDOCK_CONSTRUCTORS = PADDOCK_DATA.standings.constructors;',
]

with open(os.path.join(script_dir, 'data.js'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(js_lines))

print(f"data.js written — {len(articles)} articles, {len(standings['drivers'])} drivers, {len(standings['constructors'])} constructors")
