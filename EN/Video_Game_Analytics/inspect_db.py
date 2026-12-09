# File: inspect_db.py (الْمَلَفّ: inspect_db.py)
from pathlib import Path  # Import Path to build a clean path to game_pipeline.db (نِجِيب Path عَشَان نِعْمَل مَسَار نَظِيف لِمَلَفّ قَاعِدَة الْبَيَانَات)
import sqlite3  # Import sqlite3 to query our saved SQLite database (نِجِيب sqlite3 عَشَان نِسْتَعْلِم مِن قَاعِدَة الْبَيَانَات الْمَحْفُوظَة)

db_path = Path(__file__).resolve().parent / "game_pipeline.db"  # Point to game_pipeline.db next to this script (نِحَدِّد مَكَان game_pipeline.db بِجِوَار السَّكْرِبْت دَا)
conn = sqlite3.connect(db_path)  # Connect to the existing database file on disk (نِتِّصِل بِمَلَفّ قَاعِدَة الْبَيَانَات الْمَوْجُود عَلَى الْجِهَاز)
cursor = conn.cursor()  # Create a cursor to run SQL queries (نِعْمَل مُؤَشِّر عَشَان نِنَفِّذ أَوَامِر إِسْ كْيُو إِل)

print("Staging rows:")  # Print header before showing clean staged sessions (نِطْبَع عُنْوَان قَبْل عَرْض الْجَلَسَات النَّظِيفَة)
for row in cursor.execute("SELECT * FROM staging_sessions"):  # Fetch every valid row from staging_sessions (نِسْحَب كُلّ صَفّ سَلِيم مِن جَدْوَل التَّجْهِيز)
    print(" ", row)  # Print each clean session row (نِطْبَع كُلّ صَفّ جَلْسَة نَظِيف)

print("Quarantined rows:")  # Print header before showing rejected rows (نِطْبَع عُنْوَان قَبْل عَرْض الصُّفُوف الْمَرْفُوضَة)
for row in cursor.execute("SELECT session_id, reject_reason FROM quarantine_sessions"):  # Fetch bad rows and why they were rejected (نِسْحَب الصُّفُوف الْغَلَط وَسَبَب رَفْضْهَا)
    print(" ", row)  # Print session ID and rejection reason (نِطْبَع رَقْم الْجَلْسَة وَسَبَب الرَّفْض)

conn.close()  # Close the database connection cleanly (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات بِشَكْل سَلِيم)