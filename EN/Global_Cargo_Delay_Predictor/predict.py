# File: predict.py (هَذَا الْمِلَفُّ اسْمُهُ predict.py وَيَتَنَبَّأُ بِالتَّأْخِيرِ مَعَ أَسْمَاءِ الْمَوَانِئِ)
import torch  # Imports PyTorch (يَسْتَوْرِدُ بَايْتُورْش)
from model import DelayPredictor  # Imports model class (يَسْتَوْرِدُ صِنْفَ النَّمُوذَجِ)


def predict_delay(origin_port: str, dest_port: str, distance_km: float, weather_risk: float, port_congestion: float, speed_knots: float):  # Predicts using port codes (تَتَنَبَّأُ بِاسْتِخْدَامِ رُمُوزِ الْمَوَانِئِ)
    checkpoint = torch.load("delay_model.pt", weights_only=True)  # Loads saved checkpoint (يُحَمِّلُ مِلَفَّ النَّمُوذَجِ الْمَحْفُوظِ)
    port_to_idx = checkpoint["port_to_idx"]  # Loads port-to-ID map (يَسْتَرْجِعُ قَامُوسَ تَحْوِيلِ الْمَوَانِئِ)

    model = DelayPredictor(num_ports=len(port_to_idx), emb_dim=8, num_features=4)  # Rebuilds matching model (تُعِيدُ بِنَاءَ النَّمُوذَجِ بِنَفْسِ الْحَجْمِ)
    model.load_state_dict(checkpoint["model"])  # Loads trained weights (تُرَكِّبُ الْأَوْزَانَ الْمُتَعَلَّمَةَ)
    model.eval()  # Inference mode (وَضْعُ التَّنَبُّؤِ)

    o_idx = torch.tensor([port_to_idx.get(origin_port.strip(), 0)], dtype=torch.long)  # Maps origin port to ID, or 0 if unseen (يُحَوِّلُ مِينَاءَ الِانْطِلَاقِ إِلَى رَقْمٍ أَوْ ٠)
    d_idx = torch.tensor([port_to_idx.get(dest_port.strip(), 0)], dtype=torch.long)  # Maps destination port to ID, or 0 if unseen (يُحَوِّلُ مِينَاءَ الْوُصُولِ إِلَى رَقْمٍ أَوْ ٠)

    raw_num = torch.tensor([[distance_km, weather_risk, port_congestion, speed_knots]], dtype=torch.float32)  # Numeric inputs (الْمُدْخَلَاتُ الرَّقْمِيَّةُ)
    norm_num = (raw_num - checkpoint["mean"]) / checkpoint["std"]  # Applies training scaling (يُطَبِّقُ نَفْسَ تَطْبِيعِ التَّدْرِيبِ)

    with torch.no_grad():  # Disables autograd (يُوقِفُ حِسَابَ الْمُشْتَقَّاتِ)
        return model(o_idx, d_idx, norm_num).item()  # Returns predicted hours (يُرْجِعُ السَّاعَاتِ الْمُتَوَقَّعَةَ)


if __name__ == "__main__":  # Demo run (تَجْرِبَةٌ مُبَاشِرَةٌ)
    hours = predict_delay("SGSIN", "NLRTM", 15200.0, 0.7, 0.85, 14.0)  # Singapore to Rotterdam example (مِثَالٌ مِنْ سِنْغَافُورَةَ إِلَى رُوتِرْدَامَ)
    print(f"Predicted delay: {hours:.2f} hours")  # Prints delay (يَطْبَعُ التَّأْخِيرَ)
