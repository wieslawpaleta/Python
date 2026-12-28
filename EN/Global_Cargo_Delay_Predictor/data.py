# File: data.py (هَذَا الْمِلَفُّ اسْمُهُ data.py وَهُوَ لِتَجْهِيزِ الْبَيَانَاتِ)
import csv 
import torch  # Imports PyTorch, the main library we use for tensors and neural networks (يَسْتَوْرِدُ مَكْتَبَةَ بَايْتُورْش لِلْمَصْفُوفَاتِ وَالشَّبَكَاتِ الْعَصَبِيَّةِ)
from torch.utils.data import Dataset, DataLoader, random_split

FEATURE_COLS = ["distance_km", "weather_risk", "port_congestion", "speed_knots"]
TARGET_COL = "delay_hours"

class ShippingCSVDataset(Dataset):
    def __init__(self, csv_path: str):
        with open(csv_path, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                x_vals = [float(row[col]) for col in FEATURE_COLS]
                y_val = float(row[TARGET_COL])
                rows_x.append(x_vals)
                rows_y.append([y_val])

            self.x = torch.tensor(rows_x, dtype=torch.float32)
            self.y = torch.tensor(rows_y, dtype=torch.float32)

            self.mean = self.x.mean(dim=0, keepdim=True)
            self.std = self.x.std(dim=0, keepdim=True).clamp(min=1e-6)
            self.x = (self.x - self.mean) / self.std

        def __len__(self):
            return self.x.shape[0]

        def __getitem__(self, idx: int):
            return self.x[idx], self.y[idx]

    def get_dataloaders(csv_path: str = "shipmetns.csv", batch_size: int = 32, train_ratio: float = 0.8):
        dataset = ShippingCSVDataset(csv_path) 
        train_size = int(len(dataset) * train_ratio)
        test_size = len(dataset) - train_size

-