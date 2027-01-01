# Global Cargo Delay Predictor (PyTorch + FastAPI)

# مُتَنَبِّئُ تَأْخِيرِ الشَّحْنِ الْعَالَمِيِّ (PyTorch + FastAPI)

A clean, end-to-end machine learning portfolio project that predicts maritime container arrival delays in hours using **PyTorch** (with learned UN/LOCODE port embeddings via `nn.Embedding`) and serves real-time predictions via **FastAPI** with automated **pytest** coverage.

مَشْرُوعُ تَعَلُّمٍ آلِيٍّ مُتَكَامِلٌ وَمُنَظَّمٌ يَتَنَبَّأُ بِتَأْخِيرِ وُصُولِ حَاوِيَاتِ الشَّحْنِ الْبَحْرِيِّ بِالسَّاعَاتِ بِاسْتِخْدَامِ **بَايْتُورْش (PyTorch)** (مَعَ تَضْمِينِ الْمَوَانِئِ عَبْرَ `nn.Embedding`)، وَيُقَدِّمُ تَوَقُّعَاتٍ فَوْرِيَّةً عَبْرَ **فَاسْتْ أَي بِ آي (FastAPI)** مَعَ اخْتِبَارَاتٍ تِلْقَائِيَّةٍ بِـ **pytest**.

---

## Project Structure / هَيْكَلُ الْمَشْرُوعِ

| File | Description (English) | الْوَصْفُ (الْعَرَبِيَّةُ) |
| :--- | :--- | :--- |
| `make_ports_csv.py` | Generates a sample `shipments.csv` with port codes and voyage features. | يُوَلِّدُ مِلَفَّ `shipments.csv` تَجْرِيبِيًّا مَعَ رُمُوزِ الْمَوَانِئِ وَصِفَاتِ الرِّحْلَةِ. |
| `data.py` | Loads CSV via `Dataset`/`DataLoader`, maps ports to IDs (`<UNK>` fallback), and standardizes numeric features. | يَقْرَأُ CSV عَبْرَ `Dataset`/`DataLoader`، وَيُرَمِّزُ الْمَوَانِئَ (مَعَ `<UNK>`)، وَيُطَبِّعُ الْأَرْقَامَ. |
| `model.py` | Defines `DelayPredictor`, combining `nn.Embedding` port vectors with numeric inputs. | يُعَرِّفُ `DelayPredictor` الَّذِي يَدْمِجُ مُتَّجَهَاتِ الْمَوَانِئِ مَعَ الْمُدْخَلَاتِ الرَّقْمِيَّةِ. |
| `train.py` | Trains the model in mini-batches and saves `model`, `mean`, `std`, and `port_to_idx` in `delay_model.pt`. | يُدَرِّبُ النَّمُوذَجَ بِالدُّفَعَاتِ وَيَحْفَظُ الْأَوْزَانَ وَالتَّطْبِيعَ وَالْقَامُوسَ فِي `delay_model.pt`. |
| `predict.py` | Python helper for loading `delay_model.pt` and predicting a single voyage delay. | دَالَّةُ بَايْثُون لِتَحْمِيلِ `delay_model.pt` وَالتَّنَبُّؤِ بِتَأْخِيرِ رِحْلَةٍ وَاحِدَةٍ. |
| `api.py` | FastAPI server exposing `/health` and `/predict` with Pydantic validation and lifespan loading. | خَادِمُ فَاسْتْ أَي بِ آي يُوَفِّرُ `/health` وَ`/predict` مَعَ التَّحَقُّقِ مِنَ الْبَيَانَاتِ. |
| `tests/test_api.py` | Automated `pytest` suite testing both integration (`/health`, `/predict`) and schema rejection (`422`). | مَجْمُوعَةُ اخْتِبَارَاتِ `pytest` لِفَحْصِ التَّكَامُلِ وَرَفْضِ الْبَيَانَاتِ الْخَاطِئَةِ (`422`). |

---

## Setup & Installation / التَّثْبِيتُ وَالْإِعْدَادُ

Install the required dependencies using the same Python interpreter you run your scripts with:

ثَبِّتِ الْمَكْتَبَاتِ الْمَطْلُوبَةَ بِاسْتِخْدَامِ نَفْسِ مُفَسِّرِ بَايْثُون الَّذِي تُشَغِّلُ بِهِ الْمَشْرُوعَ:

```powershell
python -m pip install torch fastapi uvicorn pytest httpx
```

---

## Quickstart / التَّشْغِيلُ السَّرِيعُ

### 1. Generate Sample Data / تَوْلِيدُ الْبَيَانَاتِ التَّجْرِيبِيَّةِ

```powershell
python make_ports_csv.py
```

### 2. Train & Save the Model / تَدْرِيبُ النَّمُوذَجِ وَحِفْظُهُ

```powershell
python train.py
```

This creates `delay_model.pt` containing the trained weights alongside `mean`, `std`, and `port_to_idx` to prevent train-serve skew.

يُنْشِئُ هَذَا الْأَمْرُ مِلَفَّ `delay_model.pt` الَّذِي يَحْتَوِي عَلَى الْأَوْزَانِ وَمُتَوَسِّطِ وَانْحِرَافِ التَّطْبِيعِ وَقَامُوسِ الْمَوَانِئِ.

### 3. Run the FastAPI Server / تَشْغِيلُ خَادِمِ فَاسْتْ أَي بِ آي

```powershell
python -m uvicorn api:app --reload
```

Open interactive Swagger docs at `http://127.0.0.1:8000/docs`.

افْتَحْ صَفْحَةَ التَّوْثِيقِ التَّفَاعُلِيَّةَ عَلَى الرَّابِطِ `http://127.0.0.1:8000/docs`.

### 4. Run Tests / تَشْغِيلُ الِاخْتِبَارَاتِ

```powershell
python -m pytest -v
```

---

## Example API Request / مِثَالُ طَلَبٍ لِلْوَاجِهَةِ الْبَرْمَجِيَّةِ

**Endpoint:** `POST /predict`

```json
{
  "origin_port": "SGSIN",
  "dest_port": "NLRTM",
  "distance_km": 15200.0,
  "weather_risk": 0.7,
  "port_congestion": 0.85,
  "speed_knots": 14.0
}
```

**Response / الِاسْتِجَابَةُ:**

```json
{
  "predicted_delay_hours": 31.42
}
```