# File: train.py (هَذَا الْمِلَفُّ اسْمُهُ train.py وَهُوَ لِتَدْرِيبِ النَّمُوذَجِ وَحِفْظِهِ)
import torch  # Imports PyTorch for tensor operations and saving files (يَسْتَوْرِدُ بَايْتُورْش لِلْعَمَلِيَّاتِ وَحِفْظِ الْمِلَفَّاتِ)
import torch.nn as nn  # Imports loss functions like MSELoss (يَسْتَوْرِدُ دَوَالَّ الْخَسَارَةِ لِقِيَاسِ الْخَطَأِ)
from data import make_shipping_data  # Imports our data helper from data.py (يَسْتَوْرِدُ دَالَّةَ الْبَيَانَاتِ مِنْ مِلَفِّ data.py)
from model import DelayPredictor  # Imports our neural network class from model.py (يَسْتَوْرِدُ صِنْفَ النَّمُوذَجِ مِنْ مِلَفِّ model.py)


def train(epochs: int = 200, lr: float = 0.05):  # Defines the training function with epoch count and learning rate (يُعَرِّفُ دَالَّةَ التَّدْرِيبِ مَعَ عَدَدِ الدَّوْرَاتِ وَسُرْعَةِ التَّعَلُّمِ)
    x_train, y_train, x_test, y_test = make_shipping_data()  # Unpacks train and test tensors (يَفُكُّ مَصْفُوفَاتِ التَّدْرِيبِ وَالِاخْتِبَارِ)
    model = DelayPredictor(in_features=4)  # Instantiates a fresh neural network (يُنْشِئُ نُسْخَةً جَدِيدَةً مِنَ الشَّبَكَةِ الْعَصَبِيَّةِ)
    criterion = nn.MSELoss()  # Mean Squared Error measures how far off predictions are (مِقْيَاسُ مَتَوَسِّطِ مُرَبَّعِ الْخَطَأِ لِحِسَابِ بُعْدِ التَّوَقُّعِ)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)  # Adam updates weights smartly using gradients (مُحَسِّنُ آدَم يُعَدِّلُ الْأَوْزَانَ بِذَكَاءٍ بِنَاءً عَلَى الْمَيْلِ)

    for epoch in range(epochs):  # Loops over the dataset multiple times (يُكَرِّرُ الْمُرُورَ عَلَى الْبَيَانَاتِ عِدَّةَ مَرَّاتٍ)
        optimizer.zero_grad()  # Clears old gradients so they do not pile up (يُصَفِّرُ التَّدَرُّجَاتِ الْقَدِيمَةَ حَتَّى لَا تَتَرَاكَمَ)
        preds = model(x_train)  # Runs forward() to get current delay predictions (يُشَغِّلُ النَّمُوذَجَ لِلْحُصُولِ عَلَى تَوَقُّعَاتِ التَّأْخِيرِ)
        loss = criterion(preds, y_train)  # Calculates the error between predictions and real answers (يَحْسُبُ الْخَطَأَ بَيْنَ التَّوَقُّعِ وَالْقِيمَةِ الْحَقِيقِيَّةِ)
        loss.backward()  # Backpropagation computes which weights caused the error (الِانْتِشَارُ الْعَكْسِيُّ يَحْسُبُ أَيُّ الْأَوْزَانِ سَبَّبَتِ الْخَطَأَ)
        optimizer.step()  # Applies the weight updates (يُطَبِّقُ تَعْدِيلَ الْأَوْزَانِ فِعْلِيًّا)

    with torch.no_grad():  # Disables gradient tracking during evaluation to save memory (يُوقِفُ تَتَبُّعَ التَّدَرُّجَاتِ أَثْنَاءَ الِاخْتِبَارِ لِتَوْفِيرِ الذَّاكِرَةِ)
        test_loss = criterion(model(x_test), y_test).item()  # .item() converts a 1-value tensor to a plain Python float (تُحَوِّلُ الْمَصْفُوفَةَ ذَاتَ الْقِيمَةِ الْوَاحِدَةِ إِلَى رَقْمٍ عَادِيٍّ)

    torch.save(model.state_dict(), "delay_model.pt")  # Saves only the learned weights dictionary to disk (يَحْفَظُ قَامُوسَ الْأَوْزَانِ الْمُتَعَلَّمَةِ فِي مِلَفٍّ)
    print(f"Test MSE: {test_loss:.2f}")  # Prints test error rounded to 2 decimal places (يَطْبَعُ خَطَأَ الِاخْتِبَارِ مُقَرَّبًا لِمَنْزِلَتَيْنِ عَشْرِيَّتَيْنِ)


if __name__ == "__main__":  # Runs train() only when executing train.py directly, not on import (يُشَغِّلُ train() عِنْدَ تَشْغِيلِ الْمِلَفِّ مُبَاشَرَةً فَقَطْ)
    train()  # Calls the training function (يَسْتَدْعِي دَالَّةَ التَّدْرِيبِ)
