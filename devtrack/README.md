Markdown
# DevTrack

A Django backend API for issue tracking backed by an object-oriented domain layer (`models.py`), request handling in `views.py`, and local JSON persistence (`reporters.json` and `issues.json`).

## How to Run

1. **Navigate to the project root and activate the virtual environment**:
   * **Bash (Git Bash / UCRT64 / Linux / macOS):**
     ```bash
     cd /path/to/devtrack
     source .venv/Scripts/activate || source .venv/bin/activate
     ```
   * **PowerShell (Windows):**
     ```powershell
     cd \path\to\devtrack
     .venv\Scripts\Activate.ps1
     ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt

Apply database migrations:(None)

Bash
python manage.py migrate
Start the development server:

Bash
python manage.py runserver

Screenshots are saved in the folder named as Screenshots
Postman folder has .json file for the endpoint.

What Each Endpoint Does -->>
Reporters (/api/reporters/)
GET /api/reporters/ — Lists all stored reporters (200 OK).

GET /api/reporters/?id=<int> — Retrieves a single reporter matching <int> (200 OK), returns 400 Bad Request if id is not a valid integer, or 404 Not Found if no reporter has that ID.

POST /api/reporters/ — Creates a new reporter with a system-assigned read-only integer ID (201 Created). Allows multiple reporters to share a team, rejects duplicate name or email values (409 Conflict when configured for duplicates or 400 Bad Request under standard validation), and returns 400 Bad Request for other invalid inputs.

Issues (/api/issues/)

GET /api/issues/ — Lists all stored issues (200 OK).

GET /api/issues/?id=<int> — Retrieves a single issue matching <int> (200 OK), returns 400 Bad Request for a non-integer id, or 404 Not Found if not found.

GET /api/issues/?status=<status> — Filters and returns issues matching the requested status (200 OK).

POST /api/issues/ — Creates a new issue with a system-assigned read-only integer ID (201 Created), automatically picks a random reporter_id from existing reporters when omitted, enforces unique title values and consistent priority for identical description text (409 Conflict for duplicates / 400 Bad Request for validation errors), and includes the issue summary from describe().

Key Design Decision-->> OOP Domain Models with Read-Only IDs and JSON Storage
What was decided: Model domain entities (Reporter and polymorphic Issue subclasses) with protected _id attributes exposed via a read-only @property and store records in local JSON files (reporters.json and issues.json) alongside Django's views.py orchestration.

Why: Keeping ID immutability, uniqueness/priority rules, and entity behavior inside models.py centralizes invariants in one place so they can be unit-tested independently of HTTP views, while human-readable JSON files make inspecting, seeding, and debugging state during development straightforward without waiting on heavy schema changes.

