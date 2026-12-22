import json  # Import json to build fake World Bank API payloads (هَاتِ json عَشَانِ نَعْمِلْ بَيَانَاتٍ وَهْمِيَّةً شَبِيهَةً بِالْبَنْكِ الدَّوْلِيِّ)
from pathlib import Path  # Import Path for temporary test file paths (هَاتِ Path عَشَانِ مَسَارَاتِ مِلَفَّاتِ الِاخْتِبَارِ المُؤَقَّتَةِ)
import pytest  # Import pytest for fixtures and assertions (هَاتِ pytest عَشَانِ نِكْتِبِ الِاخْتِبَارَاتِ وَنِتَأَكَّدْ مِنَ النَّتَائِجِ)

import cli  # Import the CLI module to test subcommands (هَاتِ مِلَفَّ cli عَشَانِ نَخْتَبِرْ أَوَامِرَ التِّيرْمِنَالْ)
from population_analyzer import load_population_df, summarize_population  # Import Milestone 2 analysis functions (هَاتِ دَوَالَّ التَّحْلِيلِ مِنَ المَرْحَلَةِ الثَّانِيَةِ)
import population_fetcher  # Import fetcher module so we can monkeypatch requests.get (هَاتِ population_fetcher عَشَانِ نِغَيَّرْ requests.get أَثْنَاءَ الِاخْتِبَارِ)


class FakeResponse:  # Minimal mock response object for requests.get (كَلَاسٌ وَهْمِيٌّ يِقَلِّدْ رَدَّ السِّيرْفِرِ فِي الِاخْتِبَارِ)
    def __init__(self, payload: list) -> None:  # Store fake JSON payload on creation (خَزِّنِ البَيَانَاتِ الوَهْمِيَّةَ لَمَّا يِتْعِمِلِ الكَائِنُ)
        self._payload = payload  # Save payload privately inside the object (احْفَظِ البَيَانَاتِ جُوَّا الكَائِنِ)

    def raise_for_status(self) -> None:  # Pretend the HTTP request succeeded with 200 OK (اعْمِلْ نَفْسَكْ إِنَّ الطَّلَبَ نَجَحَ بِدُونِ أَخْطَاءٍ)
        return None  # Nothing to raise for a healthy mock response (مَا تِرْمِيشِ أَيَّ خَطَأٍ)

    def json(self) -> list:  # Return the stored payload like requests does (ارْجِعِ البَيَانَاتِ زَيِّ مَا requests.json() بِتِرْجَعْ)
        return self._payload  # Hand back the mock list (سَلِّمِ القَائِمَةَ الوَهْمِيَّةَ)


def test_fetch_population_caches_records(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:  # Test API caching (اخْتَبِرْ إِنَّ الجَلْبَ بِيِحْفَظِ البَيَانَاتِ فِي الكَاشِ)
    sample_payload = [  # Build fake World Bank two-element response (اعْمِلْ رَدًّا وَهْمِيًّا مِنْ جُزْأَيْنِ زَيِّ البَنْكِ الدَّوْلِيِّ)
        {"page": 1},  # First element is metadata (العُنْصُرُ الأَوَّلُ مَعْلُومَاتٌ عَنِ الصَّفْحَةِ)
        [  # Second element holds actual population records (العُنْصُرُ الثَّانِي فِيهِ سِجِلَّاتُ السُّكَّانِ)
            {"date": "2023", "value": 8000000000},  # Sample 2023 row (سَطْرُ مِثَالٍ لِسَنَةِ 2023)
            {"date": "2022", "value": 7900000000},  # Sample 2022 row (سَطْرُ مِثَالٍ لِسَنَةِ 2022)
        ],  # Finish records list (اقْفِلْ قَائِمَةَ السِّجِلَّاتِ)
    ]  # Finish fake payload (اقْفِلِ البَيَانَاتِ الوَهْمِيَّةَ)

    def fake_get(url: str, timeout: int = 15) -> FakeResponse:  # Replacement for requests.get (دَالَّةٌ بَدِيلَةٌ لِـ requests.get مَا تِطْلَعْشِ لِلنِّتِّ)
        assert "SP.POP.TOTL" in url  # Confirm expected World Bank indicator is requested (اتْأَكَّدْ إِنَّ الرَّابِطَ فِيهِ كُودَ السُّكَّانِ)
        assert timeout == 15  # Confirm timeout argument was passed (اتْأَكَّدْ إِنَّ مُهْلَةَ الِانْتِظَارِ 15 ثَانِيَةً)
        return FakeResponse(sample_payload)  # Return fake response object (ارْجِعِ الرَّدَّ الوَهْمِيَّ)

    monkeypatch.setattr(population_fetcher.requests, "get", fake_get)  # Swap real requests.get with fake_get (بَدِّلْ requests.get الحَقِيقِيَّةَ بِالدَّالَّةِ الوَهْمِيَّةِ)
    cache_file = tmp_path / "world_population.json"  # Temporary cache path cleaned up automatically (مَسَارُ كَاشٍ مُؤَقَّتٍ يِتْمَسَحْ لِوَحْدِهِ بَعْدَ الِاخْتِبَارِ)

    records = population_fetcher.fetch_population(cache_path=cache_file)  # Run fetcher against temp path (شَغِّلِ الجَلْبَ عَلَى المَسَارِ المُؤَقَّتِ)
    assert len(records) == 2  # Confirm both rows were returned (اتْأَكَّدْ إِنَّ السَّطْرَيْنِ رِجِعُوا)
    assert cache_file.exists()  # Confirm cache file was written to disk (اتْأَكَّدْ إِنَّ مِلَفَّ الكَاشِ اتْعَمَلَ)


def test_analyzer_cleans_sorts_and_summarizes(tmp_path: Path) -> None:  # Test DataFrame cleaning and growth math (اخْتَبِرْ تَنْظِيفَ الجَدْوَلِ وَحِسَابَ النُّمُوِّ)
    cache_file = tmp_path / "pop.json"  # Path for test JSON input (مَسَارُ مِلَفِّ الـ JSON لِلِاخْتِبَارِ)
    rows = [  # Unsorted rows plus one broken row to test cleaning (سُطُورٌ مِشْ مُرَتَّبَةٌ وَمَعَاهَا سَطْرٌ نَاقِصٌ لِاخْتِبَارِ التَّنْظِيفِ)
        {"date": "2022", "value": 200},  # 2022 sample (مِثَالُ 2022)
        {"date": "invalid", "value": 999},  # Bad year should be dropped (السَّنَةُ الغَلَطُ لَازِمْ تِتْمَسِحْ)
        {"date": "2020", "value": 100},  # Oldest valid year (أَقْدَمُ سَنَةٍ صَحِيحَةٍ)
        {"date": "2021", "value": 150},  # Middle year: 50% jump from 100 (السَّنَةُ الوُسْطَى: زِيَادَةُ 50% عَنْ 100)
    ]  # Finish test rows (اقْفِلْ سُطُورَ الِاخْتِبَارِ)
    cache_file.write_text(json.dumps(rows), encoding="utf-8")  # Write JSON to temp file (اكْتُبِ الـ JSON فِي المِلَفِّ المُؤَقَّتِ)

    df = load_population_df(cache_file)  # Load and clean DataFrame (حَمِّلِ الجَدْوَلَ وَنَظِّفْهُ)
    assert list(df["year"]) == [2020, 2021, 2022]  # Verify bad row dropped and order sorted (اتْأَكَّدْ مِنَ الحَذْفِ وَالتَّرْتِيبِ)
    assert df.loc[df["year"] == 2021, "yoy_pct"].iloc[0] == pytest.approx(50.0)  # Verify 50% growth calculation (اتْأَكَّدْ إِنَّ النِّسْبَةَ 50%)

    summary = summarize_population(df)  # Compute summary dictionary (احْسِبْ مُلَخَّصَ الإِحْصَاءَاتِ)
    assert summary["range"] == "2020-2022"  # Check formatted year range (اتْأَكَّدْ مِنْ مَدَى السِّنِينَ)
    assert summary["total_gain"] == 100  # Check 200 - 100 gain (اتْأَكَّدْ مِنْ إِجْمَالِي الزِّيَادَةِ)


def test_cli_pipeline_creates_report_and_charts(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:  # Test full CLI pipeline (اخْتَبِرْ أَمْرَ pipeline بِالكَامِلِ)
    sample_payload = [  # Fake multi-year API payload for chart rendering (بَيَانَاتٌ وَهْمِيَّةٌ لِكَمْ سَنَةٍ عَشَانِ الرَّسْمُ يِنْجَحْ)
        {"page": 1},  # Mock metadata header (مَعْلُومَاتٌ وَهْمِيَّةٌ)
        [  # Population rows across four years (سُطُورُ سُكَّانٍ لِأَرْبَعِ سِنِينَ)
            {"date": "2020", "value": 1000000000},  # 2020 value (قِيمَةُ 2020)
            {"date": "2021", "value": 1020000000},  # 2021 value (قِيمَةُ 2021)
            {"date": "2022", "value": 1040000000},  # 2022 value (قِيمَةُ 2022)
            {"date": "2023", "value": 1060000000},  # 2023 value (قِيمَةُ 2023)
        ],  # End records list (اقْفِلِ السِّجِلَّاتِ)
    ]  # End payload (اقْفِلِ البَيَانَاتِ)
    monkeypatch.setattr(population_fetcher.requests, "get", lambda url, timeout=15: FakeResponse(sample_payload))  # Mock network call (عَطِّلِ النِّتَّ بِرَدٍّ وَهْمِيٍّ)

    cache_file = tmp_path / "cache.json"  # Temp cache path (مَسَارُ كَاشٍ مُؤَقَّتٍ)
    out_dir = tmp_path / "reports"  # Temp reports directory (فُولْدَرُ تَقَارِيرَ مُؤَقَّتٍ)

    cli.main(["pipeline", "--cache", str(cache_file), "--output-dir", str(out_dir)])  # Run CLI pipeline end-to-end (شَغِّلْ أَمْرَ pipeline بِالكَامِلِ)

    assert (out_dir / "population_curve.png").exists()  # Verify population curve chart created (اتْأَكَّدْ إِنَّ صُورَةَ المُنْحَنَى اتْعَمَلَتْ)
    assert (out_dir / "yoy_growth.png").exists()  # Verify YoY growth chart created (اتْأَكَّدْ إِنَّ صُورَةَ النُّمُوِّ اتْعَمَلَتْ)
    report_file = out_dir / "population_report.md"  # Path to generated report (مَسَارُ التَّقْرِيرِ النِّهَائِيِّ)
    assert report_file.exists()  # Verify Markdown report exists (اتْأَكَّدْ إِنَّ مِلَفَّ التَّقْرِيرِ مَوْجُودٌ)
    assert "Global Population Pulse Report" in report_file.read_text(encoding="utf-8")  # Confirm report content (اتْأَكَّدْ مِنْ مُحْتَوَى التَّقْرِيرِ)
