# File: pipeline.py (الْمَلَفّ: pipeline.py)
from pathlib import Path  # Bring in Path to build clean file paths across operating systems (نِجِيب Path عَشَان نِعْمَل مَسَارَات مَلَفَّات نَظِيفَة عَلَى أَيّ نِظَام)
import sqlite3  # Bring in sqlite3 to read and write our local SQLite database file (نِجِيب sqlite3 عَشَان نِقْرَا وَنِكْتِب فِي مَلَفّ قَاعِدَة الْبَيَانَات الْمَحَلِّي)
from quality_checks import run_quality_checks

from loaders import load_csv_sessions, load_json_sessions  # Import CSV and JSON reader functions from loaders.py (نِسْتَدْعِي دَوَالّ قِرَاءَة CSV وَJSON مِن مَلَفّ loaders.py)

BASE_DIR = Path(__file__).resolve().parent  # Get the directory path where pipeline.py lives (نِجِيب مَسَار الْمَجَلَّد الَّلِي فِيه مَلَفّ pipeline.py)
DB_PATH = BASE_DIR / "game_pipeline.db"  # Set path to game_pipeline.db in the project root (نِحَدِّد مَسَار مَلَفّ game_pipeline.db فِي مَجَلَّد الْمَشْرُوع)
CSV_PATH = BASE_DIR / "data" / "raw_sessions.csv"  # Set path to incoming raw CSV file (نِحَدِّد مَسَار مَلَفّ CSV الْخَام الْوَارِد)
JSON_PATH = BASE_DIR / "data" / "raw_events.json"  # Set path to incoming raw JSON file (نِحَدِّد مَسَار مَلَفّ JSON الْخَام الْوَارِد)


def init_tables(cursor):  # Create raw, staging, quarantine, and star schema tables if missing (نِعْمَل جَدَاوِل الْخَام وَالتَّجْهِيز وَالْعَزْل وَالنَّجْمَة لَو مِش مَوْجُودَة)
    cursor.executescript("""
    PRAGMA foreign_keys = ON;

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
        game_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_title TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS fact_sessions (
        session_id TEXT PRIMARY KEY,
        player_id INTEGER NOT NULL,
        game_id INTEGER NOT NULL,
        duration_minutes INTEGER NOT NULL,
        score INTEGER NOT NULL,
        FOREIGN KEY (player_id) REFERENCES dim_players(player_id),
        FOREIGN KEY (game_id) REFERENCES dim_games(game_id)
    );
    """)  # Run SQL script to create all pipeline and star schema tables safely (نِنَفِّذ سَكْرِبْت إِسْ كْيُو إِل لِإِنْشَاء كُلّ جَدَاوِل الْخَطّ وَمُخَطَّط النَّجْمَة بِأَمَان)


def process_records(cursor, records):  # Validate incoming rows, quarantine bad ones, and upsert clean rows into staging (نِتْحَقَّق مِن الصُّفُوف الْوَارِدَة، نِعْزِل الْغَلَط، وَنِدَخَّل الصَّح فِي التَّجْهِيز)
    cursor.executemany(
        "INSERT INTO raw_game_sessions VALUES (?, ?, ?, ?, ?)",
        records,
    )  # Store every incoming row in raw_game_sessions as an audit log (نِحْفَظ كُلّ صَفّ وَاصِل فِي جَدْوَل الْخَام كَسِجِلّ أَصْلِي)

    for session_id, player_name, game_title, duration_minutes, score in records:  # Loop through each session tuple one by one (نِلِفّ عَلَى كُلّ صَفّ جَلْسَة وَاحِد وَرَا التَّانِي)
        clean_player = player_name.strip()  # Trim extra spaces around player_name (نِشِيل الْمَسَافَات الزَّايْدَة حَوْل اسْم اللَّاعِب)
        clean_game = game_title.strip()  # Trim extra spaces around game_title (نِشِيل الْمَسَافَات الزَّايْدَة حَوْل اسْم اللُّعْبَة)

        if not session_id or not clean_player or not clean_game:  # Check if any required text field is blank (نِشُوف هَل فِي حَقْل نَصّ أَسَاسِي فَاضِي)
            cursor.execute(
                "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, clean_player, clean_game, duration_minutes, score, "missing_text_field"),
            )  # Move rows with missing text fields to quarantine (نِبْعَت الصُّفُوف الَّلِي نَاقِصْهَا نَصّ لِجَدْوَل الْعَزْل)
        elif duration_minutes <= 0:  # Check if session duration is zero or negative (نِشُوف هَل مُدَّة الْجَلْسَة صِفْر أَو سَالِبَة)
            cursor.execute(
                "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, clean_player, clean_game, duration_minutes, score, "invalid_duration"),
            )  # Move invalid-duration rows to quarantine (نِبْعَت صُفُوف الْمُدَّة الْغَلَط لِجَدْوَل الْعَزْل)
        elif score < 0:  # Check if score is negative (نِشُوف هَل النِّقَاط سَالِبَة)
            cursor.execute(
                "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, clean_player, clean_game, duration_minutes, score, "negative_score"),
            )  # Move negative-score rows to quarantine (نِبْعَت صُفُوف النِّقَاط السَّالِبَة لِجَدْوَل الْعَزْل)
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
            )  # Insert new clean session or update existing session_id idempotently (نِدَخِّل الْجَلْسَة الْجَدِيدَة أَو نِحَدِّث الْمَوْجُودَة بِأَمَان ضِدّ التِّكْرَار)


def populate_star_schema(cursor):  # Populate dim_players, dim_games, and fact_sessions from staging_sessions (نِمْلِي جَدَاوِل اللَّاعِبِينَ وَالْأَلْعَاب وَالْحَقَائِق مِن جَدْوَل التَّجْهِيز)
    staged_rows = cursor.execute(
        "SELECT session_id, player_name, game_title, duration_minutes, score FROM staging_sessions"
    ).fetchall()  # Fetch all clean rows currently stored in staging_sessions (نِسْحَب كُلّ الصُّفُوف النَّظِيفَة الْمَوْجُودَة فِي جَدْوَل التَّجْهِيز)

    for session_id, player_name, game_title, duration_minutes, score in staged_rows:  # Loop through each clean staged session (نِلِفّ عَلَى كُلّ جَلْسَة نَظِيفَة فِي التَّجْهِيز)
        cursor.execute(
            "INSERT OR IGNORE INTO dim_players (player_name) VALUES (?)",
            (player_name,),
        )  # Add player to dim_players if not already there (نِضِيف اللَّاعِب فِي dim_players لَو مِش مَوْجُود قَبْل كِدَه)

        cursor.execute(
            "INSERT OR IGNORE INTO dim_games (game_title) VALUES (?)",
            (game_title,),
        )  # Add game to dim_games if not already there (نِضِيف اللُّعْبَة فِي dim_games لَو مِش مَوْجُودَة قَبْل كِدَه)

        player_id = cursor.execute(
            "SELECT player_id FROM dim_players WHERE player_name = ?",
            (player_name,),
        ).fetchone()[0]  # Look up the player's ID in dim_players (نِجِيب رَقْم اللَّاعِب مِن dim_players)

        game_id = cursor.execute(
            "SELECT game_id FROM dim_games WHERE game_title = ?",
            (game_title,),
        ).fetchone()[0]  # Look up the game's ID in dim_games (نِجِيب رَقْم اللُّعْبَة مِن dim_games)

        cursor.execute(
            """
            INSERT INTO fact_sessions (session_id, player_id, game_id, duration_minutes, score)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET
                player_id = excluded.player_id,
                game_id = excluded.game_id,
                duration_minutes = excluded.duration_minutes,
                score = excluded.score
            """,
            (session_id, player_id, game_id, duration_minutes, score),
        )  # Insert or update the session row in fact_sessions using foreign keys (نِدَخِّل أَو نِحَدِّث صَفّ الْجَلْسَة فِي fact_sessions بِالْمَفَاتِيح الْأَجْنَبِيَّة)


def build_gold_metrics(cursor):  # Rebuild gold_game_metrics from clean staged sessions (نِعِيد بِنَاء جَدْوَل الْمَقَايِيس الذَّهَبِيَّة مِن بَيَانَات التَّجْهِيز النَّظِيفَة)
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
    """)  # Drop old gold summary table and recreate it cleanly (نِمْسَح الْمُلَخَّص الذَّهَبِي الْقَدِيم وَنِعْمَل وَاحِد جَدِيد نَظِيف)


def main():  # Run all pipeline steps in order (نِشَغَّل كُلّ خُطُوَات خَطّ الْبَيَانَات بِالتَّرْتِيب)
    all_records = []  # Create an empty list for records read from files (نِعْمَل قَايْمَة فَاضِيَة لِلسِّجِلَّات الَّلِي هَتِتْقِرِي مِن الْمَلَفَّات)

    if CSV_PATH.exists():  # Read CSV file if it exists (نِقْرَا مَلَفّ CSV لَو مَوْجُود)
        all_records.extend(load_csv_sessions(CSV_PATH))  # Append CSV records into all_records (نِضِيف سِجِلَّات CSV لِقَايْمَة السِّجِلَّات)

    if JSON_PATH.exists():  # Read JSON file if it exists (نِقْرَا مَلَفّ JSON لَو مَوْجُود)
        all_records.extend(load_json_sessions(JSON_PATH))  # Append JSON records into all_records (نِضِيف سِجِلَّات JSON لِقَايْمَة السِّجِلَّات)

    conn = sqlite3.connect(DB_PATH)  # Connect to game_pipeline.db on disk (نِتِّصِل بِمَلَفّ game_pipeline.db عَلَى الْجِهَاز)
    cursor = conn.cursor()  # Create a cursor to run SQL commands (نِعْمَل مُؤَشِّر عَشَان نِنَفِّذ أَوَامِر إِسْ كْيُو إِل)

    init_tables(cursor)  # Create tables if needed (نِعْمَل الْجَدَاوِل لَو مِش مَوْجُودَة)
    process_records(cursor, all_records)  # Validate, quarantine, and stage records (نِتْحَقَّق وَنِعْزِل وَنِدَخَّل السِّجِلَّات فِي التَّجْهِيز)
    populate_star_schema(cursor)  # Update dim_players, dim_games, and fact_sessions (نِحَدِّث جَدَاوِل اللَّاعِبِينَ وَالْأَلْعَاب وَالْحَقَائِق)
    build_gold_metrics(cursor)  # Refresh gold_game_metrics (نِحَدِّث جَدْوَل الْمَقَايِيس الذَّهَبِيَّة)
    run_quality_checks(cursor)  # Run automated assertions before committing changes to the database (نِشَغَّل فُحُوصَات الْجَوْدَة التِّلْقَائِيَّة قَبْل حِفْظ التَّغْيِيرَات فِي قَاعِدَة الْبَيَانَات)
    conn.commit()  # Commit all database writes (نِحْفَظ كُلّ الْكِتَابَات فِي قَاعِدَة الْبَيَانَات)
    print("All quality checks passed!")  # Confirm that data quality checks succeeded (نِطْبَع تَأْكِيد إِنّ كُلّ فُحُوصَات الْجَوْدَة نَجَحَت)

    joined_rows = cursor.execute("""
    SELECT
        f.session_id,
        p.player_name,
        g.game_title,
        f.duration_minutes,
        f.score
    FROM fact_sessions f
    JOIN dim_players p ON f.player_id = p.player_id
    JOIN dim_games g ON f.game_id = g.game_id
    ORDER BY f.session_id
    """).fetchall()  # Query fact_sessions joined with player and game dimensions (نِسْتَعْلِم عَن الْحَقَائِق مَرْبُوطَة بِجَدَاوِل اللَّاعِبِينَ وَالْأَلْعَاب)

    print("Star schema joined sessions:")  # Print header before showing joined fact rows (نِطْبَع عُنْوَان قَبْل عَرْض صُفُوف الْحَقَائِق الْمَرْبُوطَة)
    for row in joined_rows:  # Loop through each joined row (نِلِفّ عَلَى كُلّ صَفّ مَرْبُوط)
        print(" ", row)  # Print each joined session tuple (نِطْبَع كُلّ صَفّ جَلْسَة بَعْد الرَّبْط)

    conn.close()  # Close the database connection cleanly (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات بِشَكْل سَلِيم)


if __name__ == "__main__":  # Run main() only when executing pipeline.py directly (نِشَغَّل main() بَس لَمَّا نِشَغَّل pipeline.py مُبَاشَرَةً)
    main()  # Start the pipeline (نِبْدَأ تَشْغِيل خَطّ الْبَيَانَات)