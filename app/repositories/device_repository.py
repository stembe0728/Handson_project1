"""In-memory storage for device and alert models."""

from typing import Literal

from app.models import AlertResponse, DeviceResponse


class InMemoryDeviceRepository:
    """Store device and alert data in dictionaries and lists."""

    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        """Store a device and return a copy."""
        self._devices[device.device_id] = device.model_copy(deep=True)
        return device.model_copy(deep=True)

    def list_devices(self) -> list[DeviceResponse]:
        """Return copies of all stored devices."""
        return [device.model_copy(deep=True) for device in self._devices.values()]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        """Return a copy of a device, if it exists."""
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device is not None else None

    def update_status(
        self, device_id: str, status: Literal["online", "offline"]
    ) -> DeviceResponse | None:
        """Update a stored device status and return a copy."""
        device = self._devices.get(device_id)
        if device is None:
            return None

        updated_device = device.model_copy(update={"status": status}, deep=True)
        self._devices[device_id] = updated_device
        return updated_device.model_copy(deep=True)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        """Store an alert and return a copy."""
        self._alerts.append(alert.model_copy(deep=True))
        return alert.model_copy(deep=True)

    def list_alerts(self) -> list[AlertResponse]:
        """Return copies of all stored alerts."""
        return [alert.model_copy(deep=True) for alert in self._alerts]