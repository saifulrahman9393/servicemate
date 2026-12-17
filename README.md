# ServiceMate

Track service schedules and warranty expirations for vehicles, home appliances, and electronics—built with **Python (Flask)**, **SQLite**, **HTML**, **CSS**, and **vanilla JavaScript**.

## Overview

People often forget when vehicles or appliances need routine servicing or when warranties are about to expire. **ServiceMate** lets you log items with a service interval and optional warranty end date, then automatically calculates urgency on the server and highlights what is overdue, due soon (within 7 days), or healthy.

## Features

- **Add & manage items:** Track name, category, last service date, service interval (in days), optional warranty end date, and notes.
- **Urgency-coded cards:** Red = overdue, orange = service due within 7 days, green = on track (sorted with most urgent items first).
- **Warranty tracking:** Flags warranties as active, expiring within 30 days, or expired.
- **One-click "Mark serviced today":** Updates `last_service` to the current date and recalculates statuses immediately.
- **Summary dashboard:** Displays counts for total items, overdue items, items due soon, and warranties expiring soon.

## Tech Stack & Architecture

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (`fetch`) | Renders summary counts, form, and cards; communicates with the REST API |
| **Backend** | Python + Flask | Validates requests, computes service/warranty statuses, and exposes JSON endpoints |
| **Database** | SQLite (`servicemate.db`) | Local file-based database storing tracked items |

### API Endpoints

- `GET /api/items` — Returns all items enriched with calculated service and warranty statuses (sorted by urgency).
- `POST /api/items` — Validates and inserts a new item into SQLite.
- `POST /api/items/<id>/serviced` — Sets `last_service` to today's date (`YYYY-MM-DD`).
- `DELETE /api/items/<id>` — Deletes an item by ID.
- `GET /api/summary` — Returns summary counts (`total`, `overdue`, `soon`, `warranty`).

## Project Structure

```text
servicemate/
├── app.py
├── requirements.txt
├── .gitignore
├── README.md
└── static/
    ├── index.html
    ├── style.css
    └── script.js
```

## Getting Started (Local Setup)

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/servicemate.git
   cd servicemate
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser. `servicemate.db` is created automatically on first run.

## Future Enhancements

- Edit existing items (`PUT /api/items/<id>`)
- Filter by category and search by item name
- Service history log table (`service_log`)
- User authentication and `pytest` unit tests