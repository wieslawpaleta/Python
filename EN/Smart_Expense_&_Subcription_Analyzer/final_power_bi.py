import pandas as pd  # Bring in pandas so we can work with data tables easily (نَجِيبُ مَكْتَبَةَ بَانْدَاس عَشَان نِقْدَر نِشْتَغَل عَلَى جَدَاوِلِ البَيَانَاتِ بِسُهُولَةٍ)

df = pd.read_csv("powerbi_transactions_enriched.csv")  # Load the enriched CSV file from Step 2 (نِحَمِّل مَلَفّ الـ CSV اللِّي فِيهِ الاشْتِرَاكَات مِن الخُطْوَة التَّانِيَة)

df["date"] = pd.to_datetime(df["date"])  # Convert the date text back into real datetime values (نِرَجَّع عَمُود التَّارِيخ لِتَوَارِيخ حَقِيقِيَّة نِقْدَر نِتْعَامَل مَعَاهَا)

df["year_month"] = df["date"].dt.to_period("M").astype(str)  # Extract year and month like "2026-11" as text for clean grouping (نِطَلَّع السَّنَة وَالشَّهْر زَيّ "2026-11" كَنَصّ عَشَان التَّجْمِيع يِبْقَى نَظِيف)

df.to_csv("powerbi_final_transactions.csv", index=False)  # Save the final dataset ready to import into Power BI (نِحْفَظ البَيَانَات النِّهَائِيَّة الجَاهِزَة لِلدُّخُول عَلَى بَاوَرْ بِي آي)

print("Final Power BI dataset saved as powerbi_final_transactions.csv!")  # Print a quick confirmation message (نِطْبَع رِسَالَة سَرِيعَة تَأْكِيد إِنّ المَلَفّ النِّهَائِي اتْحَفَظ)