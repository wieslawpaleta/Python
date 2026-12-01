import pandas as pd  # Bring in pandas so we can work with data tables easily (نَجِيبُ مَكْتَبَةَ بَانْدَاس عَشَان نِقْدَر نِشْتَغَل عَلَى جَدَاوِلِ البَيَانَاتِ بِسُهُولَةٍ)

df = pd.read_csv("powerbi_transactions.csv")  # Load the clean CSV file we created in Step 1 (نِحَمِّل مَلَفّ الـ CSV النَّظِيف اللِّي عَمَلْنَاه فِي الخُطْوَة الأُولَى)

df["date"] = pd.to_datetime(df["date"])  # Make sure the date column is treated as real dates again (نِتَأَكَّد إِنّ عَمُود التَّارِيخ مَعْمُول كَتَوَارِيخ حَقِيقِيَّة تَانِي)

df["is_recurring"] = False  # Start by assuming no transaction is recurring until we prove otherwise (نِبْدَأ بِافْتِرَاض إِنّ مَا فِيش عَمَلِيَّة مُتَكَرِّرَة لَحَدّ مَا نِثْبِت العَكْس)

spending_df = df[df["spending"] > 0].copy()  # Make a separate copy of only money spent so income is ignored (نِعْمَل نُسْخَة لَوَحْدَهَا لِلْفُلُوس اللِّي اتْصَرَفَت بَس عَشَان نِتْجَاهَل الدَّخْل)

for merchant, group in spending_df.groupby("merchant"):  # Group spending rows by merchant and loop through each group (نِقَسِّم المَصْرُوفَات حَسَب اسْم المَكَان وَنِلِفّ عَلَى كُلّ مَجْمُوعَة)
    if len(group) < 2:  # If a merchant shows up only once, it cannot be a repeat subscription yet (لَو المَكَان ظَهَر مَرَّة وَاحِدَة بَس، مَا يِنْفَعْش يِكُون اشْتِرَاك مُتَكَرِّر لِسَّه)
        continue  # Skip to the next merchant group (نِفَوِّت لِلْمَجْمُوعَة اللِّي بَعْدَهَا)

    amounts = group["spending"].tolist()  # Grab all spending amounts for this merchant as a simple list (نَاخُد كُلّ مَبَالِغ الصَّرْف لِلْمَكَان دَه فِي لِسْتَة بَسِيطَة)
    price_spread = max(amounts) - min(amounts)  # Check how much the highest and lowest payment differ (نِشُوف الفَرْق بَيْن أَعْلَى دَفْعَة وَأَقَلّ دَفْعَة قَدّ إِيه)

    if price_spread <= 1.0:  # Treat it as recurring if prices stay within 1.00 unit of each other (نِعْتَبِرُه مُتَكَرِّر لَو فَرْق الأَسْعَار مَا زَادْش عَن 1.00)
        df.loc[group.index, "is_recurring"] = True  # Mark all matching rows in the main table as recurring (نِعَلِّم كُلّ السُّطُور اللِّي طَابَقَت فِي الجَدْوَل الأَسَاسِي إِنَّهَا مُتَكَرِّرَة)

df.to_csv("powerbi_transactions_enriched.csv", index=False)  # Save the updated table to a new CSV file for Power BI (نِحْفَظ الجَدْوَل الجَدِيد فِي مَلَفّ CSV تَانِي عَشَان بَاوَرْ بِي آي)

print("Updated file saved as powerbi_transactions_enriched.csv!")  # Print a quick confirmation message (نِطْبَع رِسَالَة سَرِيعَة تَأْكِيد إِنّ المَلَفّ الجَدِيد اتْحَفَظ)