import sqlite3  # Bring in sqlite3 so we can run SQL commands in Python (نِجِيب مَكْتَبَة sqlite3 عَشَان نِشَغَّل أَوَامِر إِسْ كْيُو إِل جُوَّة بَايْثُون)

conn = sqlite3.connect(":memory:")  # Open a temporary database in memory for this test (نِفْتَح قَاعِدَة بَيَانَات مُؤَقَّتَة فِي الرَّام لِلِاخْتِبَار دَا)
cursor = conn.cursor()  # Create a cursor to send SQL statements (نِعْمَل مُؤَشِّر عَشَان نِبْعَت جُمَل إِسْ كْيُو إِل)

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
""")  # Create raw and staging tables, with session_id set as PRIMARY KEY in staging (نِعْمَل جَدْوَل الْخَام وَالتَّجْهِيز وَنَخَلِّي رَقْم الْجَلْسَة مِفْتَاح أَسَاسِي فِي التَّجْهِيز)

batch = [
    ("S-101", "Liam", "Dungeon Rush", 45, 1200),
    ("S-102", "Maya", "Dungeon Rush", 30, 950),
    ("S-101", "Liam", "Dungeon Rush", 45, 1200),
]  # Sample batch that already contains a duplicate S-101 row (دُفْعَة تَجْرِيبِيَّة فِيهَا صَفّ مِتْكَرِّر بِالْفِعْل لِلْجَلْسَة S-101)


def run_pipeline(records):  # Define a function that runs the pipeline cleanly from a list of records (نِعْمَل دَالَّة بْتِشَغَّل خَطّ الْبَيَانَات بِنَظَام مِن قَايْمَة سِجِلَّات)
    cursor.executemany(
        "INSERT INTO raw_game_sessions VALUES (?, ?, ?, ?, ?)",
        records,
    )  # Append incoming records to raw_game_sessions so we keep an audit log of arrivals (نِضِيف السِّجِلَّات الْوَارِدَة لِلْخَام عَشَان يِفْضَل سِجِلّ لِكُلّ حَاجَة وَصَلَت)

    for session_id, player_name, game_title, duration_minutes, score in records:  # Loop through every incoming record in this batch (نِلِفّ عَلَى كُلّ سِجِلّ وَاصِل فِي الدُّفْعَة دِي)
        if duration_minutes > 0 and score >= 0:  # Keep only rows with valid positive duration and non-negative score (نِخْتَار بِس الصُّفُوف الَّلِي مُدَّتْهَا مُوجَبَة وَنِقَاطْهَا مِش سَالِبَة)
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
            )  # Insert new sessions or refresh existing ones if session_id already exists (نِدَخِّل الْجَلَسَات الْجَدِيدَة أَو نِحَدِّث الْقَدِيمَة لَو رَقْم الْجَلْسَة مَوْجُود قَبْل كِدَه)

    cursor.executescript("""
    DROP TABLE IF EXISTS gold_game_metrics;

    CREATE TABLE gold_game_metrics AS
    SELECT
        game_title,
        COUNT(*) AS session_count,
        SUM(score) AS total_score
    FROM staging_sessions
    GROUP BY game_title;
    """)  # Rebuild gold_game_metrics cleanly every run so counts never double (نِعِيد بِنَاء جَدْوَل الْمَقَايِيس الذَّهَبِيَّة فِي كُلّ تَشْغِيل عَشَان الْعَدّ مَا يِتْضَاعَفْش)

    conn.commit()  # Save changes after this pipeline run finishes (نِحْفَظ التَّغْيِيرَات بَعْد مَا تِخْلَص لَفَّة خَطّ الْبَيَانَات)


run_pipeline(batch)  # Run the pipeline the first time with our batch (نِشَغَّل خَطّ الْبَيَانَات لِأَوَّل مَرَّة بِالدُّفْعَة)
run_pipeline(batch)  # Run the exact same batch a second time to test idempotency (نِشَغَّل نَفْس الدُّفْعَة تَانِي مَرَّة عَشَان نِخْتَبِر عَدَم التَّأَثُّر بِالتِّكْرَار)

print("Staging row count:", cursor.execute("SELECT COUNT(*) FROM staging_sessions").fetchone()[0])  # Show how many unique sessions are in staging (نِطْبَع كَم جَلْسَة فَرِيدَة مَوْجُودَة فِي جَدْوَل التَّجْهِيز)
for row in cursor.execute("SELECT * FROM gold_game_metrics"):  # Loop through the gold summary table rows (نِلِفّ عَلَى صُفُوف جَدْوَل الْمَقَايِيس الذَّهَبِيَّة)
    print("Gold row:", row)  # Print each aggregated game row (نِطْبَع كُلّ صَفّ مُجَمَّع لِلُّعْبَة)

conn.close()  # Close the database connection cleanly (نِقْفِل الِاتِّصَال بِقَاعِدَة الْبَيَانَات بِشَكْل سَلِيم)