# File: api.py (هَذَا الْمِلَفُّ اسْمُهُ api.py وَهُوَ خَادِمُ الْوِبِ الَّذِي يَسْتَقْبِلُ طَلَبَاتِ التَّنَبُّؤِ)
from contextlib import asynccontextmanager  # Imports helper to run startup/shutdown code cleanly (يَسْتَوْرِدُ أَدَاةً لِتَنْفِيذِ كُودِ الْبِدَايَةِ وَالْإِغْلَاقِ بِشَكْلٍ مُنَظَّمٍ)
from fastapi import FastAPI  # Imports the FastAPI web framework class (يَسْتَوْرِدُ إِطَارَ عَمَلِ فَاسْتْ أَي بِ آي لِبِنَاءِ الْخَادِمِ)
from pydantic import BaseModel, Field  # Imports data validation tools for JSON request bodies (يَسْتَوْرِدُ أَدَوَاتِ التَّحَقُّقِ مِنْ صِحَّةِ بَيَانَاتِ JSON الْقَادِمَةِ)
import torch  # Imports PyTorch for tensor math and inference (يَسْتَوْرِدُ بَايْتُورْش لِلْعَمَلِيَّاتِ وَالتَّنَبُّؤِ)
from model import DelayPredictor  # Imports our embedding-enabled PyTorch model class (يَسْتَوْرِدُ صِنْفَ النَّمُوذَجِ الْعَصَبِيِّ مِنْ model.py)

STATE = {}  # Dictionary holding the loaded model, scaling stats, and port map in memory (قَامُوسٌ يَحْفَظُ النَّمُوذَجَ وَالتَّطْبِيعَ وَقَامُوسَ الْمَوَانِئِ فِي الذَّاكِرَةِ)


class ShipmentRequest(BaseModel):  # Defines and validates the JSON shape clients must send (يُعَرِّفُ شَكْلَ بَيَانَاتِ JSON الْمَطْلُوبَةِ وَيَتَحَقَّقُ مِنْهَا)
    origin_port: str = Field(..., min_length=2, examples=["SGSIN"])  # Origin UN/LOCODE string (رَمْزُ مِينَاءِ الِانْطِلَاقِ)
    dest_port: str = Field(..., min_length=2, examples=["NLRTM"])  # Destination UN/LOCODE string (رَمْزُ مِينَاءِ الْوُصُولِ)
    distance_km: float = Field(..., gt=0, examples=[15200.0])  # Route distance must be greater than 0 (مَسَافَةُ الرِّحْلَةِ وَيَجِبُ أَنْ تَكُونَ أَكْبَرَ مِنْ صِفْرٍ)
    weather_risk: float = Field(..., ge=0.0, le=1.0, examples=[0.7])  # Weather score clamped between 0 and 1 (خَطَرُ الطَّقْسِ بَيْنَ ٠ وَ١)
    port_congestion: float = Field(..., ge=0.0, le=1.0, examples=[0.85])  # Congestion score between 0 and 1 (ازْدِحَامُ الْمِينَاءِ بَيْنَ ٠ وَ١)
    speed_knots: float = Field(..., gt=0, examples=[14.0])  # Vessel speed must be greater than 0 (سُرْعَةُ السَّفِينَةِ وَيَجِبُ أَنْ تَكُونَ أَكْبَرَ مِنْ صِفْرٍ)


@asynccontextmanager  # Marks this generator as FastAPI's lifespan handler (يَجْعَلُ هَذِهِ الدَّالَّةَ مَسْؤُولَةً عَنْ دَوْرَةِ حَيَاةِ الْخَادِمِ)
async def lifespan(app: FastAPI):  # Runs before the server starts accepting traffic (تَعْمَلُ قَبْلَ أَنْ يَبْدَأَ الْخَادِمُ بِاسْتِقْبَالِ الطَّلَبَاتِ)
    checkpoint = torch.load("delay_model.pt", weights_only=True)  # Loads saved weights, mean, std, and vocab once (تُحَمِّلُ مِلَفَّ النَّمُوذَجِ مَرَّةً وَاحِدَةً)
    port_to_idx = checkpoint["port_to_idx"]  # Extracts port-to-integer dictionary (تَسْتَخْرِجُ قَامُوسَ تَحْوِيلِ الْمَوَانِئِ)
    model = DelayPredictor(num_ports=len(port_to_idx), emb_dim=8, num_features=4)  # Rebuilds matching architecture (تُعِيدُ بِنَاءَ النَّمُوذَجِ بِنَفْسِ الْحَجْمِ)
    model.load_state_dict(checkpoint["model"])  # Loads trained weights (تُرَكِّبُ الْأَوْزَانَ الْمُتَعَلَّمَةَ)
    model.eval()  # Switches to inference mode (تُحَوِّلُ النَّمُوذَجَ إِلَى وَضْعِ التَّنَبُّؤِ)

    STATE["model"] = model  # Stores model for reuse across requests (تَخْزِنُ النَّمُوذَجَ لِإِعَادَةِ الِاسْتِخْدَامِ)
    STATE["mean"] = checkpoint["mean"]  # Stores feature means (تَخْزِنُ مُتَوَسِّطَاتِ التَّطْبِيعِ)
    STATE["std"] = checkpoint["std"]  # Stores feature standard deviations (تَخْزِنُ انْحِرَافَاتِ التَّطْبِيعِ)
    STATE["port_to_idx"] = port_to_idx  # Stores port lookup map (تَخْزِنُ قَامُوسَ الْمَوَانِئِ)
    yield  # Pauses here while the API serves requests (تَتَوَقَّفُ هُنَا طِيلَةَ فَتْرَةِ تَشْغِيلِ الْخَادِمِ)
    STATE.clear()  # Frees references when shutting down (تُفَرِّغُ الْقَامُوسَ عِنْدَ إِيقَافِ الْخَادِمِ)


app = FastAPI(title="Global Cargo Delay API", lifespan=lifespan)  # Creates the FastAPI app with lifespan loading (يُنشِئُ تَطْبِيقَ فَاسْتْ أَي بِ آي مَعَ التَّحْمِيلِ الْمُسْبَقِ)


@app.get("/health")  # Registers a GET health-check route (يُسَجِّلُ مَسَارًا لِلتَّأَكُّدِ مِنْ أَنَّ الْخَادِمَ يَعْمَلُ)
def health():  # Simple readiness endpoint for monitoring (نِقْطَةُ فَحْصٍ بَسِيطَةٌ لِلْجَاهِزِيَّةِ)
    return {"status": "ok", "model_loaded": "model" in STATE}  # Returns JSON status object (يُرْجِعُ حَالَةَ الْخَادِمِ بِصِيغَةِ JSON)


@app.post("/predict")  # Registers a POST endpoint that accepts JSON shipment data (يُسَجِّلُ نِقْطَةَ POST لِاسْتِقْبَالِ بَيَانَاتِ الرِّحْلَةِ)
def predict_endpoint(req: ShipmentRequest):  # Receives validated ShipmentRequest object (تَسْتَقْبِلُ طَلَبًا تَمَّ التَّحَقُّقُ مِنْ صِحَّتِهِ)
    port_to_idx = STATE["port_to_idx"]  # Grabs port vocab from memory (تَجْلِبُ قَامُوسَ الْمَوَانِئِ مِنَ الذَّاكِرَةِ)
    o_idx = torch.tensor([port_to_idx.get(req.origin_port.strip(), 0)], dtype=torch.long)  # Maps origin port ID or 0 for unknown (تُحَوِّلُ مِينَاءَ الِانْطِلَاقِ إِلَى رَقْمٍ أَوْ ٠)
    d_idx = torch.tensor([port_to_idx.get(req.dest_port.strip(), 0)], dtype=torch.long)  # Maps destination port ID or 0 for unknown (تُحَوِّلُ مِينَاءَ الْوُصُولِ إِلَى رَقْمٍ أَوْ ٠)

    raw_num = torch.tensor([[req.distance_km, req.weather_risk, req.port_congestion, req.speed_knots]], dtype=torch.float32)  # Builds (1, 4) tensor (تَبْنِي مَصْفُوفَةَ الْأَرْقَامِ)
    norm_num = (raw_num - STATE["mean"]) / STATE["std"]  # Applies exact training normalization (تُطَبِّقُ نَفْسَ تَطْبِيعِ التَّدْرِيبِ)

    with torch.no_grad():  # Disables autograd for fast inference (تُوقِفُ حِسَابَ الْمُشْتَقَّاتِ لِسُرْعَةِ التَّنَبُّؤِ)
        pred_hours = STATE["model"](o_idx, d_idx, norm_num).item()  # Runs forward pass and extracts float (تُشَغِّلُ النَّمُوذَجَ وَتَسْتَخْرِجُ السَّاعَاتِ)

    return {"predicted_delay_hours": round(pred_hours, 2)}  # Returns rounded JSON prediction (تُرْجِعُ التَّوَقُّعَ مُقَرَّبًا بِصِيغَةِ JSON)
