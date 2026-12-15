import requests  # Fetch data from URLs over the internet. (اجْلِبِ الْبَيَانَاتِ مِنَ الرَّوَابِطِ عَبْرَ الْإِنْتَرْنِتِ.)
import pandas as pd  # Organize earthquake data into tables. (نَظِّمْ بَيَانَاتِ الزَّلَازِلِ فِي جَدَاوِلَ.)
import plotly.express as px  # Create the scatter map easily. (أَنْشِئْ خَرِيطَةَ النِّقَاطِ بِسُهُولَةٍ.)
import plotly.graph_objects as go  # Overlay plate boundary lines on the map. (أَضِفْ خُطُوطَ حُدُودِ الصَّفَائِحِ فَوْقَ الْخَرِيطَةِ.)
from plate_distance import add_distance_to_plate_edge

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


def summarize_depth_zones(df: pd.DataFrame) -> pd.DataFrame:  # Group earthquakes into shallow, intermediate, and deep zones. (صَنِّفِ الزَّلَازِلَ إِلَى نِطَاقَاتٍ ضَحْلَةٍ وَمُتَوَسِّطَةٍ وَعَمِيقَةٍ.)
    bins = [-10, 70, 300, 1000]  # Define depth zone edges in kilometers. (حَدِّدْ حُدُودَ نِطَاقَاتِ الْعُمْقِ بِالْكِيلُومِتْرِ.)
    labels = ["Shallow (0-70 km)", "Intermediate (70-300 km)", "Deep (>300 km)"]  # Define readable labels for each zone. (حَدِّدْ تَسْمِيَاتٍ وَاضِحَةً لِكُلِّ نِطَاقٍ.)

    df = df.copy()  # Copy DataFrame so we do not modify the original table unexpectedly. (انْسَخِ الْجَدْوَلَ حَتَّى لَا نُعَدِّلَ الْجَدْوَلَ الْأَصْلِيَّ بِشَكْلٍ غَيْرِ مُتَوَقَّعٍ.)
    df["depth_zone"] = pd.cut(df["depth_km"], bins=bins, labels=labels)  # Assign each row to a depth zone. (عَيِّنْ كُلَّ صَفٍّ إِلَى نِطَاقِ عُمْقٍ.)

    return (  # Return the grouped summary table. (أَرْجِعْ جَدْوَلَ الْمُلَخَّصِ الْمُجَمَّعِ.)
        df.groupby("depth_zone", observed=False)  # Group by depth_zone. (جَمِّعْ حَسَبَ نِطَاقِ الْعُمْقِ.)
        .agg(  # Calculate count, mean magnitude, and mean depth. (احْسِبِ الْعَدَدَ وَمُتَوَسِّطَ الْقُوَّةِ وَمُتَوَسِّطَ الْعُمْقِ.)
            quake_count=("magnitude", "count"),  # Count earthquakes per zone. (احْسِبْ عَدَدَ الزَّلَازِلِ فِي كُلِّ نِطَاقٍ.)
            avg_magnitude=("magnitude", "mean"),  # Compute average magnitude per zone. (احْسِبْ مُتَوَسِّطَ الْقُوَّةِ فِي كُلِّ نِطَاقٍ.)
            avg_depth_km=("depth_km", "mean"),  # Compute average depth per zone. (احْسِبْ مُتَوَسِّطَ الْعُمْقِ فِي كُلِّ نِطَاقٍ.)
        )  # Finish aggregation. (أَنْهِ التَّجْمِيعَ.)
        .reset_index()  # Keep depth_zone as a normal column. (أَبْقِ نِطَاقَ الْعُمْقِ كَعَمُودٍ عَادِيٍّ.)
    )  # Finish returning summary. (أَنْهِ إِرْجَاعَ الْمُلَخَّصِ.)


def plot_earthquake_map(  # Define a reusable function to plot earthquakes on a world map. (عَرِّفْ دَالَّةً قَابِلَةً لِإِعَادَةِ الِاسْتِخْدَامِ لِرَسْمِ الزَّلَازِلِ عَلَى خَرِيطَةٍ عَالَمِيَّةٍ.)
    df: pd.DataFrame,  # Table containing latitude, longitude, magnitude, depth_km, and place. (جَدْوَلٌ يَحْوِي خَطَّ الْعَرْضِ وَخَطَّ الطُّولِ وَالْقُوَّةَ وَالْعُمْقَ وَالْمَكَانَ.)
    show_plates: bool = True,  # Toggle whether tectonic plate boundary lines are drawn. (حَدِّدْ هَلْ تُرْسَمُ خُطُوطُ حُدُودِ الصَّفَائِحِ التَّكْتُونِيَّةِ أَمْ لَا.)
    title: str = "Earthquakes vs. Tectonic Plate Boundaries",  # Default map title. (عُنْوَانُ الْخَرِيطَةِ الِافْتِرَاضِيُّ.)
) -> None:  # This function displays the map and returns nothing. (هَذِهِ الدَّالَّةُ تَعْرِضُ الْخَرِيطَةَ وَلَا تُرْجِعُ قِيمَةً.)
    plot_df = df.copy()  # Copy DataFrame before adjusting marker size. (انْسَخِ الْجَدْوَلَ قَبْلَ تَعْدِيلِ حَجْمِ الْعَلَامَةِ.)
    plot_df["marker_size"] = plot_df["magnitude"].clip(lower=0.1)  # Keep positive marker size so dots never vanish. (أَبْقِ حَجْمَ الْعَلَامَةِ مُوجَبًا حَتَّى لَا تَخْتَفِيَ النِّقَاطُ.)

    fig = px.scatter_geo(  # Create the interactive scatter map. (أَنْشِئْ خَرِيطَةَ النِّقَاطِ التَّفَاعُلِيَّةَ.)
        plot_df,  # Pass the copied DataFrame. (مَرِّرِ الْجَدْوَلَ الْمَنْسُوخَ.)
        lat="latitude",  # Use latitude for vertical placement. (اسْتَخْدِمْ خَطَّ الْعَرْضِ لِلْمَوْقِعِ الرَّأْسِيِّ.)
        lon="longitude",  # Use longitude for horizontal placement. (اسْتَخْدِمْ خَطَّ الطُّولِ لِلْمَوْقِعِ الْأُفُقِيِّ.)
        size="marker_size",  # Scale dot size by positive magnitude. (اجْعَلْ حَجْمَ النُّقْطَةِ حَسَبَ الْقُوَّةِ الْمُوجَبَةِ.)
        size_max=10,  # Cap max circle size for readability. (حَدِّدْ أَقْصَى حَجْمٍ لِلدَّائِرَةِ لِسُهُولَةِ الْقِرَاءَةِ.)
        color="depth_km",  # Color points by depth in kilometers. (لَوِّنِ النِّقَاطَ حَسَبَ الْعُمْقِ بِالْكِيلُومِتْرِ.)
        hover_name="place",  # Show location name on hover. (أَظْهِرِ اسْمَ الْمَوْقِعِ عِنْدَ التَّمْرِيرِ.)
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
    plates_url = "https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_boundaries.json"
    quakes_df = load_earthquakes(url)  # Load and clean earthquake data. (حَمِّلْ بَيَانَاتِ الزَّلَازِلِ وَنَظِّفْهَا.)
    quakes_with_dist = add_distance_to_plate_edge(quakes_df, plates_url)
    print(quakes_with_dist[["place", "magnitude", "distance_to_plate_km"]].head().round(2))
    zone_summary = summarize_depth_zones(quakes_df)  # Compute summary by depth zone. (احْسِبِ الْمُلَخَّصَ حَسَبَ نِطَاقِ الْعُمْقِ.)
    print(zone_summary.round(2))  # Print summary table. (اطْبَعْ جَدْوَلَ الْمُلَخَّصِ.)
    plot_earthquake_map(quakes_df, show_plates=True)  # Draw the interactive map with plate boundaries. (ارْسُمِ الْخَرِيطَةَ التَّفَاعُلِيَّةَ مَعَ حُدُودِ الصَّفَائِحِ.)