import argparse  # Import argparse to parse terminal commands and flags (هَاتِ argparse عَشَانِ نِفْهَمْ أَوَامِرَ التِّيرْمِنَالْ وَالخِيَارَاتِ)
from pathlib import Path  # Import Path for clean file and folder paths (هَاتِ Path عَشَانِ نِتْعَامَلْ مَعَ المَسَارَاتِ بِنِظَامٍ)

from population_analyzer import load_population_df, summarize_population  # Reuse Milestone 2 analytics (هَاتِ دَوَالَّ التَّحْلِيلِ مِنَ المَرْحَلَةِ الثَّانِيَةِ)
from population_fetcher import CACHE_FILE, fetch_population  # Reuse Milestone 1 fetcher and default path (هَاتِ دَالَّةَ الجَلْبِ وَمَسَارَ الكَاشِ مِنَ المَرْحَلَةِ الأُولَى)
from population_reporter import (  # Reuse Milestone 3 chart and report builders (هَاتِ دَوَالَّ الرَّسْمِ وَالتَّقْرِيرِ مِنَ المَرْحَلَةِ الثَّالِثَةِ)
    REPORTS_DIR,  # Default folder for generated reports (الفُولْدَرُ الِافْتِرَاضِيُّ لِلتَّقَارِيرِ)
    build_markdown_report,  # Function that writes Markdown summary (الدَّالَّةُ اللِّي تِكْتِبْ تَقْرِيرَ Markdown)
    plot_population_curve,  # Function that saves population curve PNG (الدَّالَّةُ اللِّي تِرْسُمْ مُنْحَنَى السُّكَّانِ)
    plot_yoy_growth,  # Function that saves YoY growth PNG (الدَّالَّةُ اللِّي تِرْسُمْ نِسْبَةَ النُّمُوِّ)
)  # Finish importing reporter helpers (اقْفِلْ اسْتِيرَادَ دَوَالِّ التَّقْرِيرِ)


def cmd_fetch(args: argparse.Namespace) -> None:  # Handler for the fetch subcommand (الدَّالَّةُ اللِّي تِنَفِّذْ أَمْرَ fetch)
    records = fetch_population(cache_path=args.cache)  # Download and cache population records (هَاتِ البَيَانَاتِ وَاحْفَظْهَا فِي الكَاشِ)
    print(f"Fetched {len(records)} records -> {args.cache}")  # Print count and saved file location (اطْبَعْ عَدَدَ السِّجِلَّاتِ وَمَكَانَ الحِفْظِ)


def cmd_analyze(args: argparse.Namespace) -> None:  # Handler for the analyze subcommand (الدَّالَّةُ اللِّي تِنَفِّذْ أَمْرَ analyze)
    df = load_population_df(args.cache)  # Load cleaned DataFrame from cache (حَمِّلِ الجَدْوَلَ النَّظِيفَ مِنَ الكَاشِ)
    summary = summarize_population(df)  # Compute headline statistics (احْسِبِ الإِحْصَاءَاتِ الرَّئِيسِيَّةَ)
    print(f"Range: {summary['range']} | Total gain: {summary['total_gain']:,}")  # Print year range and gain (اطْبَعِ الفَتْرَةَ وَإِجْمَالِيَّ الزِّيَادَةِ)
    print(f"Latest YoY growth: {summary['latest_yoy_pct']}%")  # Print latest yearly percentage (اطْبَعْ آخِرَ نِسْبَةَ نُمُوٍّ سَنَوِيٍّ)


def cmd_report(args: argparse.Namespace) -> None:  # Handler for the report subcommand (الدَّالَّةُ اللِّي تِنَفِّذْ أَمْرَ report)
    df = load_population_df(args.cache)  # Load cleaned DataFrame from cache (حَمِّلِ الجَدْوَلَ النَّظِيفَ مِنَ الكَاشِ)
    summary = summarize_population(df)  # Compute summary statistics (احْسِبِ المُلَخَّصَ الإِحْصَائِيَّ)
    curve_path = plot_population_curve(df, output_dir=args.output_dir)  # Save curve PNG (احْفَظْ صُورَةَ المُنْحَنَى)
    growth_path = plot_yoy_growth(df, output_dir=args.output_dir)  # Save growth PNG (احْفَظْ صُورَةَ النُّمُوِّ)
    report_path = build_markdown_report(summary, curve_path, growth_path, output_dir=args.output_dir)  # Write report (اكْتُبِ التَّقْرِيرَ)
    print(f"Report written -> {report_path}")  # Print final report path (اطْبَعْ مَسَارَ التَّقْرِيرِ النِّهَائِيِّ)


def cmd_pipeline(args: argparse.Namespace) -> None:  # Handler for running all stages in order (الدَّالَّةُ اللِّي تِشَغِّلْ كُلَّ المَرَاحِلِ وَرَاءَ بَعْضِ)
    cmd_fetch(args)  # Step 1: fetch and cache data (الخُطْوَةُ الأُولَى: جَلْبُ البَيَانَاتِ)
    cmd_analyze(args)  # Step 2: print analysis summary (الخُطْوَةُ الثَّانِيَةُ: طِبَاعَةُ التَّحْلِيلِ)
    cmd_report(args)  # Step 3: generate charts and report (الخُطْوَةُ الثَّالِثَةُ: عَمَلُ الرُّسُومِ وَالتَّقْرِيرِ)


def build_parser() -> argparse.ArgumentParser:  # Construct CLI parser and subcommands (ابْنِ قَارِئَ الأَوَامِرِ وَالأَوَامِرَ الفَرْعِيَّةَ)
    parser = argparse.ArgumentParser(description="Global Population Pulse CLI")  # Create main CLI parser (اعْمَلْ أَدَاةَ الأَوَامِرِ الرَّئِيسِيَّةَ)
    subparsers = parser.add_subparsers(dest="command", required=True)  # Require one subcommand like fetch or pipeline (خَلِّي اخْتِيَارَ أَمْرٍ فَرْعِيٍّ إِجْبَارِيًّا)

    fetch_p = subparsers.add_parser("fetch", help="Fetch and cache population JSON")  # Register fetch command (سَجِّلْ أَمْرَ fetch)
    fetch_p.add_argument("--cache", type=Path, default=CACHE_FILE, help="Cache JSON path")  # Optional cache path flag (خِيَارُ مَسَارِ الكَاشِ)
    fetch_p.set_defaults(func=cmd_fetch)  # Attach cmd_fetch handler (ارْبُطِ الأَمْرَ بِدَالَّةِ cmd_fetch)

    analyze_p = subparsers.add_parser("analyze", help="Print summary statistics")  # Register analyze command (سَجِّلْ أَمْرَ analyze)
    analyze_p.add_argument("--cache", type=Path, default=CACHE_FILE, help="Cache JSON path")  # Optional cache path flag (خِيَارُ مَسَارِ الكَاشِ)
    analyze_p.set_defaults(func=cmd_analyze)  # Attach cmd_analyze handler (ارْبُطِ الأَمْرَ بِدَالَّةِ cmd_analyze)

    report_p = subparsers.add_parser("report", help="Generate charts and Markdown report")  # Register report command (سَجِّلْ أَمْرَ report)
    report_p.add_argument("--cache", type=Path, default=CACHE_FILE, help="Cache JSON path")  # Optional cache path flag (خِيَارُ مَسَارِ الكَاشِ)
    report_p.add_argument("--output-dir", type=Path, default=REPORTS_DIR, help="Report output folder")  # Optional output folder flag (خِيَارُ فُولْدَرِ التَّقَارِيرِ)
    report_p.set_defaults(func=cmd_report)  # Attach cmd_report handler (ارْبُطِ الأَمْرَ بِدَالَّةِ cmd_report)

    pipe_p = subparsers.add_parser("pipeline", help="Run fetch, analyze, and report")  # Register pipeline command (سَجِّلْ أَمْرَ pipeline)
    pipe_p.add_argument("--cache", type=Path, default=CACHE_FILE, help="Cache JSON path")  # Optional cache path flag (خِيَارُ مَسَارِ الكَاشِ)
    pipe_p.add_argument("--output-dir", type=Path, default=REPORTS_DIR, help="Report output folder")  # Optional output folder flag (خِيَارُ فُولْدَرِ التَّقَارِيرِ)
    pipe_p.set_defaults(func=cmd_pipeline)  # Attach cmd_pipeline handler (ارْبُطِ الأَمْرَ بِدَالَّةِ cmd_pipeline)

    return parser  # Return the configured parser (ارْجِعْ أَدَاةَ الأَوَامِرِ بَعْدَ تَجْهِيزِهَا)


def main(argv: list[str] | None = None) -> None:  # Entry point testable from pytest or shell (نُقْطَةُ البِدَايَةِ لِلتَّشْغِيلِ أَوِ الِاخْتِبَارِ)
    parser = build_parser()  # Build the argument parser (ابْنِ قَارِئَ الأَوَامِرِ)
    args = parser.parse_args(argv)  # Parse provided arguments or sys.argv (اقْرَأِ الأَوَامِرَ اللِّي جَتْ مِنَ المُسْتَخْدِمِ)
    args.func(args)  # Call the handler attached to the chosen subcommand (شَغِّلِ الدَّالَّةَ المَرْبُوطَةَ بِالأَمْرِ المُخْتَارِ)


if __name__ == "__main__":  # Run CLI only when invoked as a script (شَغِّلِ الأَدَاةَ لَوِ المِلَفُّ اتْشَغَّلَ مُبَاشَرَةً)
    main()  # Start the CLI program (ابْدَأْ تَشْغِيلَ بَرْنَامَجِ الأَوَامِرِ)
