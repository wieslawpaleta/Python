import urllib.request  # Built-in tool to download web pages/files over the internet (أَدَاةٌ مُدْمَجَةٌ لِتَحْمِيلِ الصَّفَحَاتِ وَالمِلَفَّاتِ مِنَ الإِنْتَرْنِتِ)
import xml.etree.ElementTree as ET  # Built-in XML parser; turns RSS text into a tree you can walk (مُحَلِّلُ XML مُدْمَجٌ يُحَوِّلُ النَّصَّ إِلَى شَجَرَةٍ تَتَنَقَّلُ فِيهَا)

FEED_URL = "https://feeds.bbci.co.uk/news/world/rss.xml"  # Constant string holding the RSS address we want to watch (نَصٌّ ثَابِتٌ يَحْمِلُ رَابِطَ التَّغْذِيَةِ الَّتِي نُرِيدُ مُرَاقَبَتَهَا)

def fetch_headlines(url: str, limit: int = 5) -> list[tuple[str, str]]:  # Defines a function taking a url and limit, returning a list of (title, link) pairs (تُعَرِّفُ دَالَّةً تَأْخُذُ رَابِطًا وَحَدًّا، وَتُرْجِعُ قَائِمَةً مِنْ أَزْوَاجِ عُنْوَانٍ وَرَابِطٍ)
    req = urllib.request.Request(  # Creates a request object so we can attach headers like a polite client (تُنْشِئُ كَائِنَ طَلَبٍ لِنُضِيفَ تَرْوِيسَاتٍ مِثْلَ عَمِيلٍ مُؤَدَّبٍ)
        url,  # Passes the target RSS URL into the request (تُمَرِّرُ رَابِطَ التَّغْذِيَةِ المَطْلُوبَ إِلَى الطَّلَبِ)
        headers={"User-Agent": "PulseWatch/0.1 (portfolio learner)"},  # Dict header telling servers who is asking so they don't block generic bots (قَامُوسُ تَرْوِيسَةٍ يُخْبِرُ الخَادِمَ مَنِ الطَّالِبُ حَتَّى لَا يَحْظُرَهُ)
    )  # Closes the Request(...) call (تُغْلِقُ اسْتِدْعَاءَ Request)
    with urllib.request.urlopen(req, timeout=10) as response:  # Opens the connection safely and auto-closes it; waits max 10 seconds (تَفْتَحُ الِاتِّصَالَ بِأَمَانٍ وَتُغْلِقُهُ تِلْقَائِيًّا؛ وَتَنْتَظِرُ 10 ثَوَانٍ كَحَدٍّ أَقْصَى)
        raw_xml = response.read()  # Reads all downloaded bytes from the network response into memory (تَقْرَأُ كُلَّ البَايْتَاتِ المُحَمَّلَةِ مِنَ الِاسْتِجَابَةِ إِلَى الذَّاكِرَةِ)

    root = ET.fromstring(raw_xml)  # Parses raw XML bytes into the top-level XML element (تُحَلِّلُ بَايْتَاتِ XML الخَامَ إِلَى العُنْصُرِ الرَّئِيسِيِّ لِلشَّجَرَةٍ)
    results: list[tuple[str, str]] = []  # Creates an empty list to collect our extracted headlines (تُنْشِئُ قَائِمَةً فَارِغَةً لِجَمْعِ العَنَاوِينِ المُسْتَخْرَجَةِ)

    for item in root.findall(".//item")[:limit]:  # Finds all <item> tags anywhere inside RSS, then slices only the first `limit` items (تَجِدُ كُلَّ وَسْمِ item دَاخِلَ RSS، ثُمَّ تَقْطَعُ أَوَّلَ عَدَدٍ حَسَبَ limit)
        title_el = item.find("title")  # Looks for the <title> child tag inside this <item> (تَبْحَثُ عَنِ الوَسْمِ الفَرْعِيِّ title دَاخِلَ هَذَا العُنْصُرِ)
        link_el = item.find("link")  # Looks for the <link> child tag inside this <item> (تَبْحَثُ عَنِ الوَسْمِ الفَرْعِيِّ link دَاخِلَ هَذَا العُنْصُرِ)

        title = (title_el.text or "").strip() if title_el is not None else "No title"  # Grabs text, falls back to empty string, trims spaces; safe if missing (تَأْخُذُ النَّصَّ وَتُزِيلُ المَسَافَاتِ؛ وَتَحْمِي نَفْسَهَا إِنْ كَانَ مَفْقُودًا)
        link = (link_el.text or "").strip() if link_el is not None else ""  # Same safe text extraction for the article URL (نَفْسُ الِاسْتِخْرَاجِ الآمِنِ لِلنَّصِّ لِرَابِطِ المَقَالِ)
        results.append((title, link))  # Appends a (title, link) tuple to the end of `results` (تُضِيفُ صَفًّا ثُنَائِيًّا (عُنْوَان، رَابِط) إِلَى نِهَايَةِ قَائِمَةِ results)

    return results  # Hands the finished list back to whoever called `fetch_headlines` (تُرْجِعُ القَائِمَةَ الجَاهِزَةَ إِلَى مَنِ اسْتَدْعَى الدَّالَّةَ)

if __name__ == "__main__":  # Runs this block ONLY when executing this file directly, not when imported (تُشَغِّلُ هَذَا الجُزْءَ فَقَطْ عِنْدَ تَشْغِيلِ المِلَفِّ مُبَاشَرَةً، لَا عِنْدَ اسْتِيرَادِهِ)
    for idx, (title, link) in enumerate(fetch_headlines(FEED_URL), start=1):  # Loops with a 1-based counter and unpacks each (title, link) pair (تَدُورُ بِعَدَّادٍ يَبْدَأُ مِنْ 1 وَتَفُكُّ كُلَّ زَوْجِ عُنْوَانٍ وَرَابِطٍ)
        print(f"{idx}. {title}\n   {link}")  # Formats and prints the numbered headline and its link to the console (تُنَسِّقُ وَتَطْبَعُ العُنْوَانَ المُرَقَّمَ وَرَابِطَهُ فِي الشَّاشَةِ)
