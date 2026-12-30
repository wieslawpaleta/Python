# File: data.py (هَذَا الْمِلَفُّ اسْمُهُ data.py وَيُحَوِّلُ أَسْمَاءَ الْمَوَانِئِ إِلَى أَرْقَامٍ لِلشَّبَكَةِ)
import csv  # Imports Python's built-in CSV reader (يَسْتَوْرِدُ قَارِئَ مِلَفَّاتِ CSV الْمُدْمَجَ فِي بَايْثُون)
import torch  # Imports PyTorch for tensors (يَسْتَوْرِدُ بَايْتُورْش لِصُنْعِ الْمَصْفُوفَاتِ)
from torch.utils.data import Dataset, DataLoader, random_split  # Imports dataset and batching utilities (يَسْتَوْرِدُ أَدَوَاتِ تَغْلِيفِ الْبَيَانَاتِ وَتَقْسِيمِهَا)

NUM_COLS = ["distance_km", "weather_risk", "port_congestion", "speed_knots"]  # Numeric feature columns (أَعْمِدَةُ الْأَرْقَامِ الْحِسَابِيَّةِ)
TARGET_COL = "delay_hours"  # Target delay column (عَمُودُ سَاعَاتِ التَّأْخِيرِ الْمَطْلُوبِ تَوَقُّعُهَا)


class ShippingPortsDataset(Dataset):  # Custom Dataset holding origin ID, destination ID, numeric features, and target (حَاوِيَةُ بَيَانَاتٍ تَحْمِلُ رَقْمَ الْمِينَاءَيْنِ وَالْأَرْقَامِ وَالْهَدَفِ)
    def __init__(self, csv_path: str):  # Runs once when loading the CSV (تَعْمَلُ مَرَّةً وَاحِدَةً عِنْدَ تَحْمِيلِ الْمِلَفِّ)
        raw_origins = []  # Stores raw origin port strings (تَخْزِنُ أَسْمَاءَ مَوَانِئِ الِانْطِلَاقِ كَنَصٍّ)
        raw_dests = []  # Stores raw destination port strings (تَخْزِنُ أَسْمَاءَ مَوَانِئِ الْوُصُولِ كَنَصٍّ)
        rows_num = []  # Stores numeric rows (تَخْزِنُ الصُّفُوفَ الرَّقْمِيَّةَ)
        rows_y = []  # Stores delay targets (تَخْزِنُ قِيَمَ التَّأْخِيرِ)

        with open(csv_path, mode="r", newline="", encoding="utf-8") as f:  # Opens CSV safely (يَفْتَحُ الْمِلَفَّ بِأَمَانٍ)
            reader = csv.DictReader(f)  # Reads rows as dictionaries keyed by header names (يَقْرَأُ كُلَّ صَفٍّ كَقَامُوسٍ بِأَسْمَاءِ الْأَعْمِدَةِ)
            for row in reader:  # Iterates over every shipment row (يَمُرُّ عَلَى كُلِّ رِحْلَةٍ)
                raw_origins.append(row["origin_port"].strip())  # .strip() removes accidental spaces around port code (تُزِيلُ الْمَسَافَاتِ الزَّائِدَةَ حَوْلَ رَمْزِ الْمِينَاءِ)
                raw_dests.append(row["dest_port"].strip())  # Cleans destination port code (تُنَظِّفُ رَمْزَ مِينَاءِ الْوُصُولِ)
                rows_num.append([float(row[c]) for c in NUM_COLS])  # Converts numeric columns to floats (تُحَوِّلُ الْأَعْمِدَةَ الرَّقْمِيَّةَ إِلَى أَرْقَامٍ عَشْرِيَّةٍ)
                rows_y.append([float(row[TARGET_COL])])  # Converts target delay to float inside a 1-item list (تُحَوِّلُ التَّأْخِيرَ إِلَى رَقْمٍ عَشْرِيٍّ دَاخِلَ قَائِمَةٍ)

        unique_ports = sorted(set(raw_origins) | set(raw_dests))  # set() removes duplicates; | unions both sets; sorted() fixes order (تُزِيلُ التَّكْرَارَ وَتَدْمِجُ الْمَوَانِئَ وَتُرَتِّبُهَا)
        self.port_to_idx = {"<UNK>": 0}  # Index 0 is reserved for unknown ports seen later in predict.py (الرَّقْمُ ٠ مَحْجُوزٌ لِأَيِّ مِينَاءٍ غَرِيبٍ يَظْهَرُ لَاحِقًا)
        for port in unique_ports:  # Loops through unique port codes (تَمُرُّ عَلَى أَسْمَاءِ الْمَوَانِئِ الْفَرِيدَةِ)
            self.port_to_idx[port] = len(self.port_to_idx)  # Assigns next integer ID to each port (تُعْطِي كُلَّ مِينَاءٍ رَقْمًا صَحِيحًا تَسَلْسُلِيًّا)

        self.origin_idx = torch.tensor([self.port_to_idx.get(p, 0) for p in raw_origins], dtype=torch.long)  # .get(p, 0) falls back to 0 if missing (تُحَوِّلُ مَوَانِئَ الِانْطِلَاقِ إِلَى أَرْقَامٍ صَحِيحَةٍ)
        self.dest_idx = torch.tensor([self.port_to_idx.get(p, 0) for p in raw_dests], dtype=torch.long)  # Converts destination ports to long ints for Embedding (تُحَوِّلُ مَوَانِئَ الْوُصُولِ إِلَى أَرْقَامٍ لِلتَّضْمِينِ)

        x_num = torch.tensor(rows_num, dtype=torch.float32)  # Numeric features tensor (مَصْفُوفَةُ الْأَرْقَامِ الْحِسَابِيَّةِ)
        self.mean = x_num.mean(dim=0, keepdim=True)  # Column averages for standardization (مُتَوَسِّطُ كُلِّ عَمُودٍ لِلتَّطْبِيعِ)
        self.std = x_num.std(dim=0, keepdim=True).clamp(min=1e-6)  # Column standard deviations, safe from zero (انْحِرَافُ كُلِّ عَمُودٍ مَعَ حِمَايَةٍ مِنَ الصِّفْرِ)
        self.x_num = (x_num - self.mean) / self.std  # Standardizes numeric features (يُطَبِّعُ الْأَرْقَامَ لِتَتَوَازَنَ)
        self.y = torch.tensor(rows_y, dtype=torch.float32)  # Targets tensor (مَصْفُوفَةُ الْأَهْدَافِ)

    def __len__(self):  # Returns total number of rows (يُرْجِعُ عَدَدَ الصُّفُوفِ الْكُلِّيَّ)
        return self.y.shape[0]  # Row count from y (عَدَدُ الصُّفُوفِ مِنْ مَصْفُوفَةِ الْهَدَفِ)

    def __getitem__(self, idx: int):  # Returns one sample tuple (يُرْجِعُ عَيِّنَةً وَاحِدَةً بِرَقْمِهَا)
        return (self.origin_idx[idx], self.dest_idx[idx], self.x_num[idx]), self.y[idx]  # Tuple of inputs and target (زَوْجُ الْمُدْخَلَاتِ وَالْهَدَفِ)


def get_dataloaders(csv_path: str = "shipments.csv", batch_size: int = 32, train_ratio: float = 0.8):  # Builds loaders and metadata (تُجَهِّزُ الْمُحَمِّلَاتِ وَبَيَانَاتِ التَّرْمِيزِ)
    dataset = ShippingPortsDataset(csv_path)  # Loads dataset (تُحَمِّلُ مَجْمُوعَةَ الْبَيَانَاتِ)
    train_size = int(len(dataset) * train_ratio)  # Training split count (عَدَدُ صُفُوفِ التَّدْرِيبِ)
    test_size = len(dataset) - train_size  # Testing split count (عَدَدُ صُفُوفِ الِاخْتِبَارِ)

    generator = torch.Generator().manual_seed(42)  # Reproducible split generator (مُوَلِّدٌ ثَابِتٌ لِتَكْرَارِ التَّقْسِيمِ بِنَفْسِ الشَّكْلِ)
    train_ds, test_ds = random_split(dataset, [train_size, test_size], generator=generator)  # Splits dataset (تُقَسِّمُ الْبَيَانَاتِ)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)  # Shuffled train batches (دُفَعَاتُ تَدْرِيبٍ مَخْلُوطَةٌ)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False)  # Ordered test batches (دُفَعَاتُ اخْتِبَارٍ مُرَتَّبَةٌ)
    return train_loader, test_loader, dataset.mean, dataset.std, dataset.port_to_idx  # Returns everything needed for train & save (تُرْجِعُ كُلَّ مَا يَلْزَمُ لِلتَّدْرِيبِ وَالْحِفْظِ)
