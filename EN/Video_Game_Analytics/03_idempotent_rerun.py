# File: 03_idempotent_rerun.py (الْمَلَفّ: 03_idempotent_rerun.py)
import sqlite3  # Bring in sqlite3 for SQL execution (نِجِيب sqlite3 لِتَنْفِيذ أَوَامِر إِسْ كْيُو إِل)

conn = sqlite3.connect(":memory:")  # Open an in-memory database (نِفْتَح قَاعِدَة بَيَانَات فِي الرَّام)
cursor = conn.cursor()  # Create a cursor (نِعْمَل مُؤَشِّر)

cursor.executescript("""
CREATE TABLE raw_game_sessions (
    session_id TEXT,
    player_name TEXT,
    game_title TEXT,
    duration_minutes INTEGER,
    score INTEGER
);

CREATE TABLE staging_sessions (
    session_id TEXT PRIMARY KEY,
    player_name TEXT NOT NULL,
    game_title TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL,
    score INTEGER NOT NULL
);
""")  # Create raw and staging tables with session_id as PRIMARY KEY (نِعْمَل جَدَاوِل الْخَام وَالتَّجْهِيز مَع جَعْل رَقْم الْجَلْسَة مِفْتَاح أَسَاسِي)

batch = [
    ("S-101", "Liam", "Dungeon Rush", 45, 1200),
    ("S-102", "Maya", "Dungeon Rush", 30, 950),
    ("S-101", "Liam", "Dungeon Rush", 45, 1200),
]  # Batch containing a duplicate S-101 row (دُفْعَة فِيهَا صَفّ مِتْكَرِّر لِلْجَلْسَة S-101)


def run_pipeline(records):  # Define an idempotent pipeline function (نِعْمَل دَالَّة لِتَشْغِيل خَطّ الْبَيَانَات بِأَمَان عِنْد التِّكْرَار)
    cursor.executemany("INSERT INTO raw_game_sessions VALUES (?, ?, ?, ?, ?)", records)  # Append incoming records to raw (نِضِيف السِّجِلَّات الْوَارِدَة لِلْخَام)
    for session_id, player_name, game_title, duration_minutes, score in records:  # Loop through each record in the batch (نِلِفّ عَلَى كُلّ سِجِلّ فِي الدُّفْعَة)
        if duration_minutes > 0 and score >= 0:  # Validate positive duration and non-negative score (نِتْأَكَّد إِنّ الْمُدَّة مُوجَبَة وَالنِّقَاط مِش سَالِبَة)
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
                (session_id, player_name.strip(), game_title, duration_minutes, score),
            )  # Insert or update cleanly on conflict (نِدَخِّل أَو نِحَدِّث بِشَكْل نَظِيف عِنْد التَّعَارُض)

    cursor.executescript("""
    DROP TABLE IF EXISTS gold_game_metrics;
    CREATE TABLE gold_game_metrics AS
    SELECT game_title, COUNT(*) AS session_count, SUM(score) AS total_score
    FROM staging_sessions
    GROUP BY game_title;
    """)  # Rebuild gold_game_metrics from scratch each run (نِعِيد بِنَاء جَدْوَل الْمَقَايِيس الذَّهَبِيَّة مِن الْبِدَايَة فِي كُلّ تَشْغِيل)
    conn.commit()  # Save changes (نِحْفَظ التَّغْيِيرَات)


run_pipeline(batch)  # First run (التَّشْغِيل الْأَوَّل)
run_pipeline(batch)  # Second run with the same batch (التَّشْغِيل التَّانِي بِنَفْس الدُّفْعَة)

print("Unique staging rows:", cursor.execute("SELECT COUNT(*) FROM staging_sessions").fetchone()[0])  # Print deduplicated staging row count (نِطْبَع عَدَد صُفُوف التَّجْهِيز بَعْد مَنْع التِّكْرَار)
conn.close()  # Close connection (نِقْفِل الِاتِّصَال)