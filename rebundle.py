#!/usr/bin/env python3
"""Rebundle data.js from final articles_full.json, standings.json, driver_stats.json"""
import json, os

script_dir = os.path.dirname(os.path.abspath(__file__))
articles = json.load(open(os.path.join(script_dir, 'articles_full.json'), encoding='utf-8'))
standings = json.load(open(os.path.join(script_dir, 'standings.json'), encoding='utf-8'))
results = json.load(open(os.path.join(script_dir, 'results.json'), encoding='utf-8'))
driver_stats_raw = json.load(open(os.path.join(script_dir, 'driver_stats.json'), encoding='utf-8'))
driver_stats = {k: v for k, v in driver_stats_raw.items() if not k.startswith('_')}

# Read optional meta (headline, race)
meta = {"headline": "Everything Off Track", "race": 12}
meta_path = os.path.join(script_dir, 'meta.json')
if os.path.exists(meta_path):
    meta.update(json.load(open(meta_path, encoding='utf-8')))

# Read media comments from meta (fallback to empty array)
media_comments = meta.get("mediaComments", [])
pinned_comment_ids = meta.get("pinnedCommentIds", [])

js_lines = [
    '// PADDOCK News - Auto-generated data bundle from save35.sav + reporter profiles',
    'const PADDOCK_DATA = {',
    f'  "headline": {json.dumps(meta["headline"], ensure_ascii=False)},',
    f'  "race": {meta["race"]},',
    f'  "mediaComments": {json.dumps(media_comments, indent=2, ensure_ascii=False)},',
    f'  "pinnedCommentIds": {json.dumps(pinned_comment_ids)},',
    f'  "articles": {json.dumps(articles, indent=2, ensure_ascii=False)},',
    f'  "standings": {json.dumps(standings, indent=2, ensure_ascii=False)},',
    f'  "results": {json.dumps(results, indent=2, ensure_ascii=False)},',
  f'  "driverStats": {json.dumps(driver_stats, indent=2, ensure_ascii=False)}',
    '};',
    '',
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

total_words = sum(len(a['content'].split()) for a in articles)
print(f"data.js rebuilt: {len(articles)} articles, {len(standings['drivers'])} drivers, {len(standings['constructors'])} constructors")
print(f"Total words: {total_words}, Avg: {total_words // len(articles)}")
