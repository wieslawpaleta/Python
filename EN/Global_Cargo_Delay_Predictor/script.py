# File: make_ports_csv.py (هَذَا الْمِلَفُّ اسْمُهُ make_ports_csv.py وَيُعِيدُ صُنْعَ shipments.csv مَعَ الْمَوَانِئِ)
import csv  # Imports Python's built-in CSV writer (يَسْتَوْرِدُ أَدَاةَ كِتَابَةِ مِلَفَّاتِ CSV الْمُدْمَجَةِ فِي بَايْثُون)
import random  # Imports Python's random number generator (يَسْتَوْرِدُ مُوَلِّدَ الْأَرْقَامِ الْعَشْوَائِيَّةِ)

random.seed(42)  # Fixes random choices so the dataset is repeatable (يُثَبِّتُ الْعَشْوَائِيَّةَ لِتَبْقَى الْبَيَانَاتُ ثَابِتَةً)
ports = ["SGSIN", "NLRTM", "USLAX", "CNSHA", "AEJEA", "DEHAM"]  # Sample UN/LOCODE port codes (رُمُوزُ مَوَانِئَ عَالَمِيَّةٍ تَجْرِيبِيَّةٍ)

with open("shipments.csv", mode="w", newline="", encoding="utf-8") as f:  # Opens shipments.csv for writing and replaces old content (يَفْتَحُ الْمِلَفَّ لِلْكِتَابَةِ وَيَسْتَبْدِلُ الْقَدِيمَ)
    writer = csv.writer(f)  # Creates a CSV row writer (يُنْشِئُ كَائِنًا يَكْتُبُ صُفُوفَ CSV)
    writer.writerow(["origin_port", "dest_port", "distance_km", "weather_risk", "port_congestion", "speed_knots", "delay_hours"])  # Writes the new header row (يَكْتُبُ صَفَّ الْعَنَاوِينِ الْجَدِيدَ)

    for _ in range(500):  # Generates 500 sample rows (يُوَلِّدُ ٥٠٠ صَفٍّ تَجْرِيبِيًّا)
        origin, dest = random.sample(ports, 2)  # Picks two different ports for origin and destination (يَخْتَارُ مِينَائَيْنِ مُخْتَلِفَيْنِ لِلِانْطِلَاقِ وَالْوُصُولِ)
        dist = round(random.uniform(500, 18000), 1)  # Random distance in km (مَسَافَةٌ عَشْوَائِيَّةٌ بِالْكِيلُومِتْرِ)
        weather = round(random.uniform(0.0, 1.0), 2)  # Random weather risk between 0 and 1 (خَطَرُ طَقْسٍ بَيْنَ ٠ وَ١)
        congestion = round(random.uniform(0.0, 1.0), 2)  # Random port congestion between 0 and 1 (ازْدِحَامُ مِينَاءٍ بَيْنَ ٠ وَ١)
        speed = round(random.uniform(10.0, 24.0), 1)  # Random vessel speed in knots (سُرْعَةُ سَفِينَةٍ بِالْعُقْدَةِ)
        delay = round(dist * 0.001 + weather * 18 + congestion * 12 - speed * 0.4 + random.gauss(0, 3), 2)  # Computes target delay hours (يَحْسُبُ سَاعَاتِ التَّأْخِيرِ الْمُسْتَهْدَفَةِ)
        writer.writerow([origin, dest, dist, weather, congestion, speed, delay])  # Writes one complete row (يَكْتُبُ صَفًّا كَامِلًا دَاخِلَ الْمِلَفِّ)
