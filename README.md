# CampusOS — Student Command Center

CampusOS is a lightweight student-life dashboard built with **Python, Flask, SQLite, HTML, CSS, and vanilla JavaScript**. It brings everyday academic planning tools into one responsive dark SaaS-style interface.

## Features

- **Overview dashboard:** task totals, completed/pending counts, and overall attendance.
- **Task planner:** create tasks with course, due date, and priority; mark tasks complete or delete them.
- **Attendance tracker:** track attended and missed classes for each course, with per-course percentages.
- **Timetable:** view a seeded weekly timetable.
- **Dark SaaS interface:** responsive layout with an optional light theme toggle.
- **Local-first storage:** data is stored in a SQLite database on your machine.
- **JSON summary endpoint:** `GET /api/summary` returns the dashboard statistics.
- **Health endpoint:** `GET /health` confirms the server is running.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | SQLite |
| Frontend | HTML5, CSS3, vanilla JavaScript |
| Styling | Custom responsive CSS, Google Fonts |

## Project structure

```text
CampusOS/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── campusos.db              # created automatically on first run
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## Run locally

### 1. Requirements

- Python 3.9 or newer
- pip

### 2. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/CampusOS.git
cd CampusOS
```

### 3. Create and activate a virtual environment

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**
```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start CampusOS

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The SQLite database and sample attendance/timetable records are created automatically.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/api/summary` | Dashboard statistics as JSON |
| GET | `/health` | Basic health check |
| POST | `/tasks` | Create a task |
| POST | `/tasks/<id>/toggle` | Toggle task completion |
| POST | `/tasks/<id>/delete` | Delete a task |
| POST | `/attendance` | Add a course to attendance |
| POST | `/attendance/<id>` | Update attendance record |

## Database notes

CampusOS creates `campusos.db` in the project directory. It contains three tables:

- `tasks` — task title, course, due date, priority, and status.
- `attendance` — course name and attended/total class counts.
- `timetable` — weekday, start/end time, course, and room.

To reset the demo data, stop the server, delete `campusos.db`, and run `python app.py` again.

## Customization

- Change the sample timetable and attendance rows in `init_db()` inside `app.py`.
- Adjust colors and layout tokens at the top of `static/css/style.css`.
- Update the initial dashboard profile label in `templates/index.html`.

## Important security note

This is an educational, local-first project. Before deploying it publicly, add authentication, CSRF protection, production configuration, secure secret management, input/rate limiting, and a production WSGI server. The development server and debug mode are intended for local development only.

## Roadmap ideas

- Student profile and authentication
- GPA / CGPA calculator
- Assignment calendar and reminders
- Exportable attendance and task reports
- Editable timetable UI
- Course-wise analytics

## License

MIT — see [LICENSE](LICENSE).
