from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import re

app = FastAPI(title="Insurance Company Vehicle API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Schemas ---

class VehicleRequest(BaseModel):
    license_plate: str

class VehicleData(BaseModel):
    license_plate: str
    manufacturer: str
    model: str
    year: int
    color: str

class SuccessResponse(BaseModel):
    success: bool = True
    data: VehicleData

class ErrorResponse(BaseModel):
    success: bool = False
    error: str

# --- External API Config ---

TRANSPORT_API_URL = "https://data.gov.il/api/3/action/datastore_search"
TRANSPORT_RESOURCE_ID = "053cea08-09bc-40ec-8f7a-156f0677aff3"


# --- Endpoints ---

@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/vehicle-info", response_model=SuccessResponse, responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
async def get_vehicle_info(request: VehicleRequest):
    # --- Step 1: Validation ---
    # Strip whitespace and keep only digit characters for length check
    digits_only = re.sub(r"\D", "", request.license_plate)
    if len(digits_only) not in (7, 8):
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(error="License plate must contain exactly 7 or 8 digits.").model_dump(),
        )

    # --- Step 2: External API Fetching ---
    params = {
        "resource_id": TRANSPORT_RESOURCE_ID,
        "q": request.license_plate,
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(TRANSPORT_API_URL, params=params)
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPError:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(error="Failed to reach the vehicle registry API.").model_dump(),
        )

    records = payload.get("result", {}).get("records", [])
    if not records:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(error=f"No vehicle found for license plate '{request.license_plate}'.").model_dump(),
        )

    # --- Step 3: Data Mapping ---
    # Use the first matching record and map Hebrew field names to English
    record = records[0]
    try:
        vehicle = VehicleData(
            license_plate=str(record["mispar_rechev"]),
            manufacturer=record["tozeret_nm"].strip(),
            model=record["kinuy_mishari"].strip(),
            year=int(record["shnat_yitzur"]),
            color=record["tzeva_rechev"].strip(),
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(error=f"Unexpected data format from registry: {exc}").model_dump(),
        )

    return SuccessResponse(data=vehicle)
