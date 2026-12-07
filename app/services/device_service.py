"""Business rules for registering and monitoring devices."""

from __future__ import annotations

from typing import Literal

from app.events import create_offline_alert
from app.models import AlertResponse, DeviceCreate, DeviceResponse
from app.repositories.device_repository import InMemoryDeviceRepository


class DeviceAlreadyExistsError(Exception):
    """Raised when a device ID is already registered."""


class DeviceNotFoundError(Exception):
    """Raised when an operation targets an unknown device ID."""


class DeviceService:
    """Apply device business rules using an injected repository."""

    def __init__(self, repository: InMemoryDeviceRepository) -> None:
        self.repository = repository

    def register(self, device: DeviceCreate) -> DeviceResponse:
        """Register a new device, rejecting duplicate IDs."""
        if self.repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(
                f"Device '{device.device_id}' is already registered."
            )

        return self.repository.add_device(DeviceResponse(**device.model_dump()))

    def list(self) -> list[DeviceResponse]:
        """Return all registered devices."""
        return self.repository.list_devices()

    def get(self, device_id: str) -> DeviceResponse:
        """Return a device or raise if it is not registered."""
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device '{device_id}' was not found.")
        return device

    def update_status(
        self, device_id: str, status: Literal["online", "offline"]
    ) -> DeviceResponse:
        """Update status and alert only on an online-to-offline transition."""
        current_device = self.get(device_id)
        transitioned_offline = (
            current_device.status == "online" and status == "offline"
        )

        updated_device = self.repository.update_status(device_id, status)
        if updated_device is None:
            raise DeviceNotFoundError(f"Device '{device_id}' was not found.")

        if transitioned_offline:
            create_offline_alert(self.repository, device_id)
        return updated_device

    def list_alerts(self) -> list[AlertResponse]:
        """Return all recorded alerts."""
        return self.repository.list_alerts()