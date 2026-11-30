import pandas as pd  # Bring in pandas so we can work with tables of data easily (نَجِيبُ مَكْتَبَةَ بَانْدَاس عَشَان نِقْدَر نِشْتَغَل عَلَى جَدَاوِلِ البَيَانَاتِ بِسُهُولَةٍ)

raw_rows = [  # Create a sample list of messy transactions to test our script (نِعْمَل لِسْتَة تَجْرِيبِيَّة مِن عَمَلِيَّاتٍ غَيْرِ مُنَظَّمَةٍ عَشَان نِجَرَّب الكُود)
    {"date": "2026-11-01", "merchant": "Netflix", "amount": "-15.99"},  # One sample row with date, place name, and negative amount (سَطْر تَجْرِيبِي فِيهِ تَارِيخ وَاسْم مَكَان وَمَبْلَغ بِالسَّالِب)
    {"date": "2026/11/03", "merchant": "Local Grocery", "amount": "-64.50"},  # Another row using slashes in the date format (سَطْر تَانِي بِتَارِيخ مَكْتُوب بِشَرْطَات مَائِلَة)
    {"date": "2026-11-05", "merchant": "Spotify", "amount": "-10.99"},  # A subscription payment row (سَطْر دَفْعِ اشْتِرَاكٍ)
    {"date": "2026-11-10", "merchant": "Salary Deposit", "amount": "2500.00"},  # A positive amount showing money coming in (مَبْلَغ مُوجَب بِيْبَيِّن فُلُوس دَاخِلَة)
]  # Close the list of sample rows (نِقْفِل لِسْتَة السُّطُور التَّجْرِيبِيَّة)

df = pd.DataFrame(raw_rows)  # Turn that list of dictionaries into a proper spreadsheet-like table (نِحَوَّل اللِّسْتَة لِجَدْوَل زَيّ جَدْوَل الإِكْسِل)

df["date"] = pd.to_datetime(df["date"], format="mixed")  # Convert text dates into real dates even if formats differ (نِحَوَّل التَّوَارِيخ المَكْتُوبَة لِتَوَارِيخ حَقِيقِيَّة حَتَّى لَو شَكْلُهَا مُخْتَلِف)

df["amount"] = df["amount"].astype(float)  # Turn text numbers into decimal numbers so we can do math (نِحَوَّل الأَرْقَام النَّصِّيَّة لَأَرْقَام عَشْرِيَّة عَشَان نِقْدَر نَحْسِب)

df["spending"] = df["amount"].apply(lambda x: abs(x) if x < 0 else 0.0)  # Make spending a positive number for expenses, and 0 for income (نِخَلِّي المَصْرُوفَات رَقْم مُوجَب وَالدَّخْل صِفْر)

def detect_category(merchant_name):  # Define a helper function to guess the category from the merchant name (نِعْمَل دَالَّة صَغِيرَة تِخَمِّن الفِئَة مِن اسْم المَكَان)
    name = merchant_name.lower()  # Make text lowercase so matching is not case-sensitive (نِحَوِّل الحُرُوف لِصَغِيرَة عَشَان المُطَابَقَة مَا تِفْرِقْش بَيْن كَبِير وَصَغِير)
    if "netflix" in name or "spotify" in name:  # Check if the merchant is a known streaming subscription (نِشُوف لَو المَكَان اشْتِرَاك بَثّ مَعْرُوف)
        return "Subscription"  # Label it as a Subscription (نِسَمِّيهِ اشْتِرَاكًا)
    if "grocery" in name:  # Check if it is a grocery store (نِشُوف لَو مَحَل بِقَالَة أَو سُوبَر مَارْكِت)
        return "Groceries"  # Label it as Groceries (نِسَمِّيهِ بَقَالَةً)
    if "salary" in name:  # Check if it is a salary deposit (نِشُوف لَو إِيدَاع مُرَتَّب)
        return "Income"  # Label it as Income (نِسَمِّيهِ دَخْلًا)
    return "Other"  # Use Other if nothing above matched (نِحُطُّه تَحْتَ أُخْرَى لَو مَا طَابَقْش حَاجَة مِن اللِّي فَات)

df["category"] = df["merchant"].apply(detect_category)  # Run our category function on every row to create a new column (نِشَغَّل دَالَّة التَّصْنِيف عَلَى كُلّ سَطْر عَشَان نِعْمَل عَمُود جَدِيد)

df.to_csv("powerbi_transactions.csv", index=False)  # Save the clean table as a CSV file without extra row numbers for Power BI (نِحْفَظ الجَدْوَل النَّظِيف كَمَلَفّ CSV بِدُون أَرْقَام سُطُور زِيَادَة عَشَان بَاوَرْ بِي آي)

print("Saved powerbi_transactions.csv successfully!")  # Print a quick message to confirm the file was saved (نِطْبَع رِسَالَة سَرِيعَة تَأْكِيد إِنّ المَلَفّ اتْحَفَظ بِنَجَاح)