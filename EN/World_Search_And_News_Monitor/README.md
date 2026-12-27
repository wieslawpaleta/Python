# PulseWatch — World News & Search Monitor
<!-- Project title in English (عُنْوَانُ المَشْرُوعِ بِالإِنْجِلِيزِيَّةِ) -->

A modular Python CLI tool that fetches world news RSS feeds, deduplicates articles using SHA-256 fingerprints in SQLite, filters new headlines by keywords, and logs feed diagnostics.
<!-- Short summary explaining what the portfolio project does (مُلَخَّصٌ قَصِيرٌ يَشْرَحُ وَظِيفَةَ المَشْرُوعِ) -->

## Features
<!-- Section heading for key capabilities (عُنْوَانُ قِسْمِ المُمَيِّزَاتِ) -->

- **Multi-feed RSS monitoring:** Pulls headlines from multiple news feeds in one run.
<!-- Bullet explaining multi-source fetching (نُقْطَةٌ تَشْرَحُ الجَلْبَ مِنْ عِدَّةِ مَصَادِرَ) -->
- **Stateful change detection:** Stores seen items in `pulsewatch.db` (SQLite) using `INSERT OR IGNORE` so repeat runs only surface fresh news.
<!-- Bullet explaining SQLite deduplication (نُقْطَةٌ تَشْرَحُ مَنْعَ التِّكْرَارِ فِي SQLite) -->
- **Keyword filtering:** Repeatable `--keyword` flags for case-insensitive watchlist alerts.
<!-- Bullet explaining CLI keyword alerts (نُقْطَةٌ تَشْرَحُ تَصْفِيَةَ الكَلِمَاتِ المِفْتَاحِيَّةِ) -->
- **Resilient logging:** Catches timeouts, network drops, and malformed XML per feed without crashing the whole run.
<!-- Bullet explaining error isolation and logging (نُقْطَةٌ تَشْرُوعِ عَزْلِ الأَخْطَاءِ وَالسِّجِلَّاتِ) -->

## Project Structure
<!-- Section heading for file layout (عُنْوَانُ قِسْمِ هَيْكَلِ المِلَفَّاتِ) -->

- `monitor.py`: Downloads RSS XML with `urllib`, parses `<item>` nodes, and logs warnings on failures.
<!-- Explains monitor.py responsibility (يَشْرَحُ مَسْؤُولِيَّةَ مِلَفِّ monitor.py) -->
- `storage.py`: Initializes SQLite `seen_items`, computes SHA-256 fingerprints, and returns newly inserted headlines.
<!-- Explains storage.py responsibility (يَشْرَحُ مَسْؤُولِيَّةَ مِلَفِّ storage.py) -->
- `cli.py`: Parses CLI arguments (`--keyword`, `--limit`), coordinates `monitor.py` + `storage.py`, and prints diagnostics.
<!-- Explains cli.py responsibility (يَشْرَحُ مَسْؤُولِيَّةَ مِلَفِّ cli.py) -->

## Usage
<!-- Section heading for running commands (عُنْوَانُ قِسْمِ طَرِيقَةِ التَّشْغِيلِ) -->

```bash
python cli.py --limit 10
# Runs with default feeds and no keyword filter (يُشَغِّلُ المُرَاقِبَ بِالمَصَادِرِ الِافْتِرَاضِيَّةِ بِدُونِ تَصْفِيَةٍ)

python cli.py --limit 10 --keyword AI --keyword climate
# Alerts only on unseen headlines matching AI or climate (يُنَبِّهُ فَقَطْ لِلْعَنَاوِينِ الجَدِيدَةِ المُطَابِقَةِ لِـ AI أَوْ climate)
