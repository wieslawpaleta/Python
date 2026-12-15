import requests  # Fetch JSON data from URLs over the internet. (اجْلِبْ بَيَانَاتِ جَايْسُون عَبْرَ الْإِنْتَرْنِتِ.)
import numpy as np  # Run fast math across arrays of numbers. (شَغِّلْ حِسَابَاتٍ سَرِيعَةً عَلَى مَصْفُوفَاتِ الْأَرْقَامِ.)
import pandas as pd  # Store results inside a DataFrame table. (خَزِّنِ النَّتَائِجَ دَاخِلَ جَدْوَلِ بَانْدَاس.)


def load_plate_boundary_points(plates_url: str) -> tuple[np.ndarray, np.ndarray]:  # Load all tectonic boundary (lat, lon) points as NumPy arrays. (حَمِّلْ كُلَّ نِقَاطِ حُدُودِ الصَّفَائِحِ كَمَصْفُوفَاتِ نَمْبَاي.)
    plates_data = requests.get(plates_url).json()  # Download the plate boundary GeoJSON and parse it. (حَمِّلْ بَيَانَاتِ حُدُودِ الصَّفَائِحِ وَحَوِّلْهَا إِلَى بَايْثُون.)
    lats = []  # Start an empty list for boundary latitudes. (ابْدَأْ قَائِمَةً فَارِغَةً لِخُطُوطِ عَرْضِ الْحُدُودِ.)
    lons = []  # Start an empty list for boundary longitudes. (ابْدَأْ قَائِمَةً فَارِغَةً لِخُطُوطِ طُولِ الْحُدُودِ.)

    for boundary in plates_data["features"]:  # Loop through every boundary line segment. (لُفَّ عَلَى كُلِّ قِطْعَةِ خَطِّ حُدُودٍ.)
        for point in boundary["geometry"]["coordinates"]:  # Loop through each [lon, lat] coordinate on that segment. (لُفَّ عَلَى كُلِّ نُقْطَةٍ عَلَى تِلْكَ الْقِطْعَةِ.)
            lons.append(point[0])  # Save the longitude coordinate. (احْفَظْ إِحْدَاثِيَّ خَطِّ الطُّولِ.)
            lats.append(point[1])  # Save the latitude coordinate. (احْفَظْ إِحْدَاثِيَّ خَطِّ الْعَرْضِ.)

    return np.array(lats, dtype=float), np.array(lons, dtype=float)  # Return latitudes and longitudes as float arrays. (أَرْجِعْ خُطُوطَ الْعَرْضِ وَالطُّولِ كَمَصْفُوفَاتٍ عَشْرِيَّةٍ.)


def add_distance_to_plate_edge(df: pd.DataFrame, plates_url: str) -> pd.DataFrame:  # Add a distance_to_plate_km column to an earthquake DataFrame. (أَضِفْ عَمُودَ الْمَسَافَةِ إِلَى حَافَّةِ الصَّفِيحَةِ بِالْكِيلُومِتْرِ لِجَدْوَلِ الزَّلَازِلِ.)
    plate_lats, plate_lons = load_plate_boundary_points(plates_url)  # Load boundary points once. (حَمِّلْ نِقَاطَ الْحُدُودِ مَرَّةً وَاحِدَةً.)
    earth_radius_km = 6371.0  # Earth radius in kilometers for surface distance. (نِصْفُ قُطْرِ الْأَرْضِ بِالْكِيلُومِتْرِ لِحِسَابِ الْمَسَافَةِ عَلَى السَّطْحِ.)

    q_lat = np.radians(df["latitude"].to_numpy(dtype=float))[:, None]  # Convert quake latitudes to radians as a column. (حَوِّلْ خُطُوطَ عَرْضِ الزَّلَازِلِ إِلَى رَادْيَانَ كَعَمُودٍ.)
    q_lon = np.radians(df["longitude"].to_numpy(dtype=float))[:, None]  # Convert quake longitudes to radians as a column. (حَوِّلْ خُطُوطَ طُولِ الزَّلَازِلِ إِلَى رَادْيَانَ كَعَمُودٍ.)
    p_lat = np.radians(plate_lats)[None, :]  # Convert plate latitudes to radians as a row. (حَوِّلْ خُطُوطَ عَرْضِ الصَّفَائِحِ إِلَى رَادْيَانَ كَصَفٍّ.)
    p_lon = np.radians(plate_lons)[None, :]  # Convert plate longitudes to radians as a row. (حَوِّلْ خُطُوطَ طُولِ الصَّفَائِحِ إِلَى رَادْيَانَ كَصَفٍّ.)

    dlat = p_lat - q_lat  # Difference in latitude in radians. (الْفَرْقُ فِي خَطِّ الْعَرْضِ بِالرَّادْيَانِ.)
    dlon = p_lon - q_lon  # Difference in longitude in radians. (الْفَرْقُ فِي خَطِّ الطُّولِ بِالرَّادْيَانِ.)

    a = (  # Compute the Haversine intermediate term. (احْسِبِ الْحَدَّ الْوَسِيطَ فِي صِيغَةِ هَافَرْسَاين.)
        np.sin(dlat / 2.0) ** 2  # Square of half the latitude difference. (مُرَبَّعُ جَيْبِ نِصْفِ فَرْقِ خَطِّ الْعَرْضِ.)
        + np.cos(q_lat) * np.cos(p_lat) * (np.sin(dlon / 2.0) ** 2)  # Scale longitude step by cosine of latitude. (عَدِّلْ خُطْوَةَ خَطِّ الطُّولِ بِجَيْبِ تَمَامِ خَطِّ الْعَرْضِ.)
    )  # Finish computing term a. (أَنْهِ حِسَابَ الْحَدِّ الْأَوَّلِ.)
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))  # Convert term a into central angle in radians. (حَوِّلِ الْحَدَّ الْوَسِيطَ إِلَى زَاوِيَةٍ مَرْكَزِيَّةٍ بِالرَّادْيَانِ.)
    distances_km = earth_radius_km * c  # Multiply angle by Earth's radius to get kilometers. (اضْرِبِ الزَّاوِيَةَ فِي نِصْفِ قُطْرِ الْأَرْضِ لِلْحُصُولِ عَلَى الْكِيلُومِتْرَاتِ.)

    result = df.copy()  # Copy DataFrame so the original table is untouched. (انْسَخِ الْجَدْوَلَ حَتَّى لَا يَتَغَيَّرَ الْجَدْوَلُ الْأَصْلِيُّ.)
    result["distance_to_plate_km"] = distances_km.min(axis=1)  # Pick shortest distance to any boundary point per quake. (اخْتَرْ أَقْصَرَ مَسَافَةٍ إِلَى أَيِّ نُقْطَةِ حَدٍّ لِكُلِّ زِلْزَالٍ.)
    return result  # Return DataFrame with the new distance column. (أَرْجِعِ الْجَدْوَلَ مَعَ عَمُودِ الْمَسَافَةِ الْجَدِيدِ.)