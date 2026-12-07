"""Pydantic models for NetPulse requests and responses."""

import ipaddress
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator


class DeviceFields(BaseModel):
    """Fields shared by device creation and response models."""

    device_id: str
    name: str
    device_type: Literal["router", "switch", "server"]
    ip_address: str
    status: Literal["online", "offline"] = "online"

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4_address(cls, value: str) -> str:
        """Reject addresses that are not valid IPv4 addresses."""
        try:
            address = ipaddress.ip_address(value)
        except ValueError as error:
            raise ValueError("ip_address must be a valid IPv4 address") from error

        if not isinstance(address, ipaddress.IPv4Address):
            raise ValueError("ip_address must be a valid IPv4 address")
        return value


class DeviceCreate(DeviceFields):
    """Request model used to register a device."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "device_id": "RTR-101",
                    "name": "Branch Router",
                    "device_type": "router",
                    "ip_address": "192.168.10.1",
                    "status": "online",
                }
            ]
        }
    )


class DeviceResponse(DeviceFields):
    """Device representation returned by the API."""


class StatusUpdate(BaseModel):
    """Request model for changing a device's status."""

    status: Literal["online", "offline"]

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"status": "offline"}]}
    )


class AlertResponse(BaseModel):
    """Alert recorded for a device status transition."""

    device_id: str
    message: str
    timestamp: str