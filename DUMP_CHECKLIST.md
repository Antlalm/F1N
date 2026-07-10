# Dump Processing Checklist

## Before running anything
- [ ] Drop dump `.txt` into `Update dump/` (only one dump at a time)
- [ ] Verify `round_num` in `generate_from_dump.py` line 37 matches the actual round number
- [ ] Open `generate_from_dump.py` and **write article content** for the new dump (race or qualifying)
- [ ] **Word count: 500–800 words per article** — never below 500; occasional breaches above 800 allowed. Run a quick word count check before committing
- [ ] **Cross-check article stats:** open `results.json` / `driver_stats.json` / `Context.txt` — confirm every number in the article (pole count, win count, points, gaps) is accurate
  - E.g., "first career pole" is wrong if driver already has poles; "82 wins" may be stale
- [ ] If race win: note milestone (70th, 50th, first, etc.) and weave into the narrative where it fits
- [ ] Verify article doesn't reference the wrong circuit or previous round's content
- [ ] Check article content mentions the correct team principal for Audi (Antonio Almeida), not old name

## Run pipeline
- [ ] **Run `python generate_from_dump.py`** — this does all of the following automatically:
  1. Parses dump → generates 5 articles
  2. Appends to `articles_full.json` (dedup by title — if titles match, they're skipped)
  3. Generates 4–7 media comments → merges into `meta.json`
   4. Updates `standings.json` (driver + constructor points parsed from dump — only if dump contains "DRIVER STANDINGS - After" section)
  5. Updates `meta.json` (headline, race number)
  6. Updates `stories.json`
  7. Runs `cleanup_images.py` → redistributes images across all 89 articles
  8. Runs `rebundle.py` → writes final `data.js`
  9. Clears dump folder

## After pipeline (verify)
- [ ] **Confirm the output:** `data.js rebuilt: N articles` — count should be previous + 5
- [ ] **Append race result to `results.json`** (if race dump) — parse starting grid + race results from dump, add round entry
- [ ] **Update driver stats:** run `python update_stats.py` — auto-detects unprocessed rounds from `results.json`, increments wins/poles/podiums/races
- [ ] **Verify stats:** check that Antonelli wins, Tsunoda poles, Verstappen podiums, etc. incremented correctly
- [ ] **Rebundle with final stats:** run `python rebundle.py` — this picks up updated `driver_stats.json` and `results.json` (no arg needed)
- [ ] **Refresh browser** and check:
  - Featured card shows the new race/qualifying report
  - Section tab shows 5 stories (new ones in correct section)
  - Archive shows newest articles at top
  - Standings tab has correct points after the round
  - Records tab driver leaderboard reflects updated stats
- [ ] **Update `Context.txt`:** run `python update_context.py` to sync driver race/wins/podiums/poles counts from `driver_stats.json`

## One-time / occasional
- [ ] **Milestones in live articles:** if a milestone (70th win, 200th race, etc.) is referenced in article content, verify it in BOTH `generate_from_dump.py` template AND already-published `articles_full.json`
- [ ] **Champion history:** after a season ends, update `champData` array in `index.html` Records tab (~line 1485) with the new year's driver + constructor
- [ ] **New constructors / driver transfers:** update team keywords in `image_helper.py` if a driver changes teams mid-season
- [ ] **Historical notes:** update `history_notes.txt` with significant season developments
