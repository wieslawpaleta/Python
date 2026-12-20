from pathlib import Path  # Import Path to manage output folders and files cleanly (هَاتِ Path عَشَانِ نِنَظِّمِ الفُولْدَرَاتِ وَالمِلَفَّاتِ بِسُهُولَةٍ)
import matplotlib.pyplot as plt  # Import matplotlib to draw charts and save images (هَاتِ matplotlib عَشَانِ نِرْسُمْ رُسُومًا بَيَانِيَّةً وَنَحْفَظَهَا صُوَرًا)
import pandas as pd  # Import pandas for type hints and table handling (هَاتِ pandas عَشَانِ التَّعَامُلِ مَعَ الجَدَاوِلِ)

from population_analyzer import load_population_df, summarize_population  # Reuse Milestone 2 functions (هَاتِ دَوَالَّ المَرْحَلَةِ الثَّانِيَةِ عَشَانِ مَا نِكَرِّرْشِ الكُودَ)

REPORTS_DIR = Path("reports")  # Folder where charts and the Markdown report will live (الفُولْدَرُ اللِّي هَيِتْحَفِظْ فِيهِ الصُّوَرُ وَالتَّقْرِيرُ)


def plot_population_curve(df: pd.DataFrame, output_dir: Path = REPORTS_DIR) -> Path:  # Draw total population over time (ارْسُمْ مُنْحَنَى إِجْمَالِيِّ السُّكَّانِ عَبْرَ السِّنِينَ)
    output_dir.mkdir(parents=True, exist_ok=True)  # Create reports folder if it does not exist yet (اعْمَلْ فُولْدَرَ reports لَوْ مَشْ مَوْجُودٌ)
    out_path = output_dir / "population_curve.png"  # Build the output image path (حَدِّدْ مَسَارَ صُورَةِ المُنْحَنَى)

    fig, ax = plt.subplots(figsize=(10, 5))  # Create a wide figure and axes object (اعْمَلْ لَوْحَةَ رَسْمٍ عَرِيضَةً وَمِحْوَرًا لِلرَّسْمِ)
    ax.plot(df["year"], df["population"] / 1e9, linewidth=2.2)  # Plot population in billions against year (ارْسُمْ عَدَدَ السُّكَّانِ بِالمِلْيَارِ قُدَّامَ السَّنَةِ)
    ax.set_title("World Population Over Time")  # Add a clear chart title (حُطَّ عُنْوَانًا وَاضِحًا لِلرَّسْمَةِ)
    ax.set_xlabel("Year")  # Label the horizontal axis as Year (سَمِّ المِحْوَرَ الأُفُقِيَّ سَنَةً)
    ax.set_ylabel("Population (Billions)")  # Label the vertical axis in billions (سَمِّ المِحْوَرَ الرَّأْسِيَّ بِالمِلْيَارِ)
    ax.grid(True, linestyle="--", alpha=0.4)  # Add soft dashed grid lines for readability (حُطَّ خُطُوطَ شَبَكَةٍ خَفِيفَةً لِسُهُولَةِ القِرَاءَةِ)

    fig.tight_layout()  # Prevent labels from getting clipped (ظَبِّطِ المَسَافَاتِ عَشَانِ الكَلَامُ مَا يِتْقَطِّعْشِ)
    fig.savefig(out_path, dpi=150)  # Save high-resolution PNG image (احْفَظِ الصُّورَةَ بِجَوْدَةٍ عَالِيَةٍ)
    plt.close(fig)  # Free memory after closing the chart (اقْفِلِ الرَّسْمَةَ وَفَضِّي الذَّاكِرَةَ)
    return out_path  # Return where the PNG was saved (ارْجِعْ مَكَانَ حِفْظِ الصُّورَةِ)


def plot_yoy_growth(df: pd.DataFrame, output_dir: Path = REPORTS_DIR) -> Path:  # Draw annual percentage growth chart (ارْسُمْ مُخَطَّطَ نِسْبَةِ النُّمُوِّ السَّنَوِيَّةِ)
    output_dir.mkdir(parents=True, exist_ok=True)  # Ensure output directory exists (اتْأَكَّدْ أَنَّ فُولْدَرَ التَّقَارِيرِ مَوْجُودٌ)
    out_path = output_dir / "yoy_growth.png"  # Build image path for YoY growth (حَدِّدْ مَسَارَ صُورَةِ النُّمُوِّ السَّنَوِيِّ)

    growth_df = df.dropna(subset=["yoy_pct"])  # Skip the first row because it has no previous year (شِيلْ أَوَّلَ صَفٍّ لِأَنَّ مَا لَهُوشِ سَنَةً قَبْلَهُ)
    fig, ax = plt.subplots(figsize=(10, 4.5))  # Create a clean figure for bars/line (اعْمَلْ لَوْحَةَ رَسْمٍ جَدِيدَةً لِلنُّمُوِّ)
    ax.plot(growth_df["year"], growth_df["yoy_pct"], linewidth=1.8)  # Plot annual percentage growth rate (ارْسُمْ نِسْبَةَ الزِّيَادَةِ السَّنَوِيَّةِ)
    ax.set_title("World Population YoY Growth Rate (%)")  # Set chart title (حُطَّ عُنْوَانَ الرَّسْمَةِ)
    ax.set_xlabel("Year")  # Label X axis (سَمِّ المِحْوَرَ الأُفُقِيَّ سَنَةً)
    ax.set_ylabel("YoY Growth (%)")  # Label Y axis (سَمِّ المِحْوَرَ الرَّأْسِيَّ نِسْبَةَ نُمُوٍّ)
    ax.grid(True, linestyle="--", alpha=0.4)  # Add light grid lines (حُطَّ شَبَكَةً خَفِيفَةً)

    fig.tight_layout()  # Adjust margins cleanly (ظَبِّطِ الهَوَامِشَ بِشَكْلٍ مُرَتَّبٍ)
    fig.savefig(out_path, dpi=150)  # Export PNG file (احْفَظِ المِلَفَّ كَصُورَةِ PNG)
    plt.close(fig)  # Close figure to release memory (اقْفِلِ الرَّسْمَةَ لِتَوْفِيرِ الذَّاكِرَةِ)
    return out_path  # Return path to saved chart (ارْجِعْ مَسَارَ الصُّورَةِ المَحْفُوظَةِ)


def build_markdown_report(summary: dict, curve_path: Path, growth_path: Path, output_dir: Path = REPORTS_DIR) -> Path:  # Generate Markdown report (اعْمَلْ تَقْرِيرًا مَكْتُوبًا بِصِيغَةِ Markdown)
    output_dir.mkdir(parents=True, exist_ok=True)  # Create reports directory if needed (اعْمَلِ الفُولْدَرَ لَوْ مَشْ مَوْجُودٌ)
    report_path = output_dir / "population_report.md"  # File path for final Markdown report (مَسَارُ مِلَفِّ التَّقْرِيرِ النِّهَائِيِّ)

    top_rows = "\n".join(  # Build table rows for the top 5 growth years (كَوِّنْ صُفُوفَ جَدْوَلِ أَعْلَى 5 سِنِينَ نُمُوًّا)
        f"| {row['year']} | {row['yoy_pct']:.3f}% |"  # Format each year and percentage into a Markdown row (نَسِّقْ كُلَّ سَنَةٍ وَنِسْبَتَهَا كَصَفِّ جَدْوَلٍ)
        for row in summary["top_growth_years"]  # Loop through top growth records (لِفَّ عَلَى سِجِلَّاتِ أَعْلَى نُمُوٍّ)
    )  # Finish joining table rows (اقْفِلْ تَجْمِيعَ صُفُوفِ الجَدْوَلِ)

    lines = [  # Collect lines of the Markdown report (جَمِّعْ سُطُورَ التَّقْرِيرِ فِي قَائِمَةٍ)
        "# Global Population Pulse Report",  # Main report heading (عُنْوَانُ التَّقْرِيرِ الرَّئِيسِيُّ)
        "",  # Blank line for Markdown spacing (سَطْرٌ فَارِغٌ لِتَنْسِيقِ Markdown)
        f"- **Range:** {summary['range']}",  # Show covered years (اعْرِضِ الفَتْرَةَ الزَّمَنِيَّةَ)
        f"- **Total Gain:** {summary['total_gain']:,}",  # Show formatted total population gain (اعْرِضْ إِجْمَالِيَّ الزِّيَادَةِ بِفَوَاصِلَ)
        f"- **Latest YoY Growth:** {summary['latest_yoy_pct']}%",  # Show most recent annual growth rate (اعْرِضْ آخِرَ نِسْبَةَ نُمُوٍّ سَنَوِيٍّ)
        "",  # Blank line before charts (سَطْرٌ فَارِغٌ قَبْلَ الصُّوَرِ)
        f"![World Population Curve]({curve_path.name})",  # Embed population curve image (ضِيفْ صُورَةَ مُنْحَنَى السُّكَّانِ)
        f"![YoY Growth Rate]({growth_path.name})",  # Embed growth rate image (ضِيفْ صُورَةَ نِسْبَةِ النُّمُوِّ)
        "",  # Blank line before table (سَطْرٌ فَارِغٌ قَبْلَ الجَدْوَلِ)
        "## Top 5 Growth Years",  # Section heading for top years (عُنْوَانُ قِسْمِ أَعْلَى 5 سِنِينَ)
        "| Year | YoY Growth |",  # Table header row (رَأْسُ الجَدْوَلِ)
        "| --- | --- |",  # Markdown separator row (فَاصِلُ الجَدْوَلِ)
        top_rows,  # Insert formatted rows (حُطَّ الصُّفُوفَ الجَاهِزَةَ)
    ]  # Finish report lines list (اقْفِلْ قَائِمَةَ سُطُورِ التَّقْرِيرِ)

    report_path.write_text("\n".join(lines), encoding="utf-8")  # Save Markdown file with UTF-8 encoding (احْفَظِ التَّقْرِيرَ بِتَرْمِيزِ UTF-8)
    return report_path  # Return path to generated report (ارْجِعْ مَسَارَ مِلَفِّ التَّقْرِيرِ)


if __name__ == "__main__":  # Run report generation when executed directly (شَغِّلْ إِنْشَاءَ التَّقْرِيرِ لَوْ شَغَّلْتَ المِلَفَّ مُبَاشَرَةً)
    df = load_population_df()  # Load cleaned DataFrame from Milestone 2 (حَمِّلِ الجَدْوَلَ النَّظِيفَ مِنَ المَرْحَلَةِ الثَّانِيَةِ)
    summary = summarize_population(df)  # Compute summary stats (احْسِبِ الإِحْصَاءَاتِ المُلَخَّصَةَ)
    curve_file = plot_population_curve(df)  # Generate population curve chart (اعْمَلْ صُورَةَ مُنْحَنَى السُّكَّانِ)
    growth_file = plot_yoy_growth(df)  # Generate YoY growth chart (اعْمَلْ صُورَةَ نِسْبَةِ النُّمُوِّ)
    report_file = build_markdown_report(summary, curve_file, growth_file)  # Write final Markdown report (اكْتُبْ تَقْرِيرَ Markdown النِّهَائِيَّ)
    print(f"Generated report: {report_file}")  # Confirm where the report was saved (اطْبَعْ مَكَانَ حِفْظِ التَّقْرِيرِ)
