# Global Population Pulse / نَبْضُ سُكَّانِ العَالَمِ

---

## English

A Python portfolio project that monitors global human population changes using real-world data from the **World Bank Indicators API** (`SP.POP.TOTL`). It fetches and caches the data, analyzes growth trends with `pandas`, generates `matplotlib` charts and a Markdown report, and includes a clean CLI and `pytest` unit tests.

### Project Structure

```text
Population_Monitor/
├── cli.py                        # Command-line interface for all stages
├── population_fetcher.py         # Fetches and caches World Bank JSON data
├── population_analyzer.py        # Cleans data and computes YoY & decade stats
├── population_reporter.py        # Generates PNG charts and Markdown report
├── test_population_pipeline.py   # Isolated pytest unit tests
├── data/
│   └── world_population.json     # Cached API response
└── reports/
    ├── population_curve.png      # Total world population chart
    ├── yoy_growth.png            # Year-over-year growth rate chart
    └── population_report.md      # Generated summary report
```

### Requirements

Install the required Python packages:

```bash
pip install requests pandas matplotlib pytest
```

### Usage

Run the full pipeline or individual stages from the terminal:

```bash
# Run everything (fetch -> analyze -> report)
python cli.py pipeline

# Run individual commands
python cli.py fetch
python cli.py analyze
python cli.py report
```

### Running Tests

Verify the fetcher, analyzer, and CLI locally without hitting the live API:

```bash
pytest -q
```

---

## العربية (بِالتَّشْكِيلِ الكَامِلِ)

مَشْرُوعٌ بِبَايْثُون لِمَلَفِّ الأَعْمَالِ يُرَاقِبُ تَغَيُّرَاتِ عَدَدِ سُكَّانِ العَالَمِ بِاسْتِخْدَامِ بَيَانَاتٍ حَقِيقِيَّةٍ مِنْ **وَاجِهَةِ بَيَانَاتِ البَنْكِ الدَّوْلِيِّ** (`SP.POP.TOTL`). يَقُومُ المَشْرُوعُ بِجَلْبِ البَيَانَاتِ وَحِفْظِهَا مُؤَقَّتًا، وَتَحْلِيلِ اتِّجَاهَاتِ النُّمُوِّ بِاسْتِخْدَامِ `pandas`، وَإِنْشَاءِ رُسُومٍ بَيَانِيَّةٍ بِـ `matplotlib` وَتَقْرِيرٍ بِصِيغَةِ Markdown، كَمَا يَضُمُّ وَاجِهَةَ أَوَامِرَ (CLI) مُنَظَّمَةً وَاخْتِبَارَاتِ وَحْدَةٍ بِـ `pytest`.

### هَيْكَلُ المَشْرُوعِ

```text
Population_Monitor/
├── cli.py                        # وَاجِهَةُ سَطْرِ الأَوَامِرِ لِكُلِّ المَرَاحِلِ
├── population_fetcher.py         # جَلْبُ وَحِفْظُ بَيَانَاتِ البَنْكِ الدَّوْلِيِّ JSON
├── population_analyzer.py        # تَنْظِيفُ البَيَانَاتِ وَحِسَابُ النُّمُوِّ السَّنَوِيِّ وَالعَشْرِيِّ
├── population_reporter.py        # إِنْشَاءُ الصُّوَرِ البَيَانِيَّةِ وَتَقْرِيرِ Markdown
├── test_population_pipeline.py   # اخْتِبَارَاتُ وَحْدَةٍ مَعْزُولَةٌ بِـ pytest
├── data/
│   └── world_population.json     # نُسْخَةُ البَيَانَاتِ المَحْفُوظَةُ مُؤَقَّتًا
└── reports/
    ├── population_curve.png      # مُخَطَّطُ إِجْمَالِيِّ سُكَّانِ العَالَمِ
    ├── yoy_growth.png            # مُخَطَّطُ نِسْبَةِ النُّمُوِّ السَّنَوِيِّ
    └── population_report.md      # التَّقْرِيرُ المُلَخَّصُ النَّاتِجُ
```

### المُتَطَلَّبَاتُ

ثَبِّتْ مَكْتَبَاتِ بَايْثُون المَطْلُوبَةَ:

```bash
pip install requests pandas matplotlib pytest
```

### طَرِيقَةُ الِاسْتِخْدَامِ

شَغِّلِ المَسَارَ الكَامِلَ أَوْ كُلَّ مَرْحَلَةٍ عَلَى حِدَةٍ مِنَ التِّيرْمِنَالْ:

```bash
# تَشْغِيلُ كُلِّ شَيْءٍ (جَلْبُ <- تَحْلِيلُ <- تَقْرِيرُ)
python cli.py pipeline

# تَشْغِيلُ الأَوَامِرِ الفَرْدِيَّةِ
python cli.py fetch
python cli.py analyze
python cli.py report
```

### تَشْغِيلُ الِاخْتِبَارَاتِ

تَأَكَّدْ مِنْ سَلَامَةِ الجَلْبِ وَالتَّحْلِيلِ وَالـ CLI مَحَلِّيًّا بِدُونِ الِاتِّصَالِ بِالوَاجِهَةِ الحَقِيقِيَّةِ:

```bash
pytest -q
```