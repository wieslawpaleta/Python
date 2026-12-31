from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel, Field
import torch
from model import DelayPredictor

STATE = {}

class ShipmentRequest(BaseModel):
    origin_port: str = Field(..., min_length=2, examples=["SGSIN"])
    dest_port: str = Field(..., min_length=2, examples=["NLRTM"])
    distance_km: float = Field(..., gt=0, examples=[15200.0])
    weather_risk: float = Field(..., ge=0.0, le=1.0, examples=[0.85])
    speed_knots: float = Field(..., gt=0, examples=[14.0])

@asynccontextmanager
async def lifespan(app: FastAPI):
    checkpoint = torch.load("delay_model.pt", weights_only=True)
    port_to_idx = checkpoint["port_to_idx"]
    model = DelayPredictor(num_ports=len(port_to_idx), emb_dim=8, num_features=4)
    model.load_state_dict(checkpoint["model"])
    model.eval()

    STATE["model"] = model
    STATE["mean"] = checkpoint["mean"]
    STATE["std"] = checkpoint["std"]
    STATE["port_to_idx"] = port_to_idx
    yield
    STATE.clear()

app = FastAPI()