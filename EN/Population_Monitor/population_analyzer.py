import json  # Import json to read our saved backup file (هَاتِ json عَشَانِ نَقْرَأْ مِلَفَّ البَيَانَاتِ المَحْفُوظَ)
from pathlib import Path  # Import Path for clean file locations (هَاتِ Path عَشَانِ نِكْتِبْ مَسَارَ المِلَفِّ بِشَكْلٍ نَظِيفٍ)
import pandas as pd  # Import pandas for tables and math analysis (هَاتِ مَكْتَبَةَ pandas عَشَانِ الجَدَاوِلُ وَالحِسَابَاتُ)

CACHE_FILE = Path("data/world_population.json")  # Point to the JSON file created in Milestone 1 (شَاوِرْ عَلَى مِلَفِّ الـ JSON اللِّي عَمَلْنَاهُ فِي المَرْحَلَةِ الأُولَى)


def load_population_df(cache_path: Path = CACHE_FILE) -> pd.DataFrame:  # Load and clean the cached records into a DataFrame (حَمِّلِ البَيَانَاتِ وَنَظِّفْهَا فِي جَدْوَلِ pandas)
    raw_records = json.loads(cache_path.read_text(encoding="utf-8"))  # Read JSON text and turn it into Python data (اقْرَأِ المِلَفَّ وَحَوِّلْهُ لِبَيَانَاتٍ يَفْهَمْهَا بَايْثُون)
    df = pd.DataFrame(raw_records)  # Build a table from the list of dictionaries (اعْمَلْ جَدْوَلًا مِنْ قَائِمَةِ القَوَامِيسِ دِي)

    df["year"] = pd.to_numeric(df["date"], errors="coerce")  # Convert text years like "2024" into numbers (حَوِّلِ السِّنِينَ مِنْ نَصٍّ لِأَرْقَامٍ)
    df["population"] = pd.to_numeric(df["value"], errors="coerce")  # Convert population counts into numbers (حَوِّلْ عَدَدَ السُّكَّانِ لِأَرْقَامٍ)

    df = df.dropna(subset=["year", "population"]).copy()  # Drop rows missing a year or population (امْسَحِ الصُّفُوفَ اللِّي نَاقِصْهَا سَنَةٌ أَوْ عَدَدُ سُكَّانٍ)
    df["year"] = df["year"].astype(int)  # Store year as a clean whole integer (خَلِّي السَّنَةَ رَقْمًا صَحِيحًا مِنْ غَيْرِ كُسُورٍ)
    df = df.sort_values("year").reset_index(drop=True)  # Sort oldest to newest and reset row numbers (رَتِّبِ الجَدْوَلَ مِنَ الأَقْدَمِ لِلْأَحْدَثِ وَظَبِّطِ التَّرْقِيمَ)

    df["yoy_change"] = df["population"].diff()  # Compute raw population jump from previous year (احْسِبِ الفَرْقَ فِي عَدَدِ السُّكَّانِ عَنْ السَّنَةِ اللِّي قَبْلَهَا)
    df["yoy_pct"] = df["population"].pct_change() * 100  # Compute percentage growth rate per year (احْسِبْ نِسْبَةَ الزِّيَادَةِ المِئَوِيَّةِ كُلَّ سَنَةٍ)
    df["decade"] = (df["year"] // 10) * 10  # Group years into decades like 1990, 2000, 2010 (قَسِّمِ السِّنِينَ لِعُقُودٍ زَيِّ 1990 وَ2000 وَ2010)
    return df[["year", "decade", "population", "yoy_change", "yoy_pct"]]  # Keep only the useful analysis columns (خَلِّي الأَعْمِدَةَ المُهِمَّةَ بَسْ فِي الجَدْوَلِ)


def summarize_population(df: pd.DataFrame) -> dict:  # Build key summary metrics for reports and CLI output (طَلَّعْ مُلَخَّصًا بِأَهَمِّ الأَرْقَامِ لِلتَّقْرِيرِ)
    latest = df.iloc[-1]  # Grab the last row, which is the most recent year (خُدْ آخِرَ صَفٍّ لِأَنَّهُ أَحْدَثُ سَنَةٍ)
    earliest = df.iloc[0]  # Grab the first row, which is the oldest year (خُدْ أَوَّلَ صَفٍّ لِأَنَّهُ أَقْدَمُ سَنَةٍ)
    top_growth = df.dropna(subset=["yoy_pct"]).sort_values("yoy_pct", ascending=False).head(5)  # Pick top 5 fastest-growing years (هَاتْ أَعْلَى 5 سِنِينَ فِي نِسْبَةِ النُّمُوِّ)

    decade_summary = (  # Start building decade-level averages (ابْدَأْ احْسِبْ مُتَوَسِّطَاتِ كُلِّ عَقْدٍ)
        df.groupby("decade", as_index=False)  # Group rows by decade column (جَمِّعِ الصُّفُوفَ حَسَبَ العَقْدِ)
        .agg(  # Choose which aggregations to run per decade (حَدِّدِ الحِسَابَاتِ اللِّي هَتِتْعِمِلْ لِكُلِّ عَقْدٍ)
            start_pop=("population", "first"),  # Population at the start of the decade (عَدَدُ السُّكَّانِ فِي أَوَّلِ العَقْدِ)
            end_pop=("population", "last"),  # Population at the end of the decade (عَدَدُ السُّكَّانِ فِي آخِرِ العَقْدِ)
            avg_yoy_pct=("yoy_pct", "mean"),  # Average annual growth rate in that decade (مُتَوَسِّطُ النُّمُوِّ السَّنَوِيِّ جُوَّا العَقْدِ)
        )  # Finish aggregation definition (اقْفِلْ تَعْرِيفَ الحِسَابَاتِ)
    )  # Finish decade_summary DataFrame (اقْفِلْ جَدْوَلَ مُلَخَّصِ العُقُودِ)

    return {  # Return a clean dictionary of results (ارْجِعْ قَامُوسًا مُنَظَّمًا فِيهِ النَّتَائِجُ)
        "range": f"{earliest['year']}-{latest['year']}",  # Store full year span string (خَزِّنْ مَدَى السِّنِينَ كَنَصٍّ)
        "total_gain": int(latest["population"] - earliest["population"]),  # Total people added across dataset (إِجْمَالِي الزِّيَادَةِ السُّكَّانِيَّةِ طُولَ الفَتْرَةِ)
        "latest_yoy_pct": round(float(latest["yoy_pct"]), 3),  # Latest annual percentage growth rounded (آخِرُ نِسْبَةُ نُمُوٍّ سَنَوِيٍّ مُقَرَّبَةً)
        "top_growth_years": top_growth[["year", "yoy_pct"]].to_dict(orient="records"),  # Convert top 5 rows to simple list of dicts (حَوِّلْ أَعْلَى 5 سِنِينَ لِقَائِمَةٍ بَسِيطَةٍ)
        "decade_summary": decade_summary.to_dict(orient="records"),  # Convert decade table to list of dicts (حَوِّلْ جَدْوَلَ العُقُودِ لِقَائِمَةٍ بَسِيطَةٍ)
    }  # End return dictionary (اقْفِلْ قَامُوسَ النَّتَائِجِ)


if __name__ == "__main__":  # Execute preview only when running this script directly (شَغِّلِ المُعَايَنَةَ بَسْ لَوْ شَغَّلْتَ المِلَفَّ مُبَاشَرَةً)
    df = load_population_df()  # Load and clean the DataFrame (حَمِّلِ الجَدْوَلَ وَنَظِّفْهُ)
    summary = summarize_population(df)  # Compute summary statistics (احْسِبِ الإِحْصَاءَاتِ المُلَخَّصَةَ)
    print(f"Range: {summary['range']} | Total gain: {summary['total_gain']:,}")  # Print span and total gain (اطْبَعِ الفَتْرَةَ وَإِجْمَالِي الزِّيَادَةِ)
    print(f"Latest YoY %: {summary['latest_yoy_pct']}%")  # Print latest yearly percentage (اطْبَعْ آخِرَ نِسْبَةَ نُمُوٍّ سَنَوِيٍّ)
    print("Top 5 growth years:", summary["top_growth_years"])  # Print fastest-growing years (اطْبَعْ أَسْرَعَ 5 سِنِينَ نُمُوًّا)
