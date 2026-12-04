import pandas as pd  # Bring in pandas so we can work with data tables easily (نَجِيبُ مَكْتَبَةَ بَانْدَاس عَشَان نِقْدَر نِشْتَغَل عَلَى جَدَاوِلِ الْبَيَانَاتِ بِسُهُولَةٍ)

raw_rows = [  # Create two months of sample transactions so subscriptions repeat (نِعْمَل لِسْتَة عَمَلِيَّات تَجْرِيبِيَّة لِشَهْرَيْن عَشَان الِاشْتِرَاكَات تِتْكَرَّر)
    {"date": "2026-11-01", "merchant": "Netflix", "amount": "-15.99"},  # November Netflix payment (دَفْعَة نِتْفْلِكْس فِي شَهْر نُوفَمْبِر)
    {"date": "2026/11/03", "merchant": "Local Grocery", "amount": "-64.50"},  # November grocery shopping with slash date format (مَشْتَرَيَات بَقَالَة فِي نُوفَمْبِر بِتَارِيخ فِيهِ شَرْطَات مَائِلَة)
    {"date": "2026-11-05", "merchant": "Spotify", "amount": "-10.99"},  # November Spotify payment (دَفْعَة سْبُوتِيفَاي فِي شَهْر نُوفَمْبِر)
    {"date": "2026-11-10", "merchant": "Salary Deposit", "amount": "2500.00"},  # November salary coming in (مُرَتَّب دَاخِل فِي شَهْر نُوفَمْبِر)
    {"date": "2026-12-01", "merchant": "Netflix", "amount": "-15.99"},  # Second Netflix payment in December at the same price (دَفْعَة نِتْفْلِكْس تَانِيَة فِي دِيسَمْبِر بِنَفْس السِّعْر)
    {"date": "2026-12-04", "merchant": "Local Grocery", "amount": "-52.00"},  # December grocery shopping (مَشْتَرَيَات بَقَالَة فِي دِيسَمْبِر)
    {"date": "2026-12-05", "merchant": "Spotify", "amount": "-10.99"},  # Second Spotify payment in December at the same price (دَفْعَة سْبُوتِيفَاي تَانِيَة فِي دِيسَمْبِر بِنَفْس السِّعْر)
    {"date": "2026-12-10", "merchant": "Salary Deposit", "amount": "2500.00"},  # December salary coming in (مُرَتَّب دَاخِل فِي دِيسَمْبِر)
]  # Close the sample transactions list (نِقْفِل لِسْتَة الْعَمَلِيَّات التَّجْرِيبِيَّة)

df = pd.DataFrame(raw_rows)  # Turn the list of rows into a data table (نِحَوَّل اللِّسْتَة لِجَدْوَل بَيَانَات)

df["date"] = pd.to_datetime(df["date"], format="mixed")  # Convert date strings into real dates even with mixed formats (نِحَوَّل التَّوَارِيخ الْمَكْتُوبَة لِتَوَارِيخ حَقِيقِيَّة حَتَّى لَو أَشْكَالُهَا مُخْتَلِفَة)

df["amount"] = df["amount"].astype(float)  # Convert amount text into decimal numbers so we can do math (نِحَوَّل الْمَبَالِغ النَّصِّيَّة لَأَرْقَام عَشْرِيَّة عَشَان نِقْدَر نَحْسِب)

df["spending"] = df["amount"].apply(lambda x: abs(x) if x < 0 else 0.0)  # Store positive expenses in spending and 0.0 for income (نِخَلِّي الْمَصْرُوفَات رَقْم مُوجَب وَالدَّخْل صِفْر)

def detect_category(merchant_name):  # Define a helper function to guess the category from merchant name (نِعْمَل دَالَّة صَغِيرَة تِخَمِّن الْفِئَة مِنْ اسْم الْمَكَان)
    name = merchant_name.lower()  # Lowercase the name so matching ignores uppercase/lowercase differences (نِحَوِّل الْحُرُوف لِصَغِيرَة عَشَان الْمُطَابَقَة مَا تِفْرِقْش بَيْن كَبِير وَصَغِير)
    if "netflix" in name or "spotify" in name:  # Check if it is Netflix or Spotify (نِشُوف لَو الْمَكَان نِتْفْلِكْس أَوْ سْبُوتِيفَاي)
        return "Subscription"  # Return Subscription as the category (نِرَجَّع فِئَة اشْتِرَاك)
    if "grocery" in name:  # Check if it is a grocery store (نِشُوف لَو مَحَل بَقَالَة)
        return "Groceries"  # Return Groceries as the category (نِرَجَّع فِئَة بَقَالَة)
    if "salary" in name:  # Check if it is a salary deposit (نِشُوف لَو إِيدَاع مُرَتَّب)
        return "Income"  # Return Income as the category (نِرَجَّع فِئَة دَخْل)
    return "Other"  # Fallback category when nothing above matches (فِئَة أُخْرَى لَو مَا طَابَقْش أَيّ حَاجَة مِن اللِّي فَات)

df["category"] = df["merchant"].apply(detect_category)  # Apply detect_category to every row to build the category column (نِشَغَّل دَالَّة التَّصْنِيف عَلَى كُلّ سَطْر عَشَان نِعْمَل عَمُود الْفِئَة)

df["is_recurring"] = False  # Default all rows to False before checking repeats (نِفْتَرِض إِنّ كُلّ السُّطُور False لَحَدّ مَا نِتَأَكَّد مِن التَّكْرَار)

spending_df = df[df["spending"] > 0].copy()  # Filter only spending rows so income is not checked as a subscription (نَاخُد سُطُور الصَّرْف بَس عَشَان نِتْجَاهَل الدَّخْل)

for merchant, group in spending_df.groupby("merchant"):  # Group spending by merchant and check each group (نِقَسِّم الصَّرْف حَسَب اسْم الْمَكَان وَنِلِفّ عَلَى كُلّ مَجْمُوعَة)
    if len(group) < 2:  # Skip merchants that only appeared once (نِفَوِّت الْأَمَاكِن اللِّي ظَهَرَت مَرَّة وَاحِدَة بَس)
        continue  # Move to the next merchant group (نِرُوح لِلْمَجْمُوعَة اللِّي بَعْدَهَا)

    amounts = group["spending"].tolist()  # Collect spending values for this merchant into a list (نِجْمَع قِيَم الصَّرْف لِلْمَكَان دَه فِي لِسْتَة)
    price_spread = max(amounts) - min(amounts)  # Measure the difference between highest and lowest charge (نِحْسِب الْفَرْق بَيْن أَكْبَر مَبْلَغ وَأَقَلّ مَبْلَغ)

    if price_spread <= 1.0:  # Mark as recurring if payments stay within 1.00 of each other (نِعْتَبِرُه مُتَكَرِّر لَو فَرْق الْمَبَالِغ مَا زَادْش عَن 1.00)
        df.loc[group.index, "is_recurring"] = True  # Set is_recurring to True on those matching rows in df (نِخَلِّي is_recurring بِـ True فِي السُّطُور الْمُطَابِقَة جُوَّة الْجَدْوَل الْأَسَاسِي)

df["year_month"] = df["date"].dt.to_period("M").astype(str)  # Add a YYYY-MM column like "2026-11" for monthly grouping (نِضِيف عَمُود شَهْر زَيّ "2026-11" عَشَان التَّجْمِيع الشَّهْرِي)

df.to_csv("powerbi_final_transactions.csv", index=False)  # Save the final table to CSV without row index numbers (نِحْفَظ الْجَدْوَل النِّهَائِي فِي مَلَفّ CSV بِدُون أَرْقَام سُطُور زِيَادَة)

print("Saved powerbi_final_transactions.csv with 2 months of data!")  # Confirm that the script finished successfully (نِطْبَع رِسَالَة تَأْكِيد إِنّ السْكِرِبْت خَلَّص بِنَجَاح)