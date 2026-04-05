# Smriti (स्मृति) – Comprehensive Cognitive Screening Platform

A Flask web application replicating the Smriti cognitive assessment platform.
Supports MMSE, MoCA, ACE-III, CDR, and Image Description tests with Marathi language toggle.

---

## Project Structure

```
smriti/
├── app.py                  ← Main Flask application (routes + models)
├── requirements.txt        ← Python dependencies
├── setup.sh                ← One-command Linux setup script
├── README.md
├── instance/
│   └── smriti.db           ← SQLite database (auto-created)
└── templates/
    ├── base.html           ← Shared layout (nav, footer, CSS)
    ├── index.html          ← Landing page with assessment grid
    ├── login.html          ← Participant login
    ├── signup.html         ← Create participant account
    ├── test_mmse.html      ← Mini-Mental State Examination
    ├── test_moca.html      ← Montreal Cognitive Assessment
    ├── test_ace3.html      ← Addenbrooke's Cognitive Examination III
    ├── test_cdr.html       ← Clinical Dementia Rating (6 sections)
    ├── test_image.html     ← Image Description Test (with recording)
    ├── result.html         ← Score display + interpretation
    └── feedback.html       ← User feedback form
```

---

## Database Schema (SQLite via SQLAlchemy)

### Table: `users`

| Column        | Type         | Constraints              | Description              |
|---------------|--------------|--------------------------|--------------------------|
| id            | INTEGER      | PRIMARY KEY, AUTOINCREMENT | Unique user ID         |
| full_name     | VARCHAR(150) | NOT NULL                 | Participant full name    |
| email         | VARCHAR(150) | UNIQUE, NOT NULL         | Login email              |
| contact       | VARCHAR(20)  | NULLABLE                 | Phone number             |
| age           | INTEGER      | NULLABLE                 | Participant age          |
| password_hash | VARCHAR(256) | NOT NULL                 | Bcrypt hashed password   |
| created_at    | DATETIME     | DEFAULT utcnow           | Registration timestamp   |
| language      | VARCHAR(10)  | DEFAULT 'en'             | Preferred language       |

### Table: `test_results`

| Column       | Type         | Constraints              | Description                          |
|--------------|--------------|--------------------------|--------------------------------------|
| id           | INTEGER      | PRIMARY KEY, AUTOINCREMENT | Unique result ID                   |
| user_id      | INTEGER      | FK → users.id, NOT NULL  | Which user took the test             |
| test_type    | VARCHAR(50)  | NOT NULL                 | 'mmse', 'moca', 'ace3', 'cdr', 'image' |
| score        | FLOAT        | NULLABLE                 | Numeric score (null for CDR/image)   |
| max_score    | FLOAT        | NULLABLE                 | Maximum possible score               |
| answers      | TEXT         | NULLABLE                 | JSON string of all answers           |
| completed_at | DATETIME     | DEFAULT utcnow           | When test was submitted              |
| language     | VARCHAR(10)  | DEFAULT 'en'             | Language used during test            |

### Relationships
- `users` → `test_results`: One-to-Many (one user can have many results)

### Raw SQL (for reference)
```sql
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(150) UNIQUE NOT NULL,
    contact       VARCHAR(20),
    age           INTEGER,
    password_hash VARCHAR(256) NOT NULL,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    language      VARCHAR(10) DEFAULT 'en'
);

CREATE TABLE test_results (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES users(id),
    test_type    VARCHAR(50) NOT NULL,
    score        FLOAT,
    max_score    FLOAT,
    answers      TEXT,
    completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    language     VARCHAR(10) DEFAULT 'en'
);
```

---

## Setup & Run (Linux)

### Option A – Automated setup
```bash
cd smriti
chmod +x setup.sh
./setup.sh
source venv/bin/activate
python app.py
```

### Option B – Manual setup
```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app (DB is auto-created on first run)
python app.py
```

Visit: **http://localhost:5000**

---

## Dependencies (requirements.txt)

| Package             | Version  | Purpose                         |
|---------------------|----------|---------------------------------|
| Flask               | 3.0.3    | Web framework                   |
| Flask-SQLAlchemy    | 3.1.1    | ORM / database integration      |
| Flask-Login         | 0.6.3    | User session management         |
| Flask-WTF           | 1.2.1    | CSRF protection                 |
| WTForms             | 3.1.2    | Form validation                 |
| Werkzeug            | 3.0.3    | Password hashing, routing       |
| SQLAlchemy          | 2.0.31   | Database ORM                    |
| email-validator     | 2.2.0    | Email format validation         |
| python-dotenv       | 1.0.1    | Environment variable loading    |

---

## Available Routes

| Route              | Method    | Auth? | Description                     |
|--------------------|-----------|-------|---------------------------------|
| `/`                | GET       | No    | Landing page with test grid     |
| `/login`           | GET, POST | No    | Participant login                |
| `/signup`          | GET, POST | No    | Create new account              |
| `/logout`          | GET       | Yes   | Log out                         |
| `/test/mmse`       | GET, POST | Yes   | MMSE test                       |
| `/test/moca`       | GET, POST | Yes   | MoCA test                       |
| `/test/ace3`       | GET, POST | Yes   | ACE-III test                    |
| `/test/cdr`        | GET, POST | Yes   | CDR (6-section) test            |
| `/test/image`      | GET, POST | Yes   | Image description test          |
| `/result/<id>`     | GET       | Yes   | Show test result + score        |
| `/feedback`        | GET, POST | Yes   | Feedback form                   |
| `/api/save-test`   | POST      | Yes   | JSON API endpoint for results   |

---

## Features
- ✅ Participant login / signup with hashed passwords
- ✅ All 5 assessment tests from PDF (MMSE, MoCA, ACE-III, CDR, Image)
- ✅ CDR with 6-section paginated flow (Previous / Next)
- ✅ Canvas drawing for MMSE copying task
- ✅ Digit span interactive sequence (MoCA)
- ✅ Letter vigilance clickable buttons (MoCA)
- ✅ Fluency countdown timers
- ✅ Marathi language toggle (URL param `?lang=mr`)
- ✅ Progress bar for CDR sections
- ✅ Score display with visual ring chart
- ✅ MMSE interpretation (Normal / Mild / Moderate / Severe)
- ✅ Feedback form with star rating
- ✅ Mobile-responsive design
- ✅ SQLite database (zero config)

---

## Production Notes
1. Change `SECRET_KEY` in `app.py` to a strong random string
2. Switch SQLite → PostgreSQL for production:
   ```
   SQLALCHEMY_DATABASE_URI = 'postgresql://user:pass@localhost/smriti'
   ```
3. Use `gunicorn` as WSGI server:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
