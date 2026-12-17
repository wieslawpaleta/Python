# Global Earthquake & Tectonic Plate Analysis  # Project title. (عُنْوَانُ الْمَشْرُوعِ: تَحْلِيلُ الزَّلَازِلِ الْعَالَمِيَّةِ وَالصَّفَائِحِ التَّكْتُونِيَّةِ.)

An exploratory data science project in Python that fetches recent earthquake data from the USGS GeoJSON API, overlays PB2002 tectonic plate boundaries, computes great-circle distances to the nearest plate edge, groups earthquakes by depth zone and boundary proximity, and exports a processed dataset for further analysis.

## Project Structure  # Folder and file layout. (هَيْكَلُ الْمُجَلَّدَاتِ وَالْمِلَفَّاتِ.)

* `analyze_quakes.py`: Loads and cleans USGS earthquake records, enriches rows with depth zones (`Shallow`, `Intermediate`, `Deep`) and boundary proximity groups, prints summary tables, exports `earthquakes_processed.csv`, and plots an interactive `plotly` world map with optional plate boundary lines.
* `plate_distance.py`: Loads PB2002 tectonic plate boundary coordinates and computes `distance_to_plate_km` using the Haversine formula in `numpy`.
* `README.md`: Project overview, setup instructions, and usage guide.

## Installation  # How to install required packages. (كَيْفِيَّةُ تَثْبِيتِ الْحُزَمِ الْمَطْلُوبَةِ.)

```bash
pip install requests numpy pandas plotly  # Install required Python libraries. (ثَبِّتْ مَكْتَبَاتِ بَايْثُون الْمَطْلُوبَةَ.)
