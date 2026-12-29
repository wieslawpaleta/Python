# File: train.py (هَذَا الْمِلَفُّ اسْمُهُ train.py وَيُدَرِّبُ النَّمُوذَجَ عَلَى دُفَعَاتِ CSV)
import torch  # Imports PyTorch for saving checkpoints and tensor math (يَسْتَوْرِدُ بَايْتُورْش لِحِفْظِ النَّمُوذَجِ وَالْعَمَلِيَّاتِ)
import torch.nn as nn  # Imports loss functions (يَسْتَوْرِدُ دَوَالَّ الْخَسَارَةِ)
from data import get_dataloaders  # Imports our new DataLoader builder from data.py (يَسْتَوْرِدُ دَالَّةَ مُحَمِّلَاتِ الْبَيَانَاتِ مِنْ data.py)
from model import DelayPredictor  # Reuses our neural network class from model.py (يُعِيدُ اسْتِخْدَامَ صِنْفِ النَّمُوذَجِ مِنْ model.py)


def train(csv_path: str = "shipments.csv", epochs: int = 100, lr: float = 0.01):  # Trains using mini-batches (تُدَرِّبُ النَّمُوذَجَ بِالدُّفَعَاتِ الصَّغِيرَةِ)
    train_loader, test_loader, mean, std = get_dataloaders(csv_path=csv_path)  # Gets batched loaders and scaling stats (تَجْلِبُ مُحَمِّلَاتِ الدُّفَعَاتِ وَأَرْقَامَ التَّطْبِيعِ)
    model = DelayPredictor(in_features=4)  # Creates the neural network with 4 inputs (تُنْشِئُ الشَّبَكَةَ الْعَصَبِيَّةَ بِأَرْبَعَةِ مُدْخَلَاتٍ)
    criterion = nn.MSELoss()  # Measures squared prediction error (تَقِيسُ مُرَبَّعَ الْخَطَأِ بَيْنَ التَّوَقُّعِ وَالْوَاقِعِ)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)  # Updates weights using Adam (تُحَدِّثُ الْأَوْزَانَ بِمُحَسِّنِ آدَم)

    for epoch in range(epochs):  # Loops over all epochs (تَدُورُ عَبْرَ جَمِيعِ دَوْرَاتِ التَّدْرِيبِ)
        model.train()  # Ensures training behavior is active (تَتَأَكَّدُ أَنَّ وَضْعَ التَّدْرِيبِ مُفَعَّلٌ)
        for batch_x, batch_y in train_loader:  # Loops one mini-batch at a time instead of the whole file (تَمُرُّ عَلَى دُفْعَةٍ صَغِيرَةٍ فِي كُلِّ مَرَّةٍ بَدَلَ الْمِلَفِّ كَامِلًا)
            optimizer.zero_grad()  # Resets gradients for this batch (تُصَفِّرُ التَّدَرُّجَاتِ لِهَذِهِ الدُّفْعَةِ)
            preds = model(batch_x)  # Predicts delay for the current batch (تَتَنَبَّأُ بِالتَّأْخِيرِ لِلدُّفْعَةِ الْحَالِيَّةِ)
            loss = criterion(preds, batch_y)  # Computes batch error (تَحْسُبُ خَطَأَ الدُّفْعَةِ)
            loss.backward()  # Computes gradients via backpropagation (تَحْسُبُ التَّدَرُّجَاتِ بِالِانْتِشَارِ الْعَكْسِيِّ)
            optimizer.step()  # Applies weight updates (تُعَدِّلُ الْأَوْزَانَ)

    model.eval()  # Switches to evaluation mode (تُحَوِّلُ النَّمُوذَجَ إِلَى وَضْعِ التَّقْيِيمِ)
    total_loss, total_rows = 0.0, 0  # Tracks weighted MSE across all test batches (تَجْمَعُ الْخَطَأَ وَعَدَدَ الصُّفُوفِ لِحِسَابِ مَتَوَسِّطٍ دَقِيقٍ)
    with torch.no_grad():  # Disables gradient tracking during testing (تُوقِفُ حِسَابَ التَّدَرُّجَاتِ أَثْنَاءَ الِاخْتِبَارِ)
        for batch_x, batch_y in test_loader:  # Evaluates every test batch (تُقَيِّمُ كُلَّ دُفْعَةِ اخْتِبَارٍ)
            batch_loss = criterion(model(batch_x), batch_y).item()  # Gets average MSE for this batch (تَجْلِبُ مُتَوَسِّطَ الْخَطَأِ لِهَذِهِ الدُّفْعَةِ)
            total_loss += batch_loss * batch_x.size(0)  # Multiplies by batch size so small last batches don't skew average (تَضْرِبُ فِي حَجْمِ الدُّفْعَةِ لِتَفَادِي تَشْوِيهِ الْمُتَوَسِّطِ)
            total_rows += batch_x.size(0)  # Adds batch row count (تُضِيفُ عَدَدَ صُفُوفِ الدُّفْعَةِ)

    test_mse = total_loss / max(total_rows, 1)  # Computes overall test MSE (تَحْسُبُ مَتَوَسِّطَ خَطَأِ الِاخْتِبَارِ الْإِجْمَالِيَّ)
    torch.save({"model": model.state_dict(), "mean": mean, "std": std}, "delay_model.pt")  # Saves weights AND scaling stats together (تَحْفَظُ الْأَوْزَانَ مَعَ قِيَمِ التَّطْبِيعِ مَعًا)
    print(f"Test MSE: {test_mse:.2f}")  # Prints final test error (تَطْبَعُ خَطَأَ الِاخْتِبَارِ النِّهَائِيَّ)


if __name__ == "__main__":  # Runs training when executed directly (تُشَغِّلُ التَّدْرِيبَ عِنْدَ تَشْغِيلِ الْمِلَفِّ مُبَاشَرَةً)
    train()  # Calls train() (تَسْتَدْعِي دَالَّةَ التَّدْرِيبِ)
