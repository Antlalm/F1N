import json
a = json.load(open('articles_full.json', encoding='utf-8'))
print(f'{len(a)} articles')
# Check if any Montreal qualifying articles exist
for x in a:
    if 'Montreal' in x['title'] and 'Qualifying' in x.get('tag', ''):
        print(f'  {x["title"][:70]}')
    if 'Montreal' in x['title'] and 'qualifying' in x.get('section', ''):
        print(f'  {x["title"][:70]}')
