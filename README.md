# EventHub

EventHub is a Django REST API for browsing events and managing ticket reservations.

## Run locally

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/`.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/events/` | List events |
| POST | `/api/events/` | Create an event |
| GET | `/api/events/{id}/` | Retrieve an event |
| PUT/PATCH | `/api/events/{id}/` | Update an event |
| DELETE | `/api/events/{id}/` | Delete an event |
| GET | `/api/events/?status=upcoming` | Filter events by status |
| GET | `/api/events/?venue=mumbai` | Filter events by venue |
| GET | `/api/reservations/` | List reservations |
| POST | `/api/reservations/` | Reserve seats |
| GET | `/api/reservations/{id}/` | Retrieve a reservation |
| PUT/PATCH | `/api/reservations/{id}/` | Update a reservation |
| DELETE | `/api/reservations/{id}/` | Delete a reservation |
| GET | `/api/reservations/?event_id=1` | Filter reservations by event |
| POST | `/api/reservations/{id}/cancel/` | Cancel a reservation |

## Design decision

Reservation creation and cancellation use database transactions and row locking. This prevents simultaneous requests from overselling the last available seats while keeping the seat count and reservation status consistent.
