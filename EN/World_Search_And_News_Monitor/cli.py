import argparse  # Built-in CLI parser for flags like --keyword and --limit (مُحَلِّلُ أَوَامِرَ مُدْمَجٌ لِقِرَاءَةِ خِيَارَاتٍ مِثْلَ --keyword وَ --limit)
import logging  # Built-in logging module for clean status/warning lines (وَحْدَةُ سِجِلَّاتٍ مُدْمَجَةٌ لِطِبَاعَةِ حَالَةٍ أَوْ تَحْذِيرٍ نَظِيفٍ)
from pathlib import Path  # Object-oriented file paths instead of raw strings (مَسَارَاتُ مِلَفَّاتٍ نَظِيفَةٌ بَدَلَ النُّصُوصِ الخَامِ)

from monitor import fetch_headlines  # Imports our safe RSS fetcher from monitor.py (تَسْتَوْرِدُ دَالَّةَ جَلْبِ العَنَاوِينِ الآمِنَةَ مِنْ monitor.py)
from storage import init_db, record_new_items  # Imports SQLite init and deduplicating insert from storage.py (تَسْتَوْرِدُ تَهْيِئَةَ SQLite وَحِفْظَ الجَدِيدِ مِنْ storage.py)

DEFAULT_FEEDS = [  # Default RSS sources monitored when no custom list is passed (المَصَادِرُ الِافْتِرَاضِيَّةُ لِلْأَخْبَارِ الَّتِي نُرَاقِبُهَا)
    "https://feeds.bbci.co.uk/news/world/rss.xml",  # BBC World News RSS URL (رَابِطُ تَغْذِيَةِ أَخْبَارِ BBC العَالَمِيَّةِ)
    "https://www.aljazeera.com/xml/rss/all.xml",  # Al Jazeera English RSS URL (رَابِطُ تَغْذِيَةِ الجَزِيرَةِ بِالإِنْجِلِيزِيَّةِ)
]  # Closes DEFAULT_FEEDS list (تُغْلِقُ قَائِمَةَ المَصَادِرِ الِافْتِرَاضِيَّةِ)

logger = logging.getLogger("pulsewatch")  # Gets the same named logger used in monitor.py (تَجْلِبُ قَنَاةَ السِّجِلَّاتِ نَفْسَهَا المُسْتَخْدَمَةَ فِي monitor.py)


def matches_keywords(title: str, keywords: list[str]) -> bool:  # Returns True if title matches any keyword (or all if empty) (تُرْجِعُ صَحِيحٌ إِذَا طَابَقَ العُنْوَانُ أَيَّ كَلِمَةٍ أَوْ إِذَا لَمْ تُوجَدْ كَلِمَاتٌ)
    if not keywords:  # Empty keyword list means no filter (قَائِمَةُ كَلِمَاتٍ فَارِغَةٌ تَعْنِي بِدُونِ تَصْفِيَةٍ)
        return True  # Allows every headline through (تَسْمَحُ بِمُرُورِ كُلِّ عُنْوَانٍ)
    lowered = title.lower()  # Lowercases headline once for case-insensitive matching (تُصَغِّرُ حُرُوفَ العُنْوَانِ لِمُطَابَقَةٍ لَا تَهْتَمُّ بِحَالَةِ الحَرْفِ)
    return any(kw.lower() in lowered for kw in keywords)  # True if at least one keyword appears in title (صَحِيحٌ إِذَا ظَهَرَتْ كَلِمَةٌ وَاحِدَةٌ عَلَى الأَقَلِّ)


def parse_args() -> argparse.Namespace:  # Parses --keyword and --limit from the command line (تَقْرَأُ خِيَارَاتِ --keyword وَ --limit مِنَ الطَّرَفِيَّةِ)
    parser = argparse.ArgumentParser(description="PulseWatch World News Monitor")  # Creates parser with help text (تُنْشِئُ مُحَلِّلَ الأَوَامِرِ مَعَ وَصْفٍ)
    parser.add_argument(  # Registers repeatable --keyword option (تُسَجِّلُ خِيَارَ --keyword القَابِلَ لِلتِّكْرَارِ)
        "--keyword",  # Flag name (اسْمُ الخِيَارِ)
        action="append",  # Collects multiple --keyword values into a list (تَجْمَعُ عِدَّةَ قِيَمٍ فِي قَائِمَةٍ)
        default=[],  # Defaults to empty list (الِافْتِرَاضِيُّ قَائِمَةٌ فَارِغَةٌ)
        help="Alert only when a new headline contains this word",  # Help text for --help (نَصُّ مُسَاعَدَةٍ)
    )  # Closes add_argument for --keyword (تُغْلِقُ إِضَافَةَ --keyword)
    parser.add_argument(  # Registers --limit option (تُسَجِّلُ خِيَارَ --limit)
        "--limit",  # Flag name (اسْمُ الخِيَارِ)
        type=int,  # Converts string argument to int (تُحَوِّلُ القِيمَةَ إِلَى عَدَدٍ صَحِيحٍ)
        default=10,  # Default items per feed (الِافْتِرَاضِيُّ 10 عَنَاوِينَ لِكُلِّ مَصْدَرٍ)
        help="Max headlines to check per feed",  # Help text for --limit (نَصُّ مُسَاعَدَةٍ)
    )  # Closes add_argument for --limit (تُغْلِقُ إِضَافَةَ --limit)
    return parser.parse_args()  # Returns parsed Namespace object (تُرْجِعُ كَائِنَ الخِيَارَاتِ المَقْرُوءَةِ)


def main() -> None:  # Runs the full fetch -> store -> filter -> report pipeline (تُشَغِّلُ مَسَارَ الجَلْبِ ثُمَّ الحِفْظِ ثُمَّ التَّصْفِيَةِ ثُمَّ العَرْضِ)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")  # Turns on INFO/WARNING logs in console (تُفَعِّلُ سِجِلَّاتِ INFO وَ WARNING فِي الشَّاشَةِ)
    args = parse_args()  # Reads CLI flags (تَقْرَأُ خِيَارَاتِ سَطْرِ الأَوَامِرِ)
    conn = init_db(Path("pulsewatch.db"))  # Opens or creates SQLite DB (تَفْتَحُ أَوْ تُنْشِئُ قَاعِدَةَ SQLite)

    fetched_count = 0  # Tracks total headlines pulled across all feeds (تَحْسُبُ إِجْمَالِيَ العَنَاوِينِ المَجْلُوبَةِ مِنْ كُلِّ المَصَادِرِ)
    all_new: list[tuple[str, str]] = []  # Collects unseen headlines from all feeds (تَجْمَعُ العَنَاوِينَ الجَدِيدَةَ غَيْرَ المَرْئِيَّةِ)

    try:  # Ensures DB closes even if a loop fails (تَضْمَنُ إِغْلَاقَ القَاعِدَةِ حَتَّى لَوْ حَدَثَ خَطَأٌ)
        for url in DEFAULT_FEEDS:  # Iterates through each configured RSS feed (تَدُورُ عَلَى كُلِّ مَصْدَرِ RSS)
            fetched = fetch_headlines(url, limit=args.limit)  # Downloads headlines safely (تَجْلِبُ العَنَاوِينَ بِأَمَانٍ)
            fetched_count += len(fetched)  # Adds this feed's item count to running total (تُضِيفُ عَدَدَ عَنَاصِرِ هَذَا المَصْدَرِ إِلَى الإِجْمَالِيِّ)
            fresh = record_new_items(conn, fetched)  # Inserts only unseen items into SQLite (تُدْخِلُ الجَدِيدَ فَقَطْ فِي SQLite)
            all_new.extend(fresh)  # Appends this feed's new items to all_new (تُضِيفُ جَدِيدَ هَذَا المَصْدَرِ إِلَى all_new)
    finally:  # Always runs at exit (يُنَفَّذُ دَائِمًا عِنْدَ النِّهَايَةِ)
        conn.close()  # Closes DB connection cleanly (تُغْلِقُ اتِّصَالَ قَاعِدَةِ البَيَانَاتِ)

    new_count = len(all_new)  # Counts how many items were brand-new before keyword filtering (تَحْسُبُ عَدَدَ الجَدِيدِ قَبْلَ تَصْفِيَةِ الكَلِمَاتِ)
    logger.info("Fetched %d headline(s); %d new before keyword filter.", fetched_count, new_count)  # Prints diagnostics before filtering (تَطْبَعُ تَشْخِيصَ العَدَدِ قَبْلَ التَّصْفِيَةِ)

    matched = [  # Filters all_new down to headlines matching --keyword flags (تُصَفِّي all_new لِإِبْقَاءِ المُطَابِقِ لِلْكَلِمَاتِ فَقَطْ)
        (title, link)  # Keeps (title, link) tuple (تُبْقِي زَوْجَ العُنْوَانِ وَالرَّابِطِ)
        for title, link in all_new  # Loops over unseen headlines (تَدُورُ عَلَى العَنَاوِينِ الجَدِيدَةِ)
        if matches_keywords(title, args.keyword)  # Applies keyword check (تُطَبِّقُ فَحْصَ الكَلِمَاتِ)
    ]  # Closes matched list (تُغْلِقُ قَائِمَةَ المُطَابِقَاتِ)

    if not matched:  # True when zero new items survived filtering (صَحِيحٌ عِنْدَمَا لَا يَتَبَقَّى أَيُّ عُنْوَانٍ بَعْدَ التَّصْفِيَةِ)
        print("No new matching headlines.")  # Prints final status line (تَطْبَعُ رِسَالَةَ النِّهَايَةِ)
        return  # Exits main() early (تَخْرُجُ مِنَ الدَّالَّةِ مُبَكِّرًا)

    print(f"Found {len(matched)} new matching headline(s):")  # Prints match count (تَطْبَعُ عَدَدَ المُطَابِقَاتِ)
    for idx, (title, link) in enumerate(matched, start=1):  # Numbers alerts starting from 1 (تُرَقِّمُ التَّنْبِيهَاتِ بَدْءًا مِنْ 1)
        print(f"  {idx}. {title}\n     {link}")  # Prints title and URL (تَطْبَعُ العُنْوَانَ وَالرَّابِطَ)


if __name__ == "__main__":  # Executes main() only when run directly (تُشَغِّلُ main() فَقَطْ عِنْدَ التَّشْغِيلِ المُبَاشِرِ)
    main()  # Starts CLI (تَبْدَأُ تَشْغِيلَ الأَدَاةِ)
