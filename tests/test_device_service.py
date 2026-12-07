"""Tests for device service rules and offline transition alerts."""

import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def service() -> DeviceService:
    """Provide a service with fresh in-memory storage for each test."""
    return DeviceService(InMemoryDeviceRepository())


def make_device(
    device_id: str = "RTR-101", status: str = "online"
) -> DeviceCreate:
    """Build a valid router request for service tests."""
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status=status,
    )


def test_registers_device(service: DeviceService) -> None:
    device = service.register(make_device())
    assert device.device_id == "RTR-101"
    assert device.status == "online"


def test_duplicate_registration_raises_error(service: DeviceService) -> None:
    service.register(make_device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_lists_devices(service: DeviceService) -> None:
    service.register(make_device())
    assert [device.device_id for device in service.list()] == ["RTR-101"]


def test_retrieves_existing_device(service: DeviceService) -> None:
    service.register(make_device())
    assert service.get("RTR-101").name == "Branch Router"


def test_missing_device_raises_error(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError):
        service.get("UNKNOWN-101")


def test_updates_existing_device_status(service: DeviceService) -> None:
    service.register(make_device())
    assert service.update_status("RTR-101", "offline").status == "offline"


def test_initial_offline_registration_has_no_alert(service: DeviceService) -> None:
    service.register(make_device(status="offline"))
    assert service.list_alerts() == []


def test_online_to_offline_creates_one_alert(service: DeviceService) -> None:
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert alerts[0].message == "Device RTR-101 has changed from online to offline."


def test_repeated_offline_update_does_not_create_alert(service: DeviceService) -> None:
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    assert len(service.list_alerts()) == 1


def test_offline_to_online_does_not_create_alert(service: DeviceService) -> None:
    service.register(make_device(status="offline"))
    service.update_status("RTR-101", "online")
    assert service.list_alerts() == []


def test_second_offline_transition_creates_another_alert(
    service: DeviceService,
) -> None:
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "online")
    service.update_status("RTR-101", "offline")
    assert len(service.list_alerts()) == 2