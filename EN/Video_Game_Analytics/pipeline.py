# File: pipeline.py (الْمَلَفّ: pipeline.py)
from pathlib import Path  # Use Path to build clean cross-platform file paths (نِسْتَخْدِم Path لِعَمَل مَسَارَات مَلَفَّات نَظِيفَة تِشْتَغَل عَلَى أَيّ نِظَام)
import sqlite3  # Bring in sqlite3 to store tables in a local SQLite database file (نِجِيب sqlite3 لِحِفْظ الْجَدَاوِل فِي مَلَفّ قَاعِدَة بَيَانَات مَحَلِّي)

from loaders import load_csv_sessions, load_json_sessions  # Import our CSV and JSON loader functions from loaders.py (نِسْتَدْعِي دَوَالّ قِرَاءَة CSV وَJSON مِن مَلَفّ loaders.py)

BASE_DIR = Path(__file__).resolve().parent  # Find the folder where pipeline.py is located (نِجِيب مَسَار الْمَجَلَّد الَّلِي فِيه مَلَفّ pipeline.py)
DB_PATH = BASE_DIR / "game_pipeline.db"  # Set the SQLite database file path next to pipeline.py (نِحَدِّد مَسَار مَلَفّ قَاعِدَة الْبَيَانَات بِجِوَار pipeline.py)
CSV_PATH = BASE_DIR / "data" / "raw_sessions.csv"  # Set path to raw CSV file inside data/ (نِحَدِّد مَسَار مَلَفّ CSV الْخَام جُوَّة مَجَلَّد data/)
JSON_PATH = BASE_DIR / "data" / "raw_events.json"  # Set path to raw JSON file inside data/ (نِحَدِّد مَسَار مَلَفّ JSON الْخَام جُوَّة مَجَلَّد data/)


def init_tables(cursor):  # Create raw, staging, quarantine, and gold tables if they do not exist yet (نِعْمَل جَدَاوِل الْخَام وَالتَّجْهِيز وَالْعَزْل وَالذَّهَبِي لَو مِش مَوْجُودَة لِسَّه)
    cursor.executescript("""
    pragme foreigns_keys = ON;

    CREATE TABLE IF NOT EXISTS raw_game_sessions (
        session_id TEXT,
        player_name TEXT,
        game_title TEXT,
        duration_minutes INTEGER,
        score INTEGER
    );

    CREATE TABLE IF NOT EXISTS staging_sessions (
        session_id TEXT PRIMARY KEY,
        player_name TEXT NOT NULL,
        game_title TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL,
        score INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS quarantine_sessions (
        session_id TEXT,
        player_name TEXT,
        game_title TEXT,
        duration_minutes INTEGER,
        score INTEGER,
        reject_reason TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS dim_players (
        player_id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_name TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS dim_games (
        game_id INTEGER PRIMARY KEY AUYOINCREMENT,
        game_title TEXT NOT NULL UNIQUE
    );
    """)  # Execute table creation statements safely across repeated runs (نِنَفِّذ أَوَامِر إِنْشَاء الْجَدَاوِل بِأَمَان مَع تَكْرَار التَّشْغِيل)


def process_records(cursor, records):  # Validate records, quarantine bad ones, and upsert valid ones into staging (نِتْحَقَّق مِن السِّجِلَّات، نِعْزِل الْغَلَط، وَنِدَخَّل الصَّح فِي التَّجْهِيز)
    cursor.executemany(
        "INSERT INTO raw_game_sessions VALUES (?, ?, ?, ?, ?)",
        records,
    )  # Save incoming records in the raw table first (نِحْفَظ السِّجِلَّات الْوَارِدَة فِي جَدْوَل الْخَام أَوَّلًا)

    for session_id, player_name, game_title, duration_minutes, score in records:  # Loop through every incoming session tuple (نِلِفّ عَلَى كُلّ صَفّ جَلْسَة وَاصِل)
        clean_player = player_name.strip()  # Remove leading and trailing whitespace from player_name (نِشِيل الْمَسَافَات الزَّايْدَة فِي أَوَّل وَآخِر اسْم اللَّاعِب)
        clean_game = game_title.strip()  # Remove leading and trailing whitespace from game_title (نِشِيل الْمَسَافَات الزَّايْدَة فِي أَوَّل وَآِر اسْم اللُّعْبَة)

        if not session_id or not clean_player or not clean_game:  # Reject rows missing key text fields (نِرْفُض الصُّفُوف الَّلِي فِيهَا حَقْل نَصّ أَسَاسِي فَاضِي)
            cursor.execute(
                "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, clean_player, clean_game, duration_minutes, score, "missing_text_field"),
            )  # Log missing text field rows into quarantine (نِسَجِّل الصُّفُوف النَّاقِصَة فِي جَدْوَل الْعَزْل)
        elif duration_minutes <= 0:  # Reject sessions with zero or negative duration (نِرْفُض الْجَلَسَات الَّلِي مُدَّتْهَا صِفْر أَو سَالِبَة)
            cursor.execute(
                "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, clean_player, clean_game, duration_minutes, score, "invalid_duration"),
            )  # Log invalid duration rows into quarantine (نِسَجِّل صُفُوف الْمُدَّة الْغَلَط فِي جَدْوَل الْعَزْل)
        elif score < 0:  # Reject sessions with negative score (نِرْفُض الْجَلَسَات الَّلِي نِقَاطْهَا سَالِبَة)
            cursor.execute(
                "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, clean_player, clean_game, duration_minutes, score, "negative_score"),
            )  # Log negative score rows into quarantine (نِسَجِّل صُفُوف النِّقَاط السَّالِبَة فِي جَدْوَل الْعَزْل)
        else:
            cursor.execute(
                """
                INSERT INTO staging_sessions (session_id, player_name, game_title, duration_minutes, score)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    player_name = excluded.player_name,
                    game_title = excluded.game_title,
                    duration_minutes = excluded.duration_minutes,
                    score = excluded.score
                """,
                (session_id, clean_player, clean_game, duration_minutes, score),
            )  # Insert new clean rows or update matching session_id idempotently (نِدَخِّل الصُّفُوف الْجَدِيدَة أَو نِحَدِّث نَفْس رَقْم الْجَلْسَة بِأَمَان)


def build_gold_metrics(cursor):  # Rebuild the gold summary table from clean staging_sessions (نِعِيد بِنَاء جَدْوَل الْمَقَايِيس الذَّهَبِيَّة مِن بَيَانَات التَّجْهِيز النَّظِيفَة)
    cursor.executescript("""
    DROP TABLE IF EXISTS gold_game_metrics;

    CREATE TABLE gold_game_metrics AS
    SELECT
        game_title,
        COUNT(*) AS valid_sessions,
        SUM(duration_minutes) AS total_minutes,
        ROUND(AVG(score), 1) AS avg_score
    FROM staging_sessions
    GROUP BY game_title
    ORDER BY total_minutes DESC;
    """)  # Drop old summary table and recreate fresh metrics (نِمْسَح الْمُلَخَّص الْقَدِيم وَنِعْمَل وَاحِد جَدِيد نَظِيف)


def main():  # Run the full pipeline end to end (نِشَغَّل خَطّ الْبَيَانَات كَامِلًا مِن الْبِدَايَة لِلنِّهَايَة)
    all_records = []  # Start an empty list to collect records from available files (نِبْدَأ قَايْمَة فَاضِيَة لِتَجْمِيع السِّجِلَّات مِن الْمَلَفَّات الْمَوْجُودَة)

    if CSV_PATH.exists():  # Check if the CSV file exists before reading it (نِتْأَكَّد إِنّ مَلَفّ CSV مَوْجُود قَبْل قِرَايَتُه)
        all_records.extend(load_csv_sessions(CSV_PATH))  # Add CSV session tuples into all_records (نِضِيف صُفُوف CSV لِقَايْمَة السِّجِلَّات)

    if JSON_PATH.exists():  # Check if the JSON file exists before reading it (نِتْأَكَّد إِنّ مَلَفّ JSON مَوْجُود قَبْل قِرَايَتُه)
        all_records.extend(load_json_sessions(JSON_PATH))  # Add JSON session tuples into all_records (نِضِيف صُفُوف JSON لِقَايْمَة السِّجِلَّات)

    conn = sqlite3.connect(DB_PATH)  # Open or create game_pipeline.db on disk (نِفْتَح أَو نِعْمَل مَلَفّ game_pipeline.db عَلَى الْجِهَاز)
    cursor = conn.cursor()  # Create a cursor to run SQL commands (نِعْمَل مُؤَشِّر لِتَنْفِيذ أَوَامِر إِسْ كْيُو إِل)

    init_tables(cursor)  # Ensure required tables exist (نِتْأَكَّد إِنّ الْجَدَاوِل الْمَطْلُوبَة مَوْجُودَة)
    process_records(cursor, all_records)  # Validate, quarantine, and stage incoming records (نِتْحَقَّق وَنِعْزِل وَنِدَخَّل السِّجِلَّات فِي التَّجْهِيز)
    build_gold_metrics(cursor)  # Refresh gold_game_metrics from staging_sessions (نِحَدِّث جَدْوَل الْمَقَايِيس الذَّهَبِيَّة مِن التَّجْهِيز)
    conn.commit()  # Save all changes to game_pipeline.db (نِحْفَظ كُلّ التَّغْيِيرَات فِي game_pipeline.db)

    print("Gold game metrics:")  # Print header for gold table output (نِطْبَع عُنْوَان لِنَتَائِج الْجَدْوَل الذَّهَبِي)
    for row in cursor.execute("SELECT * FROM gold_game_metrics"):  # Read every row from gold_game_metrics (نِقْرَا كُلّ صَفّ مِن جَدْوَل الْمَقَايِيس الذَّهَبِيَّة)
        print(" ", row)  # Print each game summary tuple (نِطْبَع كُلّ صَفّ مُلَخَّص لِلُّعْبَة)

    conn.close()  # Close the database connection cleanly (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات بِشَكْل سَلِيم)


if __name__ == "__main__":  # Run main() only when executing pipeline.py directly (نِشَغَّل main() بَس لَمَّا نِشَغَّل pipeline.py مُبَاشَرَةً)
    main()  # Call main() to start the pipeline (نِنَادِي main() عَشَان يِبْدَأ خَطّ الْبَيَانَات)