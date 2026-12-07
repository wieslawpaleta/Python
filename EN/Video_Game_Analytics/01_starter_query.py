import sqlite3  # Bring in Python's built-in SQLite tool so we can talk to a local database (نَجِيبُ أَدَاةَ إِسْ كْيُو إِل الْمُدْمَجَةَ فِي بَايْثُون عَشَان نِقْدِر نِتْكَلِّم مَع قَاعِدَة بَيَانَات مَحَلِّيَّة)

conn = sqlite3.connect(":memory:")  # Create a temporary database in RAM that disappears when the script finishes (نِعْمَل قَاعِدَة بَيَانَات مُؤَقَّتَة فِي الذَّاكِرَة بِتِخْتَفِي لَمَّا الْكُود يِخْلَص)
cursor = conn.cursor()  # Create a cursor object, which is like a remote control to send SQL commands (نِعْمَل كَائِن مُؤَشِّر زَيْ رِيمُوت كُنْتْرُول عَشَان نِبْعَت أَوَامِر إِسْ كْيُو إِل)

cursor.execute("""
CREATE TABLE game_sessions (
    session_id INTEGER PRIMARY KEY,
    player_name TEXT NOT NULL,
    game_title TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL,
    score INTEGER NOT NULL
)
""")  # Run a SQL command to build a table for storing play sessions and scores (نِنَفِّذ أَمْر إِسْ كْيُو إِل لِبِنَاء جَدْوَل لِتَخْزِين جَلَسَات اللَّعِب وَالنِّقَاط)

sample_sessions = [
    ("Liam", "Dungeon Rush", 45, 1200),
    ("Maya", "Dungeon Rush", 30, 950),
    ("Liam", "Star Kart", 20, 600),
    ("Zara", "Dungeon Rush", 60, 1850),
]  # Prepare a list of fake play sessions to test our table (نِجَهِّز قَائِمَة جَلَسَات لَعِب تَجْرِيبِيَّة عَشَان نِخْتَبِر الْجَدْوَل)

cursor.executemany(
    "INSERT INTO game_sessions (player_name, game_title, duration_minutes, score) VALUES (?, ?, ?, ?)",
    sample_sessions,
)  # Insert all sample rows safely using placeholders (?) to prevent SQL injection (نِدَخِّل كُلّ صُفُوف التَّجْرِبَة بِأَمَان بِاسْتِخْدَام عَلَامَات الِاسْتِفْهَام عَشَان نِحْمِي الْقَاعِدَة)
conn.commit()  # Save the inserted rows permanently into the current database connection (نِحْفَظ الصُّفُوف الَّلِي دَخَلَت بِشَكْل ثَابِت فِي الِاتِّصَال الْحَالِي لِقَاعِدَة الْبَيَانَات)

query = """
SELECT
    game_title,
    COUNT(*) AS total_sessions,
    ROUND(AVG(score), 1) AS avg_score
FROM game_sessions
GROUP BY game_title
ORDER BY avg_score DESC
"""  # Write a SQL query that groups sessions by game, counts them, and calculates average score (نِكْتِب اسْتِعْلَام إِسْ كْيُو إِل بِيِجَمَّع الْجَلَسَات حَسَب اللُّعْبَة وَيِعِدَّهَا وَيِحْسِب مُتَوَسِّط النِّقَاط)

cursor.execute(query)  # Send the SELECT query to the database to run it (نِبْعَت اسْتِعْلَام الِاخْتِيَار لِقَاعِدَة الْبَيَانَات عَشَان يِتْنَفِّذ)
rows = cursor.fetchall()  # Grab all resulting rows from the query back into Python (نِسْحَب كُلّ الصُّفُوف النَّاتِجَة مِن الِاسْتِعْلَام وَنِرَجَّعْهَا لِبَايْثُون)

for game_title, total_sessions, avg_score in rows:  # Loop through each result tuple and unpack its three values (نِلِفّ عَلَى كُلّ نَتِيجَة وَنِفْصِل قِيَمْهَا التَّلَاتَة)
    print(f"{game_title}: {total_sessions} sessions, avg score = {avg_score}")  # Print a clean summary line for each game (نِطْبَع سَطْر مُلَخَّص نَظِيف لِكُلّ لُعْبَة)

conn.close()  # Close the database connection so resources are freed cleanly (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات عَشَان تِتْفَضَّى الْمَوَارِد بِشَكْل سَلِيم)