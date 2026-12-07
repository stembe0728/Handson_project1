# NetPulse: Network Monitoring Architecture

NetPulse is a beginner-friendly FastAPI project that demonstrates a layered architecture for a simulated device inventory and monitoring API. It registers routers, switches, and servers, tracks their status, and records an alert when an existing online device changes to offline.

## Project Overview

NetPulse models a small IT operations workflow through REST endpoints. It validates request data, keeps devices and alerts in process memory, and separates HTTP handling from business rules and storage.

## Business Scenario

An operations team maintains an inventory of network devices. A monitoring update can change a device's status. An alert is recorded only on an actual online-to-offline transition; repeated offline updates do not duplicate alerts, while a later offline transition after recovery creates a new one.

## Project Objectives

- Practice organizing a Python API into route, service, repository, and event layers.
- Validate device types, statuses, and IPv4 addresses.
- Apply duplicate-ID, missing-device, and status-transition rules.
- Exercise the API and business rules with Swagger UI and pytest.

## Features

- Register, list, retrieve, and update devices.
- Validate device type (`router`, `switch`, or `server`), status (`online` or `offline`), and IPv4 address.
- Return HTTP 409 for duplicate IDs and HTTP 404 for missing devices.
- Create one UTC-timestamped alert per online-to-offline transition.
- Provide Swagger UI and an OpenAPI specification.
- Keep storage in Python dictionaries and lists; no database is used.

## Technology Stack

- Python 3.10 or newer
- FastAPI, Uvicorn, and Pydantic
- Pytest and HTTPX
- Python standard library

## Architecture Overview

```text
Client
  |
  v
FastAPI Route Layer
  |
  v
Device Service Layer
  |
  +----------------------+
  |                      |
  v                      v
Repository Layer      Event Layer
  |                      |
  +----------+-----------+
             |
             v
       In-Memory Storage
```

- **Route Layer** (`app/routes/devices.py`): handles incoming HTTP requests, response models, and translation of service exceptions into HTTP errors.
- **Service Layer** (`app/services/device_service.py`): handles device registration, duplicate checks, lookup, and status transitions.
- **Repository Layer** (`app/repositories/device_repository.py`): stores devices and alerts in instance-level Python dictionaries and lists, returning copies to callers.
- **Event Layer** (`app/events.py`): creates a readable UTC-timestamped alert for an online-to-offline transition and saves it through the repository.
- **Models** (`app/models.py`): validate API input and define response shapes.

The repository is injected into the service once at application startup. A future database-backed repository could implement the same storage operations and be substituted without changing the service's business rules.

## Project Folder Structure

```text
NetPulse/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── events.py
│   ├── routes/
│   │   ├── __init__.py
│   │   └── devices.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── device_service.py
│   └── repositories/
│       ├── __init__.py
│       └── device_repository.py
├── tests/
│   ├── __init__.py
│   └── test_device_service.py
├── screenshots/
│   ├── 01-swagger-api-documentation.png
│   ├── 02-device-registration.png
│   ├── 03-device-list.png
│   ├── 04-device-status-update.png
│   ├── 05-offline-alert.png
│   ├── 06-validation-error.png
│   └── 07-pytest-results.png (pending manual capture)
├── requirements.txt
├── test-results.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Installation and Setup

Open a terminal in the project directory. Python 3.10 or newer is recommended.

### Virtual Environment Setup

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python -m uvicorn app.main:app --reload
```

The local API is at <http://127.0.0.1:8000>. The server used during this preparation was started and its health endpoint returned HTTP 200.

## API Documentation

- Swagger UI: <http://127.0.0.1:8000/docs>
- OpenAPI JSON: <http://127.0.0.1:8000/openapi.json>

## API Endpoint Reference

| Method | Path | Purpose | Success |
| --- | --- | --- | --- |
| `POST` | `/devices` | Register a device | 201; 409 if duplicate |
| `GET` | `/devices` | List registered devices | 200 |
| `GET` | `/devices/{device_id}` | Retrieve one device | 200; 404 if missing |
| `PATCH` | `/devices/{device_id}/status` | Update a device status | 200; 404 if missing |
| `GET` | `/alerts` | List recorded alerts | 200 |
| `GET` | `/health` | Check API health | 200 |

An invalid IPv4 address is rejected with HTTP 422.

## Example API Requests and Responses

### Device Registration

`POST /devices`

```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

Successful response (HTTP 201):

```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

### Device Listing

`GET /devices` returns an array of registered device objects. `GET /devices/RTR-101` returns the matching device object, or HTTP 404 if it is not registered.

## Device Registration Workflow

Submit a valid device object to `POST /devices`. A successful registration returns HTTP 201. Submitting the same `device_id` again returns HTTP 409.

## Device Status Update Workflow

Send `PATCH /devices/RTR-101/status` with the desired status:

```json
{
  "status": "offline"
}
```

The response contains the updated device. Use `online` to mark recovery; only the next transition from online to offline creates another alert.

## Offline Alert Workflow

1. Register `RTR-101` with status `online`.
2. Update its status to `offline`.
3. Repeat the same offline update; no second alert is created.
4. Call `GET /alerts`; one alert is returned for the transition.

An alert includes `device_id`, a transition message, and a UTC timestamp.

## Automated Testing

The 11 pytest cases cover registration, duplicates, listing, retrieval, missing devices, status updates, initial offline registration, offline transition alerts, repeated offline updates, recovery, and a second offline transition. Each test receives a fresh repository and service instance.

Run the requested verbose test command:

```bash
python -m pytest -v --tb=short
```

## Test Results

Verified in this environment: **11 passed**. The actual verbose pytest output is saved in [`test-results.txt`](test-results.txt). It was generated by running the suite; it is not a manually written summary.

## Application Screenshots

The following PNGs are real captures of the running FastAPI Swagger UI and its actual responses:

![Swagger API Documentation](screenshots/01-swagger-api-documentation.png)

![Device Registration](screenshots/02-device-registration.png)

![Device List](screenshots/03-device-list.png)

![Device Status Update](screenshots/04-device-status-update.png)

![Offline Alert](screenshots/05-offline-alert.png)

![Validation Error](screenshots/06-validation-error.png)

**Pending manual capture:** `screenshots/07-pytest-results.png`. The desktop tool could not bring the separate pytest terminal window to the foreground in this environment. To complete it, run `python -m pytest -v --tb=short` in a visible terminal, capture the terminal showing all 11 passing cases, and save the image with that filename. No placeholder image is included.

## In-Memory Storage Explanation

The repository keeps devices in a dictionary and alerts in a list for the lifetime of the running application process. Data is shared across requests handled by that process but is not written to disk.

## Project Limitations

- Restarting the application loses all devices and alerts.
- Separate worker processes do not share in-memory data.
- The API does not ping, probe, or connect to real routers, switches, or servers.
- Authentication, durable persistence, concurrency controls, and production monitoring are outside this learning project.

## Future Enhancements

- Replace the in-memory repository with a persistent repository while retaining the service contract.
- Add API-level integration tests for HTTP status codes and request validation.
- Add authentication, structured logging, and configurable alert delivery.
- Add real monitoring integrations only in an appropriately secured deployment.