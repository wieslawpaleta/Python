# File: star_schema.py (الْمَلَفّ: star_schema.py)
import sqlite3  # Bring in sqlite3 to run SQL schema and join queries in Python (نِجِيب sqlite3 عَشَان نِنَفِّذ هَيْكَلَة إِسْ كْيُو إِل وَاسْتِعْلَامَات الرَّبْط جُوَّة بَايْثُون)

conn = sqlite3.connect(":memory:")  # Open a temporary database in RAM for this example (نِفْتَح قَاعِدَة بَيَانَات مُؤَقَّتَة فِي الرَّام لِلْمِثَال دَا)
cursor = conn.cursor()  # Create a cursor to send SQL statements to the database (نِعْمَل مُؤَشِّر عَشَان نِبْعَت جُمَل إِسْ كْيُو إِل لِقَاعِدَة الْبَيَانَات)

cursor.executescript("""
PRAGMA foreign_keys = ON;

CREATE TABLE dim_players (
    player_id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_title TEXT NOT NULL UNIQUE
);

CREATE TABLE fact_sessions (
    session_id TEXT PRIMARY KEY,
    player_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    duration_minutes INTEGER NOT NULL,
    score INTEGER NOT NULL,
    FOREIGN KEY (player_id) REFERENCES dim_players(player_id),
    FOREIGN KEY (game_id) REFERENCES dim_games(game_id)
);
""")  # Create dimension and fact tables with unique names/titles and foreign keys (نِعْمَل جَدَاوِل الْأَبْعَاد وَالْحَقَائِق مَع أَسْمَاء فَرِيدَة وَمَفَاتِيح أَجْنَبِيَّة)

staged_rows = [
    ("S-301", "Liam", "Dungeon Rush", 50, 1350),
    ("S-304", "Zara", "Star Kart", 30, 850),
    ("S-303", "Noor", "Star Kart", 25, 700),
]  # Sample clean rows similar to staging_sessions output (صُفُوف نَظِيفَة تَجْرِيبِيَّة شَبِيهَة بِنَتَائِج جَدْوَل التَّجْهِيز)

for session_id, player_name, game_title, duration_minutes, score in staged_rows:  # Loop through each clean session row (نِلِفّ عَلَى كُلّ صَفّ جَلْسَة نَظِيف)
    cursor.execute(
        "INSERT OR IGNORE INTO dim_players (player_name) VALUES (?)",
        (player_name,),
    )  # Insert player once into dim_players or ignore if already present (نِدَخِّل اللَّاعِب مَرَّة وَاحِدَة فِي dim_players أَو نِتْجَاهَلُه لَو مَوْجُود)

    cursor.execute(
        "INSERT OR IGNORE INTO dim_games (game_title) VALUES (?)",
        (game_title,),
    )  # Insert game once into dim_games or ignore if already present (نِدَخِّل اللُّعْبَة مَرَّة وَاحِدَة فِي dim_games أَو نِتْجَاهَلْهَا لَو مَوْجُودَة)

    player_id = cursor.execute(
        "SELECT player_id FROM dim_players WHERE player_name = ?",
        (player_name,),
    ).fetchone()[0]  # Look up the numeric player_id from dim_players (نِجِيب رَقْم player_id مِن جَدْوَل dim_players)

    game_id = cursor.execute(
        "SELECT game_id FROM dim_games WHERE game_title = ?",
        (game_title,),
    ).fetchone()[0]  # Look up the numeric game_id from dim_games (نِجِيب رَقْم game_id مِن جَدْوَل dim_games)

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
    )  # Insert or update the session fact row using foreign keys (نِدَخِّل أَو نِحَدِّث صَفّ الْجَلْسَة فِي الْحَقَائِق بِاسْتِخْدَام الْمَفَاتِيح الْأَجْنَبِيَّة)

conn.commit()  # Commit all dimension and fact changes (نِثَبِّت كُلّ تَغْيِيرَات الْأَبْعَاد وَالْحَقَائِق)

join_query = """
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
"""  # Join fact_sessions back to dim_players and dim_games for readable session rows (نِرْبِط fact_sessions بِـ dim_players وَ dim_games عَشَان نِطَلَّع صُفُوف مَقْرُوءَة وَوَاضِحَة)

print("Joined session facts:")  # Print header before showing joined rows (نِطْبَع عُنْوَان قَبْل عَرْض الصُّفُوف الْمَرْبُوطَة)
for row in cursor.execute(join_query):  # Execute the join query and iterate over rows (نِنَفِّذ اسْتِعْلَام الرَّبْط وَنِلِفّ عَلَى الصُّفُوف)
    print(" ", row)  # Print each joined session tuple (نِطْبَع كُلّ صَفّ جَلْسَة بَعْد الرَّبْط)

game_summary_query = """
SELECT
    g.game_title,
    COUNT(f.session_id) AS total_sessions,
    SUM(f.score) AS total_score
FROM fact_sessions f
JOIN dim_games g ON f.game_id = g.game_id
GROUP BY g.game_title
ORDER BY total_score DESC
"""  # Aggregate scores and session counts per game using a JOIN (نِجَمَّع النِّقَاط وَعَدَد الْجَلَسَات لِكُلّ لُعْبَة بِاسْتِخْدَام JOIN)

print("Game totals via star join:")  # Print header for aggregated game totals (نِطْبَع عُنْوَان لِإِجْمَالِيَّات الْأَلْعَاب)
for row in cursor.execute(game_summary_query):  # Execute game aggregation query (نِنَفِّذ اسْتِعْلَام تَجْمِيع الْأَلْعَاب)
    print(" ", row)  # Print each game's session count and total score (نِطْبَع عَدَد جَلَسَات كُلّ لُعْبَة وَمَجْمُوع نِقَاطْهَا)

conn.close()  # Close the database connection cleanly (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات بِشَكْل سَلِيم)