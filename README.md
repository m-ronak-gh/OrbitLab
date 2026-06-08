# OrbitLab — Orbital Mechanics Explorer

A browser-based gravitational simulation and teaching platform built with **Flask + Jinja2 + SQLite**. Observe real orbital physics in an interactive sandbox, edit systems via a live JSON config panel, and explore curated, physically accurate demos.

Black, white, gray. No dependencies outside the Python stdlib and a handful of PyPI packages. Physics runs entirely client-side on an HTML5 Canvas with a Leapfrog integrator.

![home-page](./static/img/landing-page.png)
---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12 + Flask 3.x (Blueprint architecture) |
| Templating | Jinja2 |
| Database | SQLite (via Flask-SQLAlchemy) |
| Physics Engine | HTML5 Canvas API + vanilla JS (Leapfrog / Verlet) |
| Styling | Custom CSS — Swiss design, black/white/gray only |
| Auth | Flask-Login + Werkzeug PBKDF2-SHA256 |
| Deployment | Railway (Nixpacks + Gunicorn + SQLite persistent volume) |

---

## Features

### Physics Sandbox

- Place bodies anywhere on an infinite canvas by clicking
- Drag from placed body to set initial velocity vector — speed magnitude shown live on canvas
- Leapfrog (Störmer–Verlet) integrator: time-reversible, symplectic, energy-conserving
- Configurable substeps for accuracy vs. speed tradeoff
- Softening parameter prevents singularities at close encounters
- Orbit trails with configurable length, fade out toward origin
- Velocity vector arrows with arrowheads, scaled to true speed
- Right-click drag to pan, scroll to zoom toward cursor
- Reset to initial conditions at any time

### Config JSON Panel
A powerful two-way sync panel inside the sandbox:
- Auto-syncs simulation state into a JSON textarea every 600ms while paused.
- Edit physics parameters or body coordinates as text and click Apply (or press `Ctrl+Enter`) to rebuild the system instantly.
- Computes total system energy (KE + PE) and displays if the system is bound or hyperbolic.
- Easily share entire solar systems by copying and pasting a block of JSON.

### Curated Demos

A library of physically accurate demos covering the main families of orbital mechanics, backed by the database:
- **Inner Solar System** (N-body, Kepler's Third Law)
- **Binary Star System** (2-body, mutual orbit)
- **Star + Planet** (2-body, mass ratio effect)
- **Figure-Eight Choreography** (3-body, Chenciner–Montgomery periodic solution)
- **Lagrange L4/L5 Trojans** (N-body, equilateral stability)
- **Gravitational Slingshot** (2-body, hyperbolic flyby)
- **Chaotic 3-Body** (3-body, sensitive dependence)
- **Hohmann Transfer** (N-body, minimum-fuel elliptical transfer)

### Concept Library

Core topics with live Wikipedia summaries fetched via the REST API:
- Kepler's Laws of Planetary Motion, Two-Body Problem, Three-Body Problem, Lagrange Points, Escape Velocity, Vis-Viva Equation, etc.
- Each concept page includes: Wikipedia extract, hand-written Key Physics notes, and a sidebar linking directly to runnable demos for that concept.

### Gallery & Profiles
- Save your custom simulations to the gallery (authenticated users).
- Browse community simulations by scenario type.
- Fork public simulations to your own account.
- Manage your saved systems via your Profile page.

### Admin Panel
- Dedicated Admin dashboard (`/admin`) for managing the platform.
- Full CRUD for Demos: Create, edit, publish/hide, and reorder demos.
- Includes an embedded mini-canvas to preview demo JSON configs instantly with physics validation (checks for energy and bounds).
- User management: Delete accounts or promote users to admin.

---

## Architecture & Project Structure

The project uses a Flask application factory and blueprint architecture:

```
OrbitLab/
├── orbitlab/
│   ├── __init__.py          # create_app() factory
│   ├── extensions.py        # db, login_manager
│   ├── filters.py           # Jinja filters (e.g. from_json)
│   ├── models/              # User, Simulation, Demo
│   ├── blueprints/
│   │   ├── auth/            # /register, /login, /logout
│   │   ├── main/            # /, /demos, /gallery, /concepts, /profile, /sandbox
│   │   ├── api/             # /api/simulations, /api/demos, /api/demos/validate
│   │   └── admin/           # /admin/* + full Demo CRUD
│   ├── services/
│   │   ├── wiki.py          # fetch_wiki_summary()
│   │   └── demo_seed.py     # seeds 11 predefined demos on first boot
│   └── templates/           # Jinja templates
├── static/                  # CSS & JS (Vanilla JS physics engine)
├── config.py                # Development & Production Configs
├── run.py                   # Local dev server
├── wsgi.py                  # Production entry point
└── railway.toml             # Railway deployment config
```

---

## Database Schema

```sql
CREATE TABLE user (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT,
    role          TEXT    NOT NULL DEFAULT 'user',  -- 'user' | 'admin'
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE simulation (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    title          TEXT    NOT NULL,
    description    TEXT,
    scenario       TEXT    NOT NULL DEFAULT 'custom',
    config_json    TEXT    NOT NULL,
    is_public      BOOLEAN NOT NULL DEFAULT 1,
    fork_count     INTEGER NOT NULL DEFAULT 0,
    source_demo_id INTEGER REFERENCES demo(id),
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_id        INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE
);

CREATE TABLE demo (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    key             TEXT    NOT NULL UNIQUE,
    title           TEXT    NOT NULL,
    description     TEXT,
    scenario        TEXT    NOT NULL DEFAULT 'custom',
    difficulty      TEXT    NOT NULL DEFAULT 'beginner',
    concepts        TEXT,   -- JSON array of strings
    learning_points TEXT,   -- JSON array of strings
    config_json     TEXT    NOT NULL,
    is_published    BOOLEAN NOT NULL DEFAULT 1,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## Physics — Leapfrog Integrator

The simulation uses the **Leapfrog (Störmer–Verlet)** integration scheme, which is symplectic — it conserves a modified Hamiltonian and does not accumulate energy drift over long integrations.

### Algorithm

```javascript
// Half-kick
for each body b:
    b.vx += b.ax * dt * 0.5
    b.vy += b.ay * dt * 0.5

// Drift
for each body b:
    b.x += b.vx * dt
    b.y += b.vy * dt

// Recompute accelerations
computeAcc()

// Half-kick
for each body b:
    b.vx += b.ax * dt * 0.5
    b.vy += b.ay * dt * 0.5
```

### Softened Gravity

To avoid singularities when two bodies pass very close, a softening parameter ε is added to the denominator:

```javascript
const d2 = dx*dx + dy*dy + ε*ε
const f  = G / d2
```

This makes close encounters smooth rather than numerically explosive. The default ε = 5 is appropriate for demonstration.

---

## Getting Started (Local Development)

### Requirements

```
Python 3.12+
Flask 3.x
Flask-SQLAlchemy 3.x
Flask-Login 0.6.x
Werkzeug 3.x
gunicorn 22.x
python-dotenv 1.x
requests 2.x
```

### Installation

```bash
git clone https://github.com/m-ronak-gh/orbitlab.git
cd orbitlab

python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and set:
#   SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">

python run.py
# Open http://localhost:5000
```

The database is created automatically on first run (`instance/orbitlab_dev.db`), and 11 predefined demos are seeded into the database immediately.

---

## Security & Architecture Notes

- Passwords hashed with Werkzeug PBKDF2-SHA256
- Sessions managed by Flask-Login with signed cookies
- Admin routes protected via helper functions and `is_admin` checks
- Physics and rendering run entirely client-side — no user-supplied code executes on the server
- Config JSON parsing is validated strictly before physics logic is applied
- Wikipedia API calls use a descriptive `User-Agent` header per API guidelines