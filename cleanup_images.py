#!/usr/bin/env python3
"""Reassign images — pick correct folder, randomize variant."""
import json
from collections import Counter
from image_helper import choose_image, reset_used_images

reset_used_images()
path = "articles_full.json"
articles = json.load(open(path, encoding='utf-8'))

for a in articles:
    new_img = choose_image(a)
    if new_img:
        a["image"] = new_img

with open(path, 'w', encoding='utf-8') as f:
    json.dump(articles, f, indent=2, ensure_ascii=False)

final = Counter(a["image"] for a in articles)
print(f"{len(articles)} articles, {len(final)} unique images")
for img, c in final.most_common(3):
    print(f"  {c:2d}x  {img.split('/')[-1]}")
