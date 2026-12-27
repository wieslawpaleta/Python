# File: model.py (هَذَا الْمِلَفُّ اسْمُهُ model.py وَيَحْتَوِي عَلَى شَكْلِ الْمُخِّ الِاصْطِنَاعِيِّ)
import torch.nn as nn  # Imports neural network building blocks like layers and activations (يَسْتَوْرِدُ قِطَعَ بِنَاءِ الشَّبَكَاتِ الْعَصَبِيَّةِ مِثْلَ الطَّبَقَاتِ)


class DelayPredictor(nn.Module):  # Creates a custom PyTorch model class inheriting from nn.Module (يُعَرِّفُ نَمُوذَجًا يَرِثُ خَصَائِصَ nn.Module الْأَسَاسِيَّةَ)
    def __init__(self, in_features: int = 4):  # Constructor that runs once when you create the model (مُشَيِّدٌ يَعْمَلُ مَرَّةً وَاحِدَةً عِنْدَ إِنْشَاءِ النَّمُوذَجِ)
        super().__init__()  # Calls the parent nn.Module setup so PyTorch tracks parameters (يَسْتَدْعِي تَهْيِئَةَ الْأَبِ حَتَّى يَتَتَبَّعَ بَايْتُورْش الْأَوْزَانَ)
        self.net = nn.Sequential(  # Chains layers in order like an assembly line (يَرْبِطُ الطَّبَقَاتِ وَرَاءَ بَعْضِهَا كَخَطِّ إِنْتَاجٍ)
            nn.Linear(in_features, 16),  # Linear layer multiplies inputs by weights and adds bias (طَبَقَةٌ خَطِّيَّةٌ تَضْرِبُ الْمُدْخَلَاتِ فِي أَوْزَانٍ وَتُضِيفُ انْحِيَازًا)
            nn.ReLU(),  # Activation function that zeroes out negative numbers to learn curves (دَالَّةُ تَفْعِيلٍ تُصَفِّرُ السَّالِبَ لِتَعَلُّمِ الْمُنْحَنَيَاتِ)
            nn.Linear(16, 1),  # Final layer squashes 16 hidden values down to 1 predicted number (الطَّبَقَةُ الْأَخِيرَةُ تُخْرِجُ رَقْمًا وَاحِدًا لِلتَّأْخِيرِ)
        )  # Closes the Sequential container (يُغْلِقُ حَاوِيَةَ الطَّبَقَاتِ الْمُتَسَلْسِلَةِ)

    def forward(self, x):  # Defines how data flows forward through the model (يُحَدِّدُ كَيْفَ تَمُرُّ الْبَيَانَاتُ لِلْأَمَامِ دَاخِلَ النَّمُوذَجِ)
        return self.net(x)  # Passes input tensor x through self.net and returns predictions (يُمَرِّرُ الْمُدْخَلَ x عَبْرَ الشَّبَكَةِ وَيُرْجِعُ التَّوَقُّعَاتِ)
