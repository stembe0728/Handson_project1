"""HTTP routes for device management, alerts, and health checks."""

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()


def get_device_service(request: Request) -> DeviceService:
    """Return the service instance shared by this application."""
    return request.app.state.device_service


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "A device with this ID already exists."}},
    tags=["devices"],
)
def register_device(
    device: DeviceCreate,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    """Register a device unless its ID is already in use."""
    try:
        return service.register(device)
    except DeviceAlreadyExistsError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/devices", response_model=list[DeviceResponse], tags=["devices"])
def list_devices(
    service: DeviceService = Depends(get_device_service),
) -> list[DeviceResponse]:
    """Return all registered devices."""
    return service.list()


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "The requested device was not found."}},
    tags=["devices"],
)
def get_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    """Return one device by its ID."""
    try:
        return service.get(device_id)
    except DeviceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "The requested device was not found."}},
    tags=["devices"],
)
def update_device_status(
    device_id: str,
    status_update: StatusUpdate,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    """Update a device status and record any offline transition alert."""
    try:
        return service.update_status(device_id, status_update.status)
    except DeviceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/alerts", response_model=list[AlertResponse], tags=["alerts"])
def list_alerts(
    service: DeviceService = Depends(get_device_service),
) -> list[AlertResponse]:
    """Return all recorded alerts."""
    return service.list_alerts()


@router.get("/health", response_model=dict[str, str], tags=["health"])
def health_check() -> dict[str, str]:
    """Report that the API process is responsive."""
    return {"status": "ok"}