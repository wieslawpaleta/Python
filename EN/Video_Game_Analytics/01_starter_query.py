# File: 01_starter_query.py (الْمَلَفّ: 01_starter_query.py)
import sqlite3  # Bring in Python's built-in SQLite module (نِجِيب وَحْدَة SQLite الْمُدْمَجَة فِي بَايْثُون)

conn = sqlite3.connect(":memory:")  # Create a temporary database in RAM (نِعْمَل قَاعِدَة بَيَانَات مُؤَقَّتَة فِي الرَّام)
cursor = conn.cursor()  # Create a cursor to run SQL commands (نِعْمَل مُؤَشِّر عَشَان نِنَفِّذ أَوَامِر إِسْ كْيُو إِل)

cursor.execute("""
CREATE TABLE game_sessions (
    session_id INTEGER PRIMARY KEY,
    player_name TEXT NOT NULL,
    game_title TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL,
    score INTEGER NOT NULL
)
""")  # Create the game_sessions table (نِعْمَل جَدْوَل game_sessions)

sample_sessions = [
    ("Liam", "Dungeon Rush", 45, 1200),
    ("Maya", "Dungeon Rush", 30, 950),
    ("Liam", "Star Kart", 20, 600),
    ("Zara", "Dungeon Rush", 60, 1850),
]  # Sample play sessions for testing (جَلَسَات لَعِب تَجْرِيبِيَّة لِلِاخْتِبَار)

cursor.executemany(
    "INSERT INTO game_sessions (player_name, game_title, duration_minutes, score) VALUES (?, ?, ?, ?)",
    sample_sessions,
)  # Insert all sample rows safely using placeholders (نِدَخِّل كُلّ صُفُوف التَّجْرِبَة بِأَمَان بِاسْتِخْدَام عَلَامَات الِاسْتِفْهَام)
conn.commit()  # Save the inserted rows (نِحْفَظ الصُّفُوف الَّلِي دَخَلَت)

query = """
SELECT
    game_title,
    COUNT(*) AS total_sessions,
    ROUND(AVG(score), 1) AS avg_score
FROM game_sessions
GROUP BY game_title
ORDER BY avg_score DESC
"""  # Query session count and average score per game (نِسْتَعْلِم عَن عَدَد الْجَلَسَات وَمُتَوَسِّط النِّقَاط لِكُلّ لُعْبَة)

cursor.execute(query)  # Execute the SQL query (نِنَفِّذ اسْتِعْلَام إِسْ كْيُو إِل)
for game_title, total_sessions, avg_score in cursor.fetchall():  # Loop through each result row (نِلِفّ عَلَى كُلّ صَفّ نَاتِج)
    print(f"{game_title}: {total_sessions} sessions, avg score = {avg_score}")  # Print the summary line (نِطْبَع سَطْر الْمُلَخَّص)

conn.close()  # Close the database connection (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات)