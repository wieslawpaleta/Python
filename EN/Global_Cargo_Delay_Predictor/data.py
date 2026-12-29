# File: data.py (هَذَا الْمِلَفُّ اسْمُهُ data.py وَهُوَ لِقِرَاءَةِ مِلَفِّ CSV وَتَقْسِيمِهِ إِلَى دُفَعَاتٍ)
import csv  # Imports Python's built-in CSV reader module (يَسْتَوْرِدُ وَحْدَةَ قِرَاءَةِ مِلَفَّاتِ CSV الْمُدْمَجَةِ فِي بَايْثُون)
import torch  # Imports PyTorch for tensors (يَسْتَوْرِدُ بَايْتُورْش لِإِنْشَاءِ الْمَصْفُوفَاتِ)
from torch.utils.data import Dataset, DataLoader, random_split  # Imports Dataset wrapper, batch loader, and split helper (يَسْتَوْرِدُ أَدَوَاتِ تَغْلِيفِ الْبَيَانَاتِ وَتَقْسِيمِهَا إِلَى دُفَعَاتٍ)

FEATURE_COLS = ["distance_km", "weather_risk", "port_congestion", "speed_knots"]  # Lists the 4 input column names in exact order (يُحَدِّدُ أَسْمَاءَ أَعْمِدَةِ الْمُدْخَلَاتِ الْأَرْبَعَةِ بِالتَّرْتِيبِ)
TARGET_COL = "delay_hours"  # Names the column holding the answer we want to predict (يُحَدِّدُ اسْمَ عَمُودِ النَّتِيجَةِ الْمَطْلُوبِ تَوَقُّعُهَا)


class ShippingCSVDataset(Dataset):  # Creates a custom PyTorch Dataset for our CSV rows (يُعَرِّفُ حَاوِيَةَ بَيَانَاتٍ مُخَصَّصَةً لِصُفُوفِ مِلَفِّ CSV)
    def __init__(self, csv_path: str):  # Runs once when you pass the CSV file path (تَعْمَلُ مَرَّةً وَاحِدَةً عِنْدَ تَمْرِيرِ مَسَارِ الْمِلَفِّ)
        rows_x = []  # Prepares an empty Python list for input features (يُجَهِّزُ قَائِمَةً فَارِغَةً لِتَخْزِينِ صِفَاتِ الرِّحْلَةِ)
        rows_y = []  # Prepares an empty Python list for target delay hours (يُجَهِّزُ قَائِمَةً فَارِغَةً لِتَخْزِينِ سَاعَاتِ التَّأْخِيرِ)

        with open(csv_path, mode="r", newline="", encoding="utf-8") as f:  # Opens the CSV safely and auto-closes it after reading (يَفْتَحُ الْمِلَفَّ لِلْقِرَاءَةِ وَيُغْلِقُهُ تِلْقَائِيًّا بَعْدَ الِانْتِهَاءِ)
            reader = csv.DictReader(f)  # Reads each row as a dictionary keyed by column header (يَقْرَأُ كُلَّ صَفٍّ كَقَامُوسٍ مَفَاتِيحُهُ أَسْمَاءُ الْأَعْمِدَةِ)
            for row in reader:  # Loops through every shipment row in the file (يَمُرُّ عَلَى كُلِّ رِحْلَةٍ دَاخِلَ الْمِلَفِّ)
                x_vals = [float(row[col]) for col in FEATURE_COLS]  # Converts the 4 text cells into float numbers (يُحَوِّلُ الْقِيَمَ الْأَرْبَعَ مِنْ نَصٍّ إِلَى أَرْقَامٍ عَشْرِيَّةٍ)
                y_val = float(row[TARGET_COL])  # Converts the delay cell into a float number (يُحَوِّلُ قِيمَةَ التَّأْخِيرِ إِلَى رَقْمٍ عَشْرِيٍّ)
                rows_x.append(x_vals)  # Appends this row's features to rows_x (يُضِيفُ صِفَاتِ هَذِهِ الرِّحْلَةِ إِلَى قَائِمَةِ rows_x)
                rows_y.append([y_val])  # Appends delay as a 1-item list to match (N, 1) shape (يُضِيفُ التَّأْخِيرَ كَقَائِمَةٍ مِنْ عُنْصُرٍ وَاحِدٍ لِيُطَابِقَ شَكْلَ الْمَصْفُوفَةِ)

        self.x = torch.tensor(rows_x, dtype=torch.float32)  # Converts all features into a 32-bit float tensor (يُحَوِّلُ كُلَّ الْمُدْخَلَاتِ إِلَى مَصْفُوفَةِ بَايْتُورْش)
        self.y = torch.tensor(rows_y, dtype=torch.float32)  # Converts all targets into a 32-bit float tensor (يُحَوِّلُ كُلَّ الْأَهْدَافِ إِلَى مَصْفُوفَةِ بَايْتُورْش)

        # Computes mean and std per column so big numbers like distance_km don't overwhelm small ones (يَحْسُبُ الْمُتَوَسِّطَ وَالِانْحِرَافَ لِتَوْحِيدِ مِقْيَاسِ الْأَرْقَامِ)
        self.mean = self.x.mean(dim=0, keepdim=True)  # .mean(dim=0) averages down the rows for each feature (يَحْسُبُ مُتَوَسِّطَ كُلِّ عَمُودٍ عَلَى حِدَةٍ)
        self.std = self.x.std(dim=0, keepdim=True).clamp(min=1e-6)  # .clamp(min=1e-6) prevents dividing by zero if a column is constant (يَمْنَعُ الْقِسْمَةَ عَلَى صِفْرٍ إِذَا ثَبَتَتِ الْقِيَمُ)
        self.x = (self.x - self.mean) / self.std  # Standardizes features to zero mean and unit variance (يُطَبِّعُ الْبَيَانَاتِ لِتَصْبِحَ مُتَوَازِنَةً لِلتَّدْرِيبِ)

    def __len__(self):  # Required Dataset method telling PyTorch how many rows exist (دَالَّةٌ إِجْبَارِيَّةٌ تُخْبِرُ بَايْتُورْش بِعَدَدِ الصُّفُوفِ)
        return self.x.shape[0]  # .shape[0] is the row count (يُرْجِعُ عَدَدَ الصُّفُوفِ فِي الْمَصْفُوفَةِ)

    def __getitem__(self, idx: int):  # Required Dataset method that fetches one (input, target) pair by index (دَالَّةٌ إِجْبَارِيَّةٌ تَجْلِبُ صَفًّا وَاحِدًا حَسَبَ رَقْمِهِ)
        return self.x[idx], self.y[idx]  # Returns features and target for row idx (يُرْجِعُ مُدْخَلَاتِ وَهَدَفَ الرِّحْلَةِ رَقْمَ idx)


def get_dataloaders(csv_path: str = "shipments.csv", batch_size: int = 32, train_ratio: float = 0.8):  # Builds train/test DataLoaders (تُجَهِّزُ مُحَمِّلَاتِ الدُّفَعَاتِ لِلتَّدْرِيبِ وَالِاخْتِبَارِ)
    dataset = ShippingCSVDataset(csv_path)  # Loads and normalizes the CSV dataset (يُحَمِّلُ مِلَفَّ CSV وَيُطَبِّعُ قِيَمَهُ)
    train_size = int(len(dataset) * train_ratio)  # Calculates how many rows go into training (يَحْسُبُ عَدَدَ صُفُوفِ التَّدْرِيبِ)
    test_size = len(dataset) - train_size  # Remainder goes to testing so no rows are dropped (الْبَاقِي يَذْهَبُ لِلِاخْتِبَارِ حَتَّى لَا يُفْقَدَ أَيُّ صَفٍّ)

    generator = torch.Generator().manual_seed(42)  # Creates a reproducible split generator (يُنْشِئُ مُوَلِّدًا ثَابِتًا لِجَعْلِ التَّقْسِيمِ قَابِلًا لِلتَّكْرَارِ)
    train_ds, test_ds = random_split(dataset, [train_size, test_size], generator=generator)  # Randomly splits Dataset into two subsets (يُقَسِّمُ الْبَيَانَاتِ عَشْوَائِيًّا إِلَى تَدْرِيبٍ وَاخْتِبَارٍ)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)  # Shuffles training batches every epoch to prevent order bias (يَخْلِطُ دُفَعَاتِ التَّدْرِيبِ كُلَّ دَوْرَةٍ لِمَنْعِ الِانْحِيَازِ)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False)  # Keeps test order fixed for clean evaluation (يُبْقِي تَرْتِيبَ الِاخْتِبَارِ ثَابِتًا لِلتَّقْيِيمِ الدَّقِيقِ)
    return train_loader, test_loader, dataset.mean, dataset.std  # Returns loaders plus normalization stats needed at inference (يُرْجِعُ الْمُحَمِّلَاتِ وَمُتَوَسِّطَ وَانْحِرَافَ التَّطْبِيعِ)
