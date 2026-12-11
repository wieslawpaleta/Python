# File: quality_checks.py (الْمَلَفّ: quality_checks.py)
def run_quality_checks(cursor):  # Define a function that runs SQL data quality checks and raises an error if any fail (نِعْمَل دَالَّة بْتِشَغَّل فُحُوصَات جَوْدَة الْبَيَانَات وَتِرْمِي خَطَأ لَو فِي حَاجَة بَايْظَة)
    fact_count = cursor.execute("SELECT COUNT(*) FROM fact_sessions").fetchone()[0]  # Count how many rows are inside fact_sessions (نِعِدّ كَم صَفّ مَوْجُود جُوَّة fact_sessions)
    if fact_count == 0:  # Make sure fact_sessions is not completely empty (نِتْأَكَّد إِنّ fact_sessions مِش فَاضِي خَالِص)
        raise RuntimeError("Quality check failed: fact_sessions is empty.")  # Stop the pipeline loudly if fact_sessions has zero rows (نِوَقَّف خَطّ الْبَيَانَات بِخَطَأ وَاضِح لَو مَا فِيهْش صُفُوف)

    bad_fact_rows = cursor.execute("""
    SELECT COUNT(*)
    FROM fact_sessions
    WHERE duration_minutes <= 0 OR score < 0
    """).fetchone()[0]  # Count any fact rows that slipped through with invalid duration or negative score (نِعِدّ أَيّ صُفُوف فِي الْحَقَائِق عَدَّت بِمُدَّة غَلَط أَو نِقَاط سَالِبَة)
    if bad_fact_rows > 0:  # Fail if any invalid rows exist in fact_sessions (نِفْشِل لَو فِي أَيّ صُفُوف غَلَط فِي fact_sessions)
        raise RuntimeError(f"Quality check failed: found {bad_fact_rows} invalid rows in fact_sessions.")  # Raise an error showing how many bad rows were found (نِرْمِي خَطَأ يِقُول كَم صَفّ غَلَط اِتْلَقَى)

    orphan_rows = cursor.execute("""
    SELECT COUNT(*)
    FROM fact_sessions f
    LEFT JOIN dim_players p ON f.player_id = p.player_id
    LEFT JOIN dim_games g ON f.game_id = g.game_id
    WHERE p.player_id IS NULL OR g.game_id IS NULL
    """).fetchone()[0]  # Check for any fact rows missing a matching player or game dimension row (نِتْأَكَّد إِنّ مَا فِيش صَفّ حَقَائِق نَاقِص لُه لَاعِب أَو لُعْبَة فِي الْأَبْعَاد)
    if orphan_rows > 0:  # Fail if any foreign key has no matching dimension record (نِفْشِل لَو فِي مِفْتَاح أَجْنَبِي مَا لُوش مُقَابِل فِي الْأَبْعَاد)
        raise RuntimeError(f"Quality check failed: found {orphan_rows} orphan rows in fact_sessions.")  # Raise an error if orphan rows exist (نِرْمِي خَطَأ لَو فِي صُفُوف يَتِيمَة مِش مَرْبُوطَة)