# File: predict.py (هَذَا الْمِلَفُّ اسْمُهُ predict.py وَهُوَ لِلتَّنَبُّؤِ بِرِحْلَةٍ جَدِيدَةٍ)
import torch  # Imports PyTorch for loading weights and building sample tensors (يَسْتَوْرِدُ بَايْتُورْش لِتَحْمِيلِ الْأَوْزَانِ وَبِنَاءِ مُدْخَلٍ جَدِيدٍ)
from model import DelayPredictor  # Imports the model architecture so weights have a matching skeleton (يَسْتَوْرِدُ هَيْكَلَ النَّمُوذَجِ لِتَطَابُقِ الْأَوْزَانِ)


def predict_delay(distance_norm: float, weather_risk: float, port_congestion: float, speed_ratio: float):  # Defines prediction helper (يُعَرِّفُ دَالَّةً لِتَوَقُّعِ التَّأْخِيرِ)
    model = DelayPredictor(in_features=4)  # Creates the architecture before loading saved numbers (يُبْنِي هَيْكَلَ النَّمُوذَجِ قَبْلَ تَحْمِيلِ الْأَرْقَامِ الْمَحْفُوظَةِ)
    state = torch.load("delay_model.pt", weights_only=True)  # Safely loads only tensor weights from disk (يُحَمِّلُ الْأَوْزَانَ فَقَطْ بِأَمَانٍ مِنَ الْمِلَفِّ)
    model.load_state_dict(state)  # Puts the saved weights back into the model layers (يُرَكِّبُ الْأَوْزَانَ الْمَحْفُوظَةَ دَاخِلَ طَبَقَاتِ النَّمُوذَجِ)
    model.eval()  # Switches layers like dropout/batchnorm into inference mode (يُحَوِّلُ النَّمُوذَجَ إِلَى وَضْعِ التَّنَبُّؤِ بَدَلَ التَّدْرِيبِ)

    sample = torch.tensor([[distance_norm, weather_risk, port_congestion, speed_ratio]])  # Wraps 1 shipment into a (1, 4) batch tensor (يَضَعُ رِحْلَةً وَاحِدَةً فِي مَصْفُوفَةِ دُفْعَةٍ بِشَكْلِ (١، ٤))
    with torch.no_grad():  # Skips autograd overhead during prediction (يَتَجَاهَلُ حِسَابَ الْمُشْتَقَّاتِ أَثْنَاءَ التَّنَبُّؤِ)
        hours = model(sample).item()  # Runs the model and extracts the predicted hours as a float (يُشَغِّلُ النَّمُوذَجَ وَيَسْتَخْرِجُ السَّاعَاتِ كَرَقْمٍ عَشْرِيٍّ)
    return hours  # Returns the predicted delay in hours (يُرْجِعُ التَّأْخِيرَ الْمُتَوَقَّعَ بِالسَّاعَاتِ)


if __name__ == "__main__":  # Runs a demo route when executing predict.py directly (يُشَغِّلُ مِثَالًا تَجْرِيبِيًّا عِنْدَ تَشْغِيلِ الْمِلَفِّ مُبَاشَرَةً)
    print(f"Predicted delay (hours): {predict_delay(0.8, 0.7, 0.6, 0.5):.2f}")  # Prints predicted delay for a stormy, congested route (يَطْبَعُ التَّأْخِيرَ الْمُتَوَقَّعَ لِمَسَارٍ عَاصِفٍ وَمُزْدَحِمٍ)
