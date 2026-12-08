# File: 02_validation_quarantine.py (الْمَلَفّ: 02_validation_quarantine.py)
import sqlite3  # Bring in sqlite3 for database operations (نِجِيب sqlite3 لِلْعَمَل مَع قَاعِدَة الْبَيَانَات)

conn = sqlite3.connect(":memory:")  # Open a temporary database in RAM (نِفْتَح قَاعِدَة بَيَانَات مُؤَقَّتَة فِي الرَّام)
cursor = conn.cursor()  # Create a cursor object (نِعْمَل كَائِن مُؤَشِّر)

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

CREATE TABLE quarantine_sessions (
    session_id TEXT,
    player_name TEXT,
    game_title TEXT,
    duration_minutes INTEGER,
    score INTEGER,
    reject_reason TEXT NOT NULL
);
""")  # Create raw, staging, and quarantine tables (نِعْمَل جَدَاوِل الْخَام وَالتَّجْهِيز وَالْعَزْل)

raw_records = [
    ("S-101", " Liam ", "Dungeon Rush", 45, 1200),
    ("S-102", "Maya", "Dungeon Rush", -10, 950),
    ("S-103", "Zara", "Star Kart", 25, -50),
    ("S-104", "Liam", "Star Kart", 30, 800),
]  # Raw test rows including bad values (صُفُوف تَجْرِيبِيَّة خَام فِيهَا قِيَم غَلَط)

cursor.executemany("INSERT INTO raw_game_sessions VALUES (?, ?, ?, ?, ?)", raw_records)  # Load raw rows into raw_game_sessions (نِدَخِّل الصُّفُوف الْخَام فِي جَدْوَل الْخَام)

for session_id, player_name, game_title, duration_minutes, score in cursor.execute("SELECT * FROM raw_game_sessions"):  # Read each raw row (نِقْرَا كُلّ صَفّ خَام)
    clean_player = player_name.strip()  # Trim whitespace around player name (نِشِيل الْمَسَافَات الزَّايْدَة حَوْل اسْم اللَّاعِب)
    if duration_minutes is None or duration_minutes <= 0:  # Reject non-positive durations (نِرْفُض الْمُدَد الصِّفْر أَو السَّالِبَة)
        cursor.execute(
            "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
            (session_id, clean_player, game_title, duration_minutes, score, "invalid_duration"),
        )  # Insert bad-duration row into quarantine (نِدَخَّل صَفّ الْمُدَّة الْغَلَط فِي الْعَزْل)
    elif score is None or score < 0:  # Reject negative scores (نِرْفُض النِّقَاط السَّالِبَة)
        cursor.execute(
            "INSERT INTO quarantine_sessions VALUES (?, ?, ?, ?, ?, ?)",
            (session_id, clean_player, game_title, duration_minutes, score, "negative_score"),
        )  # Insert negative-score row into quarantine (نِدَخَّل صَفّ النِّقَاط السَّالِبَة فِي الْعَزْل)
    else:
        cursor.execute(
            "INSERT INTO staging_sessions VALUES (?, ?, ?, ?, ?)",
            (session_id, clean_player, game_title, duration_minutes, score),
        )  # Insert valid row into staging_sessions (نِدَخَّل الصَّفّ السَّلِيم فِي جَدْوَل التَّجْهِيز)

cursor.execute("""
CREATE TABLE gold_game_metrics AS
SELECT
    game_title,
    COUNT(*) AS valid_sessions,
    SUM(duration_minutes) AS total_minutes,
    ROUND(AVG(score), 1) AS avg_score
FROM staging_sessions
GROUP BY game_title
""")  # Build gold summary metrics from staging (نِبْنِي مَقَايِيس الْمُلَخَّص الذَّهَبِي مِن جَدْوَل التَّجْهِيز)
conn.commit()  # Commit changes to the database (نِثَبِّت التَّغْيِيرَات فِي قَاعِدَة الْبَيَانَات)

for row in cursor.execute("SELECT * FROM gold_game_metrics"):  # Loop through gold summary rows (نِلِفّ عَلَى صُفُوف الْمُلَخَّص الذَّهَبِي)
    print("Gold:", row)  # Print each summary row (نِطْبَع كُلّ صَفّ مُلَخَّص)

conn.close()  # Close the database connection (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات)