import json  # Load the built-in JSON tool (هَاتِ أَدَاةَ الـ JSON الجَاهِزَةَ مَعَ بَايْثُون)
from pathlib import Path  # Load Path to handle file paths cleanly (هَاتِ Path عَشَانِ نِتْعَامَلْ مَعَ مَسَارَاتِ المِلَفَّاتِ بِنِظَامٍ)
import requests  # Load requests to talk to websites and APIs (هَاتِ مَكْتَبَةَ requests عَشَانِ نِكَلِّمِ المَوَاقِعَ وَنِجِيبِ بَيَانَاتٍ)

API_URL = (  # Start saving the API link in a constant variable (ابْدَأْ خَزِّنْ رَابِطَ الوَاجِهَةِ فِي مُتَغَيِّرٍ ثَابِتٍ)
    "https://api.worldbank.org/v2/country/WLD/indicator/SP.POP.TOTL"  # World Bank link for world population (رَابِطُ البَنْكِ الدَّوْلِيِّ لِسُكَّانِ العَالَمِ)
    "?format=json&per_page=100"  # Ask for JSON format and up to 100 rows (اطْلُبِ البَيَانَاتِ JSON وَلِحَدِّ مِئَةِ سَطْرٍ)
)  # Finish building the API URL string (اقْفِلِ السَّطْرَ بَعْدَ تَجْمِيعِ الرَّابِطِ)

CACHE_FILE = Path("data/world_population.json")  # Path where we save our backup file (مَكَانُ حِفْظِ النُّسْخَةِ الِاحْتِيَاطِيَّةِ عَلَى جِهَازِكَ)


def fetch_population(url: str = API_URL, cache_path: Path = CACHE_FILE) -> list[dict]:  # Define a function to fetch population data (عَرِّفْ دَالَّةً تَجِيبُ بَيَانَاتَ السُّكَّانِ)
    response = requests.get(url, timeout=15)  # Send a GET request and wait up to 15 seconds (ابْعَتْ طَلَبًا لِلرَّابِطِ وَاِسْتَنَّى لِحَدِّ خَمْسَ عَشْرَةَ ثَانِيَةً)
    response.raise_for_status()  # Crash loudly if the server returned an error (لوِ السِّيرْفِرْ رَدَّ بِخَطَأٍ اِضْرِبْ تَنْبِيهًا وَاقِفْ)

    payload = response.json()  # Convert the text reply into Python lists/dicts (حَوِّلْ رَدَّ السِّيرْفِرِ لِقَوَائِمَ وَقَوَامِيسَ بَايْثُون)
    records = payload[1]  # Grab the second item, which holds the actual rows (خُدِ العُنْصُرَ الثَّانِيَ لِأَنَّ فِيهِ البَيَانَاتِ الفِعْلِيَّةَ)

    cache_path.parent.mkdir(parents=True, exist_ok=True)  # Create the data folder if missing (اعْمَلْ فُولْدَرَ data لَوْ مَشْ مَوْجُودٌ)
    cache_path.write_text(json.dumps(records, indent=2), encoding="utf-8")  # Save pretty JSON to disk (احْفَظِ البَيَانَاتِ مُنَسَّقَةً فِي المِلَفِّ)
    return records  # Hand the records back to whoever called this function (ارْجِعِ البَيَانَاتِ لِلِّي نَادَى عَلَى الدَّالَّةِ)


if __name__ == "__main__":  # Run below only when executing this file directly (شَغِّلِ اللِّي تَحْتَ بَسْ لَوْ شَغَّلْتَ المِلَفَّ مُبَاشَرَةً)
    data = fetch_population()  # Call our fetch function and store results (نَادِ الدَّالَّةَ وَخَزِّنِ النَّتِيجَةَ)
    latest = data[0]  # Take the newest year entry from the list (خُدْ أَحْدَثَ سَنَةٍ مِنْ أَوَّلِ القَائِمَةِ)
    print(f"Latest year: {latest['date']} | Population: {latest['value']:,}")  # Print formatted year and population (اطْبَعْ آخِرَ سَنَةٍ وَعَدَدَ السُّكَّانِ بِفَوَاصِلَ)
