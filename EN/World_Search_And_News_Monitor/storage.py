import hashlib  # Built-in hashing tools; turns text into a fixed fingerprint (أَدَوَاتُ تَشْفِيرٍ مُدْمَجَةٌ؛ تُحَوِّلُ النَّصَّ إِلَى بَصْمَةٍ ثَابِتَةٍ)
import sqlite3  # Built-in local database engine that stores tables in one file (مُحَرِّكُ قَاعِدَةِ بَيَانَاتٍ مَحَلِّيَّةٍ يَحْفَظُ الجَدَاوِلَ فِي مِلَفٍّ وَاحِدٍ)
from datetime import datetime, timezone  # Tools to grab the current UTC timestamp (أَدَوَاتٌ لِجَلْبِ التَّوْقِيتِ العَالَمِيِّ الحَالِيِّ)
from pathlib import Path  # Clean object-oriented file paths instead of raw strings (مَسَارَاتُ مِلَفَّاتٍ نَظِيفَةٌ بَدَلَ النُّصُوصِ الخَامِ)

from monitor import fetch_headlines  # Imports only fetch_headlines; storage.py no longer needs FEED_URL (تَسْتَوْرِدُ دَالَّةَ الجَلْبِ فَقَطْ؛ لِأَنَّ storage.py لَمْ يَعُدْ يَحْتَاجُ إِلَى FEED_URL)


def make_fingerprint(title: str, link: str) -> str:  # Defines a helper that builds a unique ID for each article (تُعَرِّفُ دَالَّةً مُسَاعِدَةً تَبْنِي مُعَرِّفًا فَرِيدًا لِكُلِّ مَقَالٍ)
    normalized = f"{title.strip().lower()}|{link.strip()}"  # Lowercases/trims title and joins with link so tiny casing edits don't duplicate (تُوَحِّدُ حُرُوفَ العُنْوَانِ وَتَرْبِطُهُ بِالرَّابِطِ لِمَنْعِ التِّكْرَارِ البَسِيطِ)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()  # Encodes text to UTF-8 bytes and returns a 64-char SHA-256 hex digest (تُحَوِّلُ النَّصَّ إِلَى بَايْتَاتٍ وَتُرْجِعُ بَصْمَةً سُدَاسِيَّةَ عَشَرِيَّةً)


def init_db(db_path: Path) -> sqlite3.Connection:  # Creates the DB file/table if missing and returns an open connection (تُنْشِئُ قَاعِدَةَ البَيَانَاتِ وَالجَدْوَلَ إِنْ لَمْ يَكُونَا مَوْجُودَيْنِ)
    conn = sqlite3.connect(db_path)  # Opens (or creates) the SQLite file on disk (تَفْتَحُ مَلَفَّ قَاعِدَةِ البَيَانَاتِ أَوْ تُنْشِئُهُ عَلَى القُرْصِ)
    conn.execute(  # Runs a SQL statement directly on the database connection (تُنَفِّذُ أَمْرَ SQL مُبَاشَرَةً عَلَى الِاتِّصَالِ)
        """
        CREATE TABLE IF NOT EXISTS seen_items (
            fingerprint TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            first_seen_utc TEXT NOT NULL
        )
        """  # Multi-line SQL creating a table where `fingerprint` cannot repeat (نَصُّ SQL يُنْشِئُ جَدْوَلًا يَمْنَعُ تَكْرَارَ البَصْمَةِ)
    )  # Closes conn.execute(...) (تُغْلِقُ أَمْرَ التَّنْفِيذِ)
    conn.commit()  # Saves the table creation permanently to disk (تَحْفَظُ إِنْشَاءَ الجَدْوَلِ نِهَائِيًّا عَلَى القُرْصِ)
    return conn  # Hands the open connection back to the caller (تُرْجِعُ الِاتِّصَالَ المَفْتُوحَ إِلَى مَنِ اسْتَدْعَاهَا)


def record_new_items(conn: sqlite3.Connection, items: list[tuple[str, str]]) -> list[tuple[str, str]]:  # Inserts items and returns ONLY the ones never seen before (تُدْخِلُ العَنَاصِرَ وَتُرْجِعُ الجَدِيدَةَ فَقَطْ)
    new_items: list[tuple[str, str]] = []  # Accumulator list for fresh headlines from this run (قَائِمَةٌ لِتَجْمِيعِ العَنَاصِرِ الجَدِيدَةِ فِي هَذَا التَّشْغِيلِ)
    seen_at = datetime.now(timezone.utc).isoformat()  # Captures current UTC time as an ISO-8601 string (تَلْتَقِطُ وَقْتَ UTC الحَالِيَّ كَنَصٍّ قِيَاسِيٍّ)

    with conn:  # Context manager: auto-commits on success, rolls back if an error happens (مُدِيرُ سِيَاقٍ يَحْفَظُ عِنْدَ النَّجَاحِ وَيَتْرَاجَعُ عِنْدَ الخَطَأِ)
        for title, link in items:  # Loops through every (title, link) pair fetched from RSS (تَدُورُ عَلَى كُلِّ زَوْجِ عُنْوَانٍ وَرَابِطٍ جَلَبْنَاهُ)
            fp = make_fingerprint(title, link)  # Computes this article's unique fingerprint (تَحْسِبُ البَصْمَةَ الفَرِيدَةَ لِهَذَا المَقَالِ)
            cursor = conn.execute(  # Executes parameterized insert; `?` placeholders prevent SQL injection (تُنَفِّذُ إِدْخَالًا آمِنًا بِعَلَامَاتِ الِاسْتِفْهَامِ لِمَنْعِ الحَقْنِ)
                """
                INSERT OR IGNORE INTO seen_items (fingerprint, title, link, first_seen_utc)
                VALUES (?, ?, ?, ?)
                """,  # Skips insert if fingerprint already exists instead of crashing (تَتَجَاهَلُ الإِدْخَالَ إِذَا كَانَتِ البَصْمَةُ مَوْجُودَةً)
                (fp, title, link, seen_at),  # Tuple of values bound safely to the four `?` slots (صَفٌّ ثُنَائِيٌّ يُرْبَطُ بِأَمَانٍ مَعَ عَلَامَاتِ الِاسْتِفْهَامِ)
            )  # Closes cursor assignment (تُغْلِقُ إِسْنَادَ المُؤَشِّرِ)
            if cursor.rowcount == 1:  # True only when SQLite actually inserted a brand-new row (صَحِيحٌ فَقَطْ عِنْدَمَا يُضِيفُ SQLite صَفًّا جَدِيدًا بِالفِعْلِ)
                new_items.append((title, link))  # Adds the newly discovered headline to our output list (تُضِيفُ العُنْوَانَ المُكْتَشَفَ حَدِيثًا إِلَى قَائِمَةِ النَّتَائِجِ)

    return new_items  # Returns only the new headlines so the caller can alert on them (تُرْجِعُ العَنَاصِرَ الجَدِيدَةَ فَقَطْ لِلتَّنْبِيهِ بِهَا)


if __name__ == "__main__":  # Runs only when executing storage.py directly for a quick test (يَعْمَلُ فَقَطْ عِنْدَ تَشْغِيلِ المِلَفِّ مُبَاشَرَةً لِاخْتِبَارٍ سَرِيعٍ)
    sample_feed = "https://feeds.bbci.co.uk/news/world/rss.xml"  # Local test URL so this file can still run standalone (رَابِطُ اخْتِبَارٍ مَحَلِّيٍّ لِيَعْمَلَ المِلَفُّ بِمُفْرَدِهِ)
    db_file = Path("pulsewatch.db")  # Points to the SQLite database file in the project folder (يُشِيرُ إِلَى مِلَفِّ قَاعِدَةِ البَيَانَاتِ فِي مُجَلَّدِ المَشْرُوعِ)
    conn = init_db(db_file)  # Creates the DB and seen_items table if missing (يُنْشِئُ القَاعِدَةَ وَالجَدْوَلَ إِنْ لَمْ يَكُونَا مَوْجُودَيْنِ)
    try:  # Guarantees conn.close() runs even if an error happens (يَضْمَنُ إِغْلَاقَ الِاتِّصَالِ حَتَّى لَوْ حَدَثَ خَطَأٌ)
        fetched = fetch_headlines(sample_feed, limit=10)  # Fetches the latest 10 headlines from the sample feed (يَجْلِبُ أَحْدَثَ 10 عَنَاوِينَ مِنْ تَغْذِيَةِ الِاخْتِبَارِ)
        fresh = record_new_items(conn, fetched)  # Saves unseen items and returns only brand-new ones (يَحْفَظُ الجَدِيدَ وَيُرْجِعُ العَنَاصِرَ غَيْرَ المَرْئِيَّةِ فَقَطْ)
        if not fresh:  # Checks whether no new headlines appeared (يَتَحَقَّقُ هَلْ ظَهَرَتْ عَنَاوِينُ جَدِيدَةٌ أَمْ لَا)
            print("No new headlines since last run.")  # Prints status when everything is already recorded (يَطْبَعُ رِسَالَةً عِنْدَمَا يَكُونُ كُلُّ شَيْءٍ مُسَجَّلًا)
        else:  # Runs when at least one new headline was saved (يَعْمَلُ عِنْدَ حِفْظِ عُنْوَانٍ جَدِيدٍ عَلَى الأَقَلِّ)
            print(f"Found {len(fresh)} new headline(s):")  # Prints how many new items were found (يَطْبَعُ عَدَدَ العَنَاوِينِ الجَدِيدَةِ)
            for idx, (title, link) in enumerate(fresh, start=1):  # Numbers new items starting at 1 (يُرَقِّمُ العَنَاوِينَ الجَدِيدَةَ بَدْءًا مِنْ 1)
                print(f"  {idx}. {title}\n     {link}")  # Prints each new title and its URL (يَطْبَعُ كُلَّ عُنْوَانٍ جَدِيدٍ وَرَابِطَهُ)
    finally:  # Always executes before exiting the block (يُنَفَّذُ دَائِمًا قَبْلَ الخُرُوجِ مِنَ الكُتْلَةِ)
        conn.close()  # Closes the SQLite connection cleanly (يُغْلِقُ اتِّصَالَ قَاعِدَةِ البَيَانَاتِ بِنَظَافَةٍ)
