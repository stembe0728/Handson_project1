"""FastAPI application entry point for NetPulse."""

from fastapi import FastAPI

from app.repositories.device_repository import InMemoryDeviceRepository
from app.routes.devices import router
from app.services.device_service import DeviceService

app = FastAPI(
    title="NetPulse - Network Monitoring Architecture",
    description=(
        "A layered learning API for registering devices, tracking their status, "
        "and recording offline-transition alerts."
    ),
)

device_repository = InMemoryDeviceRepository()
device_service = DeviceService(device_repository)
app.state.device_repository = device_repository
app.state.device_service = device_service
app.include_router(router)