# File: data.py (هَذَا الْمِلَفُّ اسْمُهُ data.py وَهُوَ لِتَجْهِيزِ الْبَيَانَاتِ)
import torch  # Imports PyTorch, the main library we use for tensors and neural networks (يَسْتَوْرِدُ مَكْتَبَةَ بَايْتُورْش لِلْمَصْفُوفَاتِ وَالشَّبَكَاتِ الْعَصَبِيَّةِ)


def make_shipping_data(num_samples: int = 500):  # Defines a function that creates fake shipping rows (يُعَرِّفُ دَالَّةً تَصْنَعُ بَيَانَاتِ شَحْنٍ تَجْرِيبِيَّةً)
    torch.manual_seed(42)  # Locks the random number generator so you get the same numbers every run (يُثَبِّتُ الْعَشْوَائِيَّةَ لِتَظْهَرَ نَفْسُ الْأَرْقَامِ كُلَّ مَرَّةٍ)

    # Creates 500 rows x 4 features: [distance_norm, weather_risk, port_congestion, speed_ratio] (يَصْنَعُ جَدْوَلًا مِنْ ٥٠٠ صَفٍّ وَ٤ صِفَاتٍ لِكُلِّ رِحْلَةٍ)
    features = torch.rand(num_samples, 4)  # torch.rand() fills a tensor with random numbers between 0 and 1 (دَالَّةُ rand تَمْلَأُ الْمَصْفُوفَةَ بِأَرْقَامٍ عَشْوَائِيَّةٍ بَيْنَ ٠ وَ١)

    # Computes a simple rule for target delay hours using matrix-style math (يَحْسُبُ سَاعَاتِ التَّأْخِيرِ الْمُسْتَهْدَفَةَ بِمُعَادَلَةٍ بَسِيطَةٍ)
    weights = torch.tensor([[12.0], [18.0], [10.0], [-6.0]])  # torch.tensor() wraps Python lists into a PyTorch tensor (تُحَوِّلُ الْقَائِمَةَ إِلَى مَصْفُوفَةِ بَايْتُورْش)
    delay_hours = features @ weights + torch.randn(num_samples, 1) * 2.0  # @ multiplies matrices; torch.randn() adds realistic noise (عَلَامَةُ @ تَضْرِبُ الْمَصْفُوفَاتِ وَrandn تُضِيفُ ضَجِيجًا وَاقِعِيًّا)

    split = int(num_samples * 0.8)  # int() chops off decimals so we can slice at 80% (تُحَوِّلُ الرَّقْمَ إِلَى صَحِيحٍ لِتَقْسِيمِ الْبَيَانَاتِ بِنِسْبَةِ ٨٠٪)
    x_train, x_test = features[:split], features[split:]  # Slices the first 80% for training and the rest for testing (تَقْطَعُ أَوَّلَ ٨٠٪ لِلتَّدْرِيبِ وَالْبَاقِيَ لِلِاخْتِبَارِ)
    y_train, y_test = delay_hours[:split], delay_hours[split:]  # Same split for the target delay answers (نَفْسُ التَّقْسِيمِ لِقِيَمِ التَّأْخِيرِ الْمَطْلُوبَةِ)
    return x_train, y_train, x_test, y_test  # Hands all four tensors back to whoever called this function (تُرْجِعُ الْأَرْبَعَ مَصْفُوفَاتٍ لِمَنِ اسْتَدْعَى الدَّالَّةَ)
