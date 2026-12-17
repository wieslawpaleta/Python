import requests  # Fetch data from URLs over the internet. (اجْلِبِ الْبَيَانَاتِ مِنَ الرَّوَابِطِ عَبْرَ الْإِنْتَرْنِتِ.)
import pandas as pd  # Organize earthquake data into tables and export CSV files. (نَظِّمْ بَيَانَاتِ الزَّلَازِلِ فِي جَدَاوِلَ وَصَدِّرْ مَلَفَّاتِ سِي إِسْ فِي.)
import plotly.express as px  # Create the scatter map easily. (أَنْشِئْ خَرِيطَةَ النِّقَاطِ بِسُهُولَةٍ.)
import plotly.graph_objects as go  # Overlay plate boundary lines on the map. (أَضِفْ خُطُوطَ حُدُودِ الصَّفَائِحِ فَوْقَ الْخَرِيطَةِ.)
from plate_distance import add_distance_to_plate_edge  # Import our distance helper function from plate_distance.py. (اسْتَوْرِدْ دَالَّةَ حِسَابِ الْمَسَافَةِ مِنْ مَلَفِّ بْلِيتْ دِيسْتَانْس.)[cite: 1, 2]


def load_earthquakes(url: str) -> pd.DataFrame:  # Load and clean earthquake data from a USGS GeoJSON URL. (حَمِّلْ بَيَانَاتِ الزَّلَازِلِ وَنَظِّفْهَا مِنْ رَابِطِ جَايْسُون الْجُغْرَافِيِّ.)
    quakes_data = requests.get(url).json()  # Download the feed and parse JSON into Python data. (حَمِّلِ التَّغْذِيَةَ وَحَوِّلْ نَصَّ جَايْسُون إِلَى بَيَانَاتِ بَايْثُون.)
    rows = []  # Create an empty list for clean earthquake rows. (أَنْشِئْ قَائِمَةً فَارِغَةً لِصُفُوفِ الزَّلَازِلِ النَّظِيفَةِ.)

    for feature in quakes_data["features"]:  # Loop over every earthquake item. (لُفَّ عَلَى كُلِّ زِلْزَالٍ فِي الْقَائِمَةِ.)
        props = feature["properties"]  # Read earthquake details like place and magnitude. (اقْرَأْ تَفَاصِيلَ الزِّلْزَالِ مِثْلَ الْمَكَانِ وَالْقُوَّةِ.)
        coords = feature["geometry"]["coordinates"]  # Read [longitude, latitude, depth_km]. (اقْرَأْ خَطَّ الطُّولِ وَخَطَّ الْعَرْضِ وَالْعُمْقَ.)
        raw_mag = props["mag"]  # Grab raw magnitude value. (خُذْ قِيمَةَ الْقُوَّةِ الْخَامَ.)

        if raw_mag is None or coords is None:  # Skip entries missing magnitude or coordinates. (تَخَطَّ الْإِدْخَالَاتِ الَّتِي يَنْقُصُهَا الْقُوَّةُ أَوِ الْإِحْدَاثِيَّاتُ.)
            continue  # Move to the next record. (انْتَقِلْ إِلَى السِّجِلِّ التَّالِي.)

        rows.append({  # Add one clean earthquake dictionary to the list. (أَضِفْ قَامُوسًا وَاحِدًا نَظِيفًا لِزِلْزَالٍ إِلَى الْقَائِمَةِ.)
            "place": props["place"],  # Store readable location name. (خَزِّنِ اسْمَ الْمَكَانِ الْوَاضِحَ.)
            "magnitude": raw_mag,  # Store recorded magnitude. (خَزِّنِ الْقُوَّةَ الْمُسَجَّلَةَ.)
            "longitude": coords[0],  # Store longitude (east-west). (خَزِّنْ خَطَّ الطُّولِ شَرْقًا وَغَرْبًا.)
            "latitude": coords[1],  # Store latitude (north-south). (خَزِّنْ خَطَّ الْعَرْضِ شَمَالًا وَجَنُوبًا.)
            "depth_km": coords[2],  # Store depth in kilometers. (خَزِّنِ الْعُمْقَ بِالْكِيلُومِتْرِ.)
        })  # Finish adding this row. (أَنْهِ إِضَافَةَ هَذَا الصَّفِّ.)

    return pd.DataFrame(rows)  # Return the clean records as a pandas DataFrame. (أَرْجِعِ السِّجِلَّاتِ النَّظِيفَةَ كَجَدْوَلِ بَانْدَاس.)


def enrich_earthquake_features(df: pd.DataFrame, threshold_km: float = 100.0) -> pd.DataFrame:  # Add depth_zone and boundary_group columns to the DataFrame. (أَضِفْ عَمُودَيْ نِطَاقِ الْعُمْقِ وَمَجْمُوعَةِ الْحُدُودِ إِلَى الْجَدْوَلِ.)
    bins = [-10, 70, 300, 1000]  # Define depth zone edges in kilometers. (حَدِّدْ حُدُودَ نِطَاقَاتِ الْعُمْقِ بِالْكِيلُومِتْرِ.)
    labels = ["Shallow (0-70 km)", "Intermediate (70-300 km)", "Deep (>300 km)"]  # Define readable labels for each zone. (حَدِّدْ تَسْمِيَاتٍ وَاضِحَةً لِكُلِّ نِطَاقٍ.)

    result = df.copy()  # Copy DataFrame so we do not mutate the input table. (انْسَخِ الْجَدْوَلَ حَتَّى لَا نُغَيِّرَ الْجَدْوَلَ الْأَصْلِيَّ.)
    result["depth_zone"] = pd.cut(result["depth_km"], bins=bins, labels=labels)  # Assign each row to a depth zone. (عَيِّنْ كُلَّ صَفٍّ إِلَى نِطَاقِ عُمْقٍ.)

    if "distance_to_plate_km" in result.columns:  # Add near vs far label if distance column exists. (أَضِفْ تَسْمِيَةَ الْقُرْبِ وَالْبُعْدِ إِذَا كَانَ عَمُودُ الْمَسَافَةِ مَوْجُودًا.)[cite: 2]
        result["boundary_group"] = result["distance_to_plate_km"].apply(  # Classify each quake by distance threshold. (صَنِّفْ كُلَّ زِلْزَالٍ حَسَبَ حَدِّ الْمَسَافَةِ.)[cite: 2]
            lambda d: f"Near Boundary (<= {threshold_km:.0f} km)" if d <= threshold_km else f"Far (> {threshold_km:.0f} km)"  # Apply distance cutoff. (طَبِّقْ حَدَّ الْمَسَافَةِ.)
        )  # Finish creating boundary_group column. (أَنْهِ إِنْشَاءَ عَمُودِ مَجْمُوعَةِ الْحُدُودِ.)

    return result  # Return the enriched DataFrame. (أَرْجِعِ الْجَدْوَلَ الْمُحَسَّنَ.)


def summarize_depth_zones(df: pd.DataFrame) -> pd.DataFrame:  # Summarize stats per depth zone including distance. (لَخِّصِ الْإِحْصَاءَاتِ لِكُلِّ نِطَاقِ عُمْقٍ بِمَا فِيهَا الْمَسَافَةُ.)
    df = enrich_earthquake_features(df) if "depth_zone" not in df.columns else df  # Ensure depth_zone exists. (تَأَكَّدْ مِنْ وُجُودِ عَمُودِ نِطَاقِ الْعُمْقِ.)

    agg_spec = {  # Build aggregation dictionary dynamically. (ابْنِ قَامُوسَ التَّجْمِيعِ بِشَكْلٍ مَرِنٍ.)
        "quake_count": ("magnitude", "count"),  # Count earthquakes per zone. (احْسِبْ عَدَدَ الزَّلَازِلِ فِي كُلِّ نِطَاقٍ.)
        "avg_magnitude": ("magnitude", "mean"),  # Compute average magnitude per zone. (احْسِبْ مُتَوَسِّطَ الْقُوَّةِ فِي كُلِّ نِطَاقٍ.)
        "avg_depth_km": ("depth_km", "mean"),  # Compute average depth per zone. (احْسِبْ مُتَوَسِّطَ الْعُمْقِ فِي كُلِّ نِطَاقٍ.)
    }  # Finish base aggregations. (أَنْهِ التَّجْمِيعَاتِ الْأَسَاسِيَّةَ.)

    if "distance_to_plate_km" in df.columns:  # Include distance summary if distance column is present. (أَضِفْ مُلَخَّصَ الْمَسَافَةِ إِذَا كَانَ عَمُودُ الْمَسَافَةِ مَوْجُودًا.)[cite: 2]
        agg_spec["avg_dist_to_plate_km"] = ("distance_to_plate_km", "mean")  # Compute mean distance to plate edge per zone. (احْسِبْ مُتَوَسِّطَ الْمَسَافَةِ إِلَى حَافَّةِ الصَّفِيحَةِ لِكُلِّ نِطَاقٍ.)[cite: 2]
        agg_spec["median_dist_to_plate_km"] = ("distance_to_plate_km", "median")  # Compute median distance to plate edge per zone. (احْسِبْ وَسِيطَ الْمَسَافَةِ إِلَى حَافَّةِ الصَّفِيحَةِ لِكُلِّ نِطَاقٍ.)[cite: 2]

    return (  # Return the grouped summary table. (أَرْجِعْ جَدْوَلَ الْمُلَخَّصِ الْمُجَمَّعِ.)
        df.groupby("depth_zone", observed=False)  # Group by depth_zone. (جَمِّعْ حَسَبَ نِطَاقِ الْعُمْقِ.)
        .agg(**agg_spec)  # Apply all summary calculations. (طَبِّقْ كُلَّ حِسَابَاتِ الْمُلَخَّصِ.)
        .reset_index()  # Keep depth_zone as a normal column. (أَبْقِ نِطَاقَ الْعُمْقِ كَعَمُودٍ عَادِيٍّ.)
    )  # Finish returning summary. (أَنْهِ إِرْجَاعَ الْمُلَخَّصِ.)


def compare_boundary_proximity(df: pd.DataFrame, threshold_km: float = 100.0) -> pd.DataFrame:  # Compare near-boundary vs far quakes on count, magnitude, depth, and distance. (قَارِنْ بَيْنَ الزَّلَازِلِ الْقَرِيبَةِ مِنَ الْحُدُودِ وَالْبَعِيدَةِ مِنْ حَيْثُ الْعَدَدُ وَالْقُوَّةُ وَالْعُمْقُ وَالْمَسَافَةُ.)
    df = enrich_earthquake_features(df, threshold_km=threshold_km) if "boundary_group" not in df.columns else df  # Ensure boundary_group exists. (تَأَكَّدْ مِنْ وُجُودِ عَمُودِ مَجْمُوعَةِ الْحُدُودِ.)

    return (  # Return summary table comparing both groups. (أَرْجِعْ جَدْوَلَ الْمُلَخَّصِ لِلْمُقَارَنَةِ بَيْنَ الْمَجْمُوعَتَيْنِ.)
        df.groupby("boundary_group")  # Group rows into near vs far earthquakes. (جَمِّعِ الصُّفُوفَ فِي زَلَازِلَ قَرِيبَةٍ وَبَعِيدَةٍ.)
        .agg(  # Compute key comparison metrics per group. (احْسِبْ مَقَايِيسَ الْمُقَارَنَةِ الرَّئِيسِيَّةَ لِكُلِّ مَجْمُوعَةٍ.)
            quake_count=("magnitude", "count"),  # Count earthquakes in each group. (احْسِبْ عَدَدَ الزَّلَازِلِ فِي كُلِّ مَجْمُوعَةٍ.)
            avg_magnitude=("magnitude", "mean"),  # Average magnitude per group. (احْسِبْ مُتَوَسِّطَ الْقُوَّةِ فِي كُلِّ مَجْمُوعَةٍ.)
            median_magnitude=("magnitude", "median"),  # Median magnitude per group. (احْسِبْ وَسِيطَ الْقُوَّةِ فِي كُلِّ مَجْمُوعَةٍ.)
            avg_depth_km=("depth_km", "mean"),  # Average depth in km per group. (احْسِبْ مُتَوَسِّطَ الْعُمْقِ بِالْكِيلُومِتْرِ فِي كُلِّ مَجْمُوعَةٍ.)
            avg_distance_km=("distance_to_plate_km", "mean"),  # Average distance to plate edge per group. (احْسِبْ مُتَوَسِّطَ الْمَسَافَةِ إِلَى حَافَّةِ الصَّفِيحَةِ لِكُلِّ مَجْمُوعَةٍ.)[cite: 2]
        )  # Finish group aggregations. (أَنْهِ تَجْمِيعَاتِ الْمَجْمُوعَةِ.)
        .reset_index()  # Turn boundary_group back into a regular column. (أَعِدْ مَجْمُوعَةَ الْحُدُودِ إِلَى عَمُودٍ عَادِيٍّ.)
    )  # Finish returning comparison table. (أَنْهِ إِرْجَاعَ جَدْوَلِ الْمُقَارَنَةِ.)


def save_results_to_csv(df: pd.DataFrame, output_path: str = "earthquakes_processed.csv") -> None:  # Save the processed DataFrame to a CSV file without row index numbers. (احْفَظِ الْجَدْوَلَ الْمُعَالَجَ فِي مَلَفِّ سِي إِسْ فِي بِدُونِ أَرْقَامِ الصُّفُوفِ.)
    df.to_csv(output_path, index=False, encoding="utf-8")  # Write DataFrame rows to disk as UTF-8 CSV. (اكْتُبْ صُفُوفَ الْجَدْوَلِ عَلَى الْقُرْصِ بِصِيغَةِ سِي إِسْ فِي.)
    print(f"Saved {len(df)} rows to {output_path}")  # Confirm file save and row count in terminal. (أَكِّدْ حِفْظَ الْمَلَفِّ وَعَدَدَ الصُّفُوفِ فِي الطَّرْفِيَّةِ.)


def plot_earthquake_map(  # Define a reusable function to plot earthquakes on a world map. (عَرِّفْ دَالَّةً قَابِلَةً لِإِعَادَةِ الِاسْتِخْدَامِ لِرَسْمِ الزَّلَازِلِ عَلَى خَرِيطَةٍ عَالَمِيَّةٍ.)
    df: pd.DataFrame,  # Table containing latitude, longitude, magnitude, depth_km, and place. (جَدْوَلٌ يَحْوِي خَطَّ الْعَرْضِ وَخَطَّ الطُّولِ وَالْقُوَّةَ وَالْعُمْقَ وَالْمَكَانَ.)
    show_plates: bool = True,  # Toggle whether tectonic plate boundary lines are drawn. (حَدِّدْ هَلْ تُرْسَمُ خُطُوطُ حُدُودِ الصَّفَائِحِ التَّكْتُونِيَّةِ أَمْ لَا.)
    title: str = "Earthquakes vs. Tectonic Plate Boundaries",  # Default map title. (عُنْوَانُ الْخَرِيطَةِ الِافْتِرَاضِيُّ.)
) -> None:  # This function displays the map and returns nothing. (هَذِهِ الدَّالَّةُ تَعْرِضُ الْخَرِيطَةَ وَلَا تُرْجِعُ قِيمَةً.)
    plot_df = df.copy()  # Copy DataFrame before adjusting marker size. (انْسَخِ الْجَدْوَلَ قَبْلَ تَعْدِيلِ حَجْمِ الْعَلَامَةِ.)
    plot_df["marker_size"] = plot_df["magnitude"].clip(lower=0.1)  # Keep positive marker size so dots never vanish. (أَبْقِ حَجْمَ الْعَلَامَةِ مُوجَبًا حَتَّى لَا تَخْتَفِيَ النِّقَاطُ.)

    hover_cols = {"depth_km": ":.1f", "magnitude": ":.1f"}  # Format depth and magnitude in hover tooltips. (نَسِّقِ الْعُمْقَ وَالْقُوَّةَ فِي نَوَافِذِ التَّمْرِيرِ.)
    if "distance_to_plate_km" in plot_df.columns:  # Show distance to plate edge on hover when available. (أَظْهِرِ الْمَسَافَةَ إِلَى حَافَّةِ الصَّفِيحَةِ عِنْدَ التَّمْرِيرِ إِنْ وُجِدَتْ.)[cite: 2]
        hover_cols["distance_to_plate_km"] = ":.1f"  # Format distance to one decimal place on hover. (نَسِّقِ الْمَسَافَةَ بِرَقْمٍ عَشْرِيٍّ وَاحِدٍ عِنْدَ التَّمْرِيرِ.)[cite: 2]

    fig = px.scatter_geo(  # Create the interactive scatter map. (أَنْشِئْ خَرِيطَةَ النِّقَاطِ التَّفَاعُلِيَّةَ.)
        plot_df,  # Pass the copied DataFrame. (مَرِّرِ الْجَدْوَلَ الْمَنْسُوخَ.)
        lat="latitude",  # Use latitude for vertical placement. (اسْتَخْدِمْ خَطَّ الْعَرْضِ لِلْمَوْقِعِ الرَّأْسِيِّ.)
        lon="longitude",  # Use longitude for horizontal placement. (اسْتَخْدِمْ خَطَّ الطُّولِ لِلْمَوْقِعِ الْأُفُقِيِّ.)
        size="marker_size",  # Scale dot size by positive magnitude. (اجْعَلْ حَجْمَ النُّقْطَةِ حَسَبَ الْقُوَّةِ الْمُوجَبَةِ.)
        size_max=10,  # Cap max circle size for readability. (حَدِّدْ أَقْصَى حَجْمٍ لِلدَّائِرَةِ لِسُهُولَةِ الْقِرَاءَةِ.)
        color="depth_km",  # Color points by depth in kilometers. (لَوِّنِ النِّقَاطَ حَسَبَ الْعُمْقِ بِالْكِيلُومِتْرِ.)
        hover_name="place",  # Show location name on hover. (أَظْهِرِ اسْمَ الْمَوْقِعِ عِنْدَ التَّمْرِيرِ.)
        hover_data=hover_cols,  # Include extra metrics in hover popups. (أَضِفْ مَقَايِيسَ إِضَافِيَّةً فِي نَوَافِذِ التَّمْرِيرِ.)
        projection="natural earth",  # Use Natural Earth world projection. (اسْتَخْدِمْ إِسْقَاطَ الْأَرْضِ الطَّبِيعِيِّ.)
        title=title,  # Apply chosen chart title. (طَبِّقْ عُنْوَانَ الرَّسْمِ الْبَيَانِيِّ الْمُخْتَارَ.)
    )  # Finish building scatter map. (أَنْهِ بِنَاءَ خَرِيطَةِ النِّقَاطِ.)

    if show_plates:  # Add plate boundary lines only when show_plates is True. (أَضِفْ خُطُوطَ حُدُودِ الصَّفَائِحِ فَقَطْ عِنْدَمَا يَكُونُ الْخِيَارُ مُفَعَّلًا.)
        plates_url = "https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_boundaries.json"  # Plate boundary GeoJSON URL. (رَابِطُ بَيَانَاتِ حُدُودِ الصَّفَائِحِ.)
        plates_data = requests.get(plates_url).json()  # Download and parse plate boundary JSON. (حَمِّلْ بَيَانَاتِ حُدُودِ الصَّفَائِحِ وَحَلِّلْهَا.)

        for boundary in plates_data["features"]:  # Loop over boundary segments. (لُفَّ عَلَى قِطَعِ الْحُدُودِ.)
            line_coords = boundary["geometry"]["coordinates"]  # Read [lon, lat] points along boundary. (اقْرَأْ نِقَاطَ الطُّولِ وَالْعَرْضِ عَلَى طُولِ الْحَدِّ.)
            lons = [point[0] for point in line_coords]  # Extract longitudes. (اسْتَخْرِجْ خُطُوطَ الطُّولِ.)
            lats = [point[1] for point in line_coords]  # Extract latitudes. (اسْتَخْرِجْ خُطُوطَ الْعَرْضِ.)
            fig.add_trace(  # Add line overlay to the map. (أَضِفْ طَبَقَةَ الْخَطِّ إِلَى الْخَرِيطَةِ.)
                go.Scattergeo(  # Create geographic line trace. (أَنْشِئْ مَسَارَ خَطٍّ جُغْرَافِيٍّ.)
                    lon=lons,  # Line longitudes. (خُطُوطُ طُولِ الْخَطِّ.)
                    lat=lats,  # Line latitudes. (خُطُوطُ عَرْضِ الْخَطِّ.)
                    mode="lines",  # Draw connected line segments. (ارْسُمْ قِطَعَ خُطُوطٍ مُتَّصِلَةً.)
                    line={"color": "crimson", "width": 1.2},  # Style in thin crimson lines. (لَوِّنْ بِخُطُوطٍ قِرْمِزِيَّةٍ رَفِيعَةٍ.)
                    name="Plate Boundary",  # Label layer. (سَمِّ الطَّبَقَةَ.)
                    showlegend=False,  # Hide repeated legend items. (أَخْفِ الْعَنَاصِرَ الْمُكَرَّرَةَ فِي الْإِيضَاحِ.)
                    hoverinfo="skip",  # Skip hover popups on line segments. (تَجَاوَزْ نَوَافِذَ التَّمْرِيرِ عَلَى قِطَعِ الْخَطِّ.)
                )  # Finish boundary trace. (أَنْهِ مَسَارَ الْحُدُودِ.)
            )  # Finish adding trace. (أَنْهِ إِضَافَةَ الْمَسَارِ.)

    fig.show()  # Open the interactive map. (افْتَحِ الْخَرِيطَةَ التَّفَاعُلِيَّةَ.)


if __name__ == "__main__":  # Run when executing this script directly. (شَغِّلْ عِنْدَ تَنْفِيذِ هَذَا الْمِلَفِّ مُبَاشَرَةً.)
    url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.geojson"  # USGS past-30-day feed URL. (رَابِطُ تَغْذِيَةِ هَيْئَةِ الْمَسْحِ الْجِيُولُوجِيِّ الْأَمْرِيكِيِّ لِآخِرِ ثَلَاثِينَ يَوْمًا.)
    plates_url = "https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_boundaries.json"  # Plate boundary GeoJSON URL. (رَابِطُ بَيَانَاتِ حُدُودِ الصَّفَائِحِ.)

    quakes_df = load_earthquakes(url)  # Load and clean earthquake data. (حَمِّلْ بَيَانَاتِ الزَّلَازِلِ وَنَظِّفْهَا.)
    quakes_with_dist = add_distance_to_plate_edge(quakes_df, plates_url)  # Add distance to nearest plate edge. (أَضِفِ الْمَسَافَةَ إِلَى أَقْرَبِ حَافَّةِ صَفِيحَةٍ.)[cite: 2]
    enriched_df = enrich_earthquake_features(quakes_with_dist, threshold_km=100.0)  # Add depth_zone and boundary_group columns. (أَضِفْ عَمُودَيْ نِطَاقِ الْعُمْقِ وَمَجْمُوعَةِ الْحُدُودِ.)

    save_results_to_csv(enriched_df, "earthquakes_processed.csv")  # Save enriched earthquake dataset to CSV. (احْفَظْ بَيَانَاتِ الزَّلَازِلِ الْمُحَسَّنَةَ فِي مَلَفِّ سِي إِسْ فِي.)

    zone_summary = summarize_depth_zones(enriched_df)  # Summarize depth zones including distance metrics. (لَخِّصْ نِطَاقَاتِ الْعُمْقِ مَعَ مَقَايِيسِ الْمَسَافَةِ.)[cite: 1, 2]
    print(zone_summary.round(2))  # Print depth zone summary table. (اطْبَعْ جَدْوَلَ مُلَخَّصِ نِطَاقَاتِ الْعُمْقِ.)

    proximity_summary = compare_boundary_proximity(enriched_df, threshold_km=100.0)  # Compare near vs far earthquakes. (قَارِنْ بَيْنَ الزَّلَازِلِ الْقَرِيبَةِ وَالْبَعِيدَةِ.)[cite: 1, 2]
    print(proximity_summary.round(2))  # Print near vs far comparison table. (اطْبَعْ جَدْوَلَ مُقَارَنَةِ الْقُرْبِ وَالْبُعْدِ.)

    plot_earthquake_map(enriched_df, show_plates=True)  # Plot map with distance in hover tooltips. (ارْسُمِ الْخَرِيطَةَ مَعَ إِظْهَارِ الْمَسَافَةِ عِنْدَ التَّمْرِيرِ.)[cite: 1, 2]
