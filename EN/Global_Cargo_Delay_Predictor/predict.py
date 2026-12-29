# File: predict.py (هَذَا الْمِلَفُّ اسْمُهُ predict.py وَهُوَ لِلتَّنَبُّؤِ بِرِحْلَةٍ جَدِيدَةٍ بِنَفْسِ مِقْيَاسِ التَّدْرِيبِ)
import torch  # Imports PyTorch to load saved files and do math (يَسْتَوْرِدُ بَايْتُورْش لِتَحْمِيلِ الْمِلَفِّ الْمَحْفُوظِ وَالْعَمَلِيَّاتِ)
from model import DelayPredictor  # Imports our neural network skeleton from model.py (يَسْتَوْرِدُ هَيْكَلَ الشَّبَكَةِ الْعَصَبِيَّةِ مِنْ model.py)


def predict_delay(distance_km: float, weather_risk: float, port_congestion: float, speed_knots: float):  # Defines the prediction function with raw units (يُعَرِّفُ دَالَّةَ التَّنَبُّؤِ بِالْوَحَدَاتِ الْحَقِيقِيَّةِ)
    checkpoint = torch.load("delay_model.pt", weights_only=True)  # Loads the dictionary we saved in train.py safely (يُحَمِّلُ الْقَامُوسَ الَّذِي حَفِظْنَاهُ فِي train.py بِأَمَانٍ)

    model = DelayPredictor(in_features=4)  # Builds an empty model with 4 inputs (يَبْنِي نَمُوذَجًا فَارِغًا بِأَرْبَعَةِ مُدْخَلَاتٍ)
    model.load_state_dict(checkpoint["model"])  # Pastes the trained weights back into the model (يُرَكِّبُ الْأَوْزَانَ الْمُتَعَلَّمَةَ دَاخِلَ النَّمُوذَجِ)
    model.eval()  # Switches off training-only modes like dropout (يُحَوِّلُ النَّمُوذَجَ إِلَى وَضْعِ التَّنَبُّؤِ فَقَطْ)

    mean = checkpoint["mean"]  # Grabs the column averages from training time (يَسْحَبُ مُتَوَسِّطَاتِ الْأَعْمِدَةِ مِنْ وَقْتِ التَّدْرِيبِ)
    std = checkpoint["std"]  # Grabs the column spreads (std) from training time (يَسْحَبُ انْحِرَافَاتِ الْأَعْمِدَةِ مِنْ وَقْتِ التَّدْرِيبِ)

    raw_sample = torch.tensor([[distance_km, weather_risk, port_congestion, speed_knots]], dtype=torch.float32)  # Wraps 1 shipment into a (1, 4) float tensor (يَضَعُ رِحْلَةً وَاحِدَةً فِي مَصْفُوفَةِ بَايْتُورْش)
    norm_sample = (raw_sample - mean) / std  # Applies the exact same normalization formula as data.py (يُطَبِّقُ نَفْسَ مُعَادَلَةِ التَّطْبِيعِ الَّتِي فِي data.py)

    with torch.no_grad():  # Turns off gradient tracking so prediction is faster and lighter (يُوقِفُ حِسَابَ الْمُشْتَقَّاتِ لِتَسْرِيعِ التَّنَبُّؤِ)
        pred_hours = model(norm_sample).item()  # Runs the normalized input through the model and grabs 1 float (يُدْخِلُ الْبَيَانَاتِ الْمُطَبَّعَةَ وَيَسْتَخْرِجُ رَقْمَ السَّاعَاتِ)
    return pred_hours  # Returns the predicted delay in hours (يُرْجِعُ التَّأْخِيرَ الْمُتَوَقَّعَ بِالسَّاعَاتِ)


if __name__ == "__main__":  # Runs a test prediction only if you run predict.py directly (يُشَغِّلُ تَجْرِبَةً فَقَطْ إِذَا شَغَّلْتَ predict.py مُبَاشَرَةً)
    hours = predict_delay(8500.0, 0.75, 0.8, 13.5)  # Calls the function with a long, stormy, congested voyage (يَسْتَدْعِي الدَّالَّةَ لِرِحْلَةٍ طَوِيلَةٍ وَعَاصِفَةٍ وَمُزْدَحِمَةٍ)
    print(f"Predicted delay: {hours:.2f} hours")  # Prints the answer rounded to 2 decimal places (يَطْبَعُ النَّتِيجَةَ مُقَرَّبَةً لِرَقْمَيْنِ عَشْرِيَّيْنِ)
