"""Creation of domain events produced by device status changes."""

from datetime import datetime, timezone

from app.models import AlertResponse
from app.repositories.device_repository import InMemoryDeviceRepository


def create_offline_alert(
    repository: InMemoryDeviceRepository, device_id: str
) -> AlertResponse:
    """Create and store an alert for an online-to-offline transition."""
    alert = AlertResponse(
        device_id=device_id,
        message=f"Device {device_id} has changed from online to offline.",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    return repository.save_alert(alert)