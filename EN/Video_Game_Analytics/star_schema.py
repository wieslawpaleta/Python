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