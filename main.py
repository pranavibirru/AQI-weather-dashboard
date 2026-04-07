from fastapi import FastAPI
from aqi import router as aqi_router
from info import router as info_router
from fastapi.middleware.cors import CORSMiddleware
from aqi_history import router as history_router

app = FastAPI()

# Allow frontend fetch from browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Register routers only once
app.include_router(aqi_router)
app.include_router(info_router)
app.include_router(history_router)
