import logging
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel

# Monitoring va Loglashni sozlash
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("PublicTransportAPI")

app = FastAPI(
    title="Public Transport Passenger Analytics System",
    description="Jamoat transporti yo'lovchilarini tahlil qilish va bashorat qilish tizimi",
    version="1.0.0"
)

# --- Ma'lumotlar modellari (Pydantic) ---
class RouteCreate(BaseModel):
    route_number: str
    start_point: str
    end_point: str
    distance_km: float

class TripCreate(BaseModel):
    route_id: int
    vehicle_id: int
    driver_id: int
    passenger_count: int
    congestion_level: str  # free, normal, congested

# Vaqtinchalik xotira (Test uchun)
routes_db = [
    {"id": 1, "route_number": "12A", "start_point": "Chorsu", "end_point": "Yunusobod", "distance_km": 14.5},
    {"id": 2, "route_number": "45", "start_point": "Qo'yliq", "end_point": "Mirzo Ulug'bek", "distance_km": 18.2},
]
trips_db = []

# --- 1. Monitoring / Health Check ---
@app.get("/health")
def health_check():
    logger.info("Health check endpoint tekshirildi.")
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# --- 2. Yo'nalishlar (Routes CRUD) ---
@app.get("/routes")
def get_routes():
    logger.info("Barcha yo'nalishlar ro'yxati olindi.")
    return routes_db

@app.post("/routes")
def create_route(route: RouteCreate):
    new_route = {"id": len(routes_db) + 1, **route.dict()}
    routes_db.append(new_route)
    logger.info(f"Yangi yo'nalish qo'shildi: {route.route_number}")
    return new_route

# --- 3. Qatnovlar (Trips) ---
@app.post("/trips")
def add_trip(trip: TripCreate):
    new_trip = {
        "id": len(trips_db) + 1,
        "start_time": datetime.now().isoformat(),
        **trip.dict()
    }
    trips_db.append(new_trip)
    logger.info(f"Yangi qatnov qayd etildi. Yo'lovchilar soni: {trip.passenger_count}")
    return new_trip

@app.get("/trips")
def get_trips():
    return trips_db

# --- 4. Fayl yuklash (CSV / GPS loglar) ---
@app.post("/files/upload-csv")
async def upload_gps_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        logger.warning(f"Noto'g'ri fayl formati yuklanishga urinildi: {file.filename}")
        raise HTTPException(status_code=400, detail="Faqat CSV fayl yuklash mumkin")
    content = await file.read()
    logger.info(f"CSV fayl muvaffaqiyatli yuklandi: {file.filename} ({len(content)} bayt)")
    return {"filename": file.filename, "size_bytes": len(content), "status": "uploaded"}

# --- 5. Analitika va Dashboard statistikasi ---
@app.get("/analytics/dashboard")
def get_dashboard_stats():
    total_passengers = sum(t["passenger_count"] for t in trips_db)
    congested_trips = sum(1 for t in trips_db if t["congestion_level"] == "congested")
    return {
        "total_routes": len(routes_db),
        "total_trips": len(trips_db),
        "total_passengers": total_passengers,
        "congested_trips": congested_trips
    }
