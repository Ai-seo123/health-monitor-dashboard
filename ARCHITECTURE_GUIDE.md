# Website Health Monitor MVP — Master Architecture Guide & Developer Masterclass

Complete technical documentation, architecture walkthrough, data flow diagrams, REST API specs, and developer masterclass for the **Website Health Monitor MVP**.

---

## 1. Project Structure & File Responsibilities

The project is structured into two isolated components: `/backend` (Python Flask REST API) and `/frontend` (React + Vite SPA).

```text
c:\Users\Admin\Desktop\Health-Monitor\
├── backend/
│   ├── instance/
│   │   └── website_monitor.db     # SQLite Database File
│   ├── services/
│   │   ├── checker.py             # HTTP status, Latency & SSL verification logic
│   │   └── scheduler.py           # APScheduler loop & 7-day DB auto-cleanup
│   ├── app.py                     # Flask App, REST Endpoints, Seed Data & CORS
│   ├── models.py                  # SQLAlchemy Database Models (Website, HealthCheck)
│   └── requirements.txt           # Python dependencies
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── Header.jsx                # Top Navbar & System Status Badge
    │   │   ├── WebsiteCard.jsx           # Monitored Site Metrics Card & "Check Now" Button
    │   │   ├── ResponseTimeChart.jsx     # Recharts 24-Hour Latency Graph
    │   │   ├── StatusHistoryTimeline.jsx # Phase 2 SQLite Event History Timeline (with Site Tabs)
    │   │   ├── RecentErrorsLog.jsx       # Incident Failure Logs Panel
    │   │   └── EditWebsiteModal.jsx      # Website Config Editor Modal
    │   ├── App.jsx                       # Master Dashboard Component, State & Polling Loop
    │   ├── index.css                     # Tailwind CSS v4 styling & dark theme
    │   └── main.jsx                      # React Entry point
    ├── vite.config.js                    # Vite server config & Backend Proxy rules
    └── package.json                      # Frontend dependencies (Recharts, Lucide, etc.)
```

### Key Components

| File | Category | Responsibility |
| :--- | :--- | :--- |
| `backend/models.py` | **Database ORM** | Defines SQLAlchemy schemas (`Website` and `HealthCheck` tables) and object-to-JSON mapping (`to_dict()`). |
| `backend/services/checker.py` | **Core Engine Service** | Pure functional module. Measures HTTP latency with `time.perf_counter()`, executes `requests.get()`, and performs low-level socket SSL cert inspection. |
| `backend/services/scheduler.py` | **Background Service** | Uses `APScheduler` to run non-blocking 5-minute health checks and daily 7-day database cleanup jobs without freezing Flask threads. |
| `backend/app.py` | **API / Web Server** | Flask REST API entry point. Manages CORS, initializes DB, handles HTTP routes (`GET/POST/PUT`), and seeds default target sites (`PetalRank` & `LinkSprig`). |
| `frontend/vite.config.js` | **Frontend Config** | Configures Vite bundler and maps `/api/*` frontend calls to backend `http://127.0.0.1:5000` proxy. |
| `frontend/src/App.jsx` | **React Master Page** | Maintains top-level React state (`websites`, `histories`, `systemHealth`), triggers 30s auto-polling, and coordinates child components. |
| `frontend/src/components/WebsiteCard.jsx` | **UI Component** | Displays live HTTP status badge, latency, 24h uptime %, SSL remaining days, and triggers manual "Check Now". |
| `frontend/src/components/ResponseTimeChart.jsx` | **UI Component** | Uses `Recharts` to draw gradient time-series curves comparing latency over 24 hours. Converts UTC to user's browser local time. |
| `frontend/src/components/StatusHistoryTimeline.jsx` | **UI Component** | Renders real SQLite health check events with tab filters (**All Sites**, **PetalRank**, **LinkSprig**). |
| `frontend/src/components/RecentErrorsLog.jsx` | **UI Component** | Displays error details whenever a check fails. |

---

## 2. Full Backend & End-to-End Data Flow

```text
React Component (UI) 
  └─> fetch('/api/websites') 
        └─> Vite Proxy (vite.config.js:5173 -> 5000) 
              └─> Flask Endpoint (app.py) 
                    └─> Helper / Service (app.py -> get_site_summary()) 
                          └─> SQLAlchemy Query (models.py) 
                                └─> SQLite DB (website_monitor.db) 
                                      └─> JSON Serialization (to_dict()) 
                                            └─> HTTP 200 OK Response 
                                                  └─> React State Update (`setWebsites`) 
                                                        └─> Virtual DOM Re-render
```

> **Learning Point**: Frontend aur Backend ke beech `CORS` (Cross-Origin Resource Sharing) handshakes aur Vite Proxy rule zaroori hota hai taaki local development mein `http://localhost:5173` bina security blocks ke `http://127.0.0.1:5000` se baatchat kar sake.

---

## 3. Detailed REST API Specification

### 1. `GET /api/health`
- **Defined In**: `backend/app.py` (`system_health()`)
- **Purpose**: System readiness check (database status, total sites, server time).
- **Database Access**: Queries `Website.query.count()` and latest `HealthCheck` record.
- **Response Example**:
  ```json
  {
    "status": "healthy",
    "database": "connected",
    "websites_monitored": 2,
    "last_system_check": "2026-08-12T10:18:24.454361",
    "timestamp": "2026-08-12T10:46:44.123456"
  }
  ```

### 2. `GET /api/websites`
- **Defined In**: `backend/app.py` (`get_websites()`)
- **Purpose**: Monitored websites list aur unka latest status summary & 24h uptime % fetch karna.
- **Database Access**: `Website.query.order_by(Website.id.asc()).all()`. Uses `get_site_summary(site)` to query latest check & recent 24h checks.

### 3. `GET /api/websites/<id>/health`
- **Defined In**: `backend/app.py` (`get_website_health()`)
- **Purpose**: Single site ki full summary + latest 10 failed check logs fetch karna (`is_up == False`).

### 4. `GET /api/websites/<id>/history?hours=24`
- **Defined In**: `backend/app.py` (`get_website_history()`)
- **Purpose**: Time-series health checks return karna last N hours ka (default 24 hours).

### 5. `POST /api/websites/<id>/check`
- **Defined In**: `backend/app.py` (`trigger_website_check()`)
- **Purpose**: Manual "Check Now" button. Instant health check run karta hai, result SQLite mein save karta hai, aur instant update dict return karta hai.

### 6. `PUT /api/websites/<id>`
- **Defined In**: `backend/app.py` (`update_website()`)
- **Purpose**: Configurable site update (Name / URL). Agar URL change hota hai, to naye URL par misattribution roknay ke liye puranay URL ke check records clear kar deta hai.

---

## 4. Database Architecture (SQLite & SQLAlchemy)

### Schema & Tables (`backend/models.py`)

#### 1. `websites` Table
- `id` (INTEGER PRIMARY KEY)
- `name` (VARCHAR 100)
- `url` (VARCHAR 255)
- `created_at` (DATETIME, default UTC)

#### 2. `health_checks` Table
- `id` (INTEGER PRIMARY KEY)
- `website_id` (INTEGER FOREIGN KEY -> `websites.id`)
- `checked_at` (DATETIME, Indexed for fast time-series filtering)
- `is_up` (BOOLEAN)
- `status_code` (INTEGER)
- `response_time_ms` (FLOAT)
- `error_message` (TEXT)
- `ssl_valid` (BOOLEAN)
- `ssl_expiry` (DATETIME)

---

## 5. Complete "Check Now" Interactive Execution Flow

```text
1. User clicks "Check Now" button (WebsiteCard.jsx)
   │
2. WebsiteCard.jsx calls onManualCheck(site.id) [id = 1]
   │
3. App.jsx handleManualCheck(1) sets checkingSiteId = 1 (triggers spinner UI)
   │
4. Browser sends HTTP POST request to /api/websites/1/check
   │
5. Flask receives request in app.py -> trigger_website_check(1)
   │
6. Calls scheduler.py -> check_single_website(app, 1) inside app context
   │
7. Calls checker.py -> perform_health_check('https://app.petalrank.com/')
   │
8. Inside perform_health_check():
   ├── Records start = time.perf_counter()
   ├── Executes requests.get('https://app.petalrank.com/', timeout=10)
   ├── Calculates latency = round((end - start) * 1000, 2)
   ├── Checks status code (200 OK -> is_up = True)
   └── Calls check_ssl('https://app.petalrank.com/'):
       ├── Connects via socket.create_connection(('app.petalrank.com', 443))
       ├── Wraps with ssl.create_default_context()
       ├── Fetches peer cert getpeercert()['notAfter']
       └── Parses datetime.strptime() -> ssl_expiry date
   │
9. check_single_website creates new HealthCheck model instance
   │
10. Executes db.session.add(check) and db.session.commit() [Saves row to SQLite]
   │
11. Converts check to dictionary inside session (check.to_dict()) [Prevents DetachedInstanceError]
   │
12. Flask returns HTTP 200 JSON payload to React
   │
13. App.jsx receives response and invokes await fetchData()
   │
14. React updates state -> UI re-renders Website Card, Latency Chart & Timeline in real time!
```

---

## 6. Background Scheduling (APScheduler)

- **Configuration**: `backend/services/scheduler.py` (`BackgroundScheduler()`).
- **Job 1 (5-Minute Health Checks)**: `scheduler.add_job(func=run_all_checks, trigger='interval', minutes=5, id='website_health_check_job')`.
- **Job 2 (Daily 7-Day Cleanup)**: `scheduler.add_job(func=cleanup_old_health_checks, trigger='interval', hours=24, id='database_cleanup_job')`.
- **Non-blocking Execution**: `BackgroundScheduler` background daemon threads use karta hai. Flask request handling worker threads se bilkul alag rehta hai. Isse scheduled checks run hone par user ke REST API requests kabhi wait/block nahi hote.

> **Learning Point**: Thread safety and Error Isolation. Har site check ko `try/except` block mein wrap kiya gaya hai `check_single_website()` ke andar. Primary rule: **"One failed website check must never crash the scheduler or stop other site checks."**

---

## 7. Response Time (`response_time_ms`) Calculation

In `backend/services/checker.py`, precision high-resolution clock `time.perf_counter()` is used:

```python
start_time = time.perf_counter()
response = requests.get(url, timeout=10, allow_redirects=True, headers={'User-Agent': 'WebsiteHealthMonitor/1.0'})
response_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
```

---

## 8. SSL Certificate Inspection Logic

In `backend/services/checker.py` (`check_ssl` function):

```python
context = ssl.create_default_context()
with socket.create_connection((hostname, port), timeout=5) as sock:
    with context.wrap_socket(sock, server_hostname=hostname) as ssock:
        cert = ssock.getpeercert()
        not_after_str = cert['notAfter'] # e.g. 'Nov 03 14:58:27 2026 GMT'
        ssl_expiry = datetime.strptime(not_after_str, '%b %d %H:%M:%S %Y %Z')
        ssl_valid = ssl_expiry > datetime.utcnow()
```

---

## 9. 24-Hour Uptime Percentage Calculation

In `backend/app.py` (`get_site_summary` function):

```python
since_time = datetime.utcnow() - timedelta(hours=24)
recent_checks = HealthCheck.query.filter(
    HealthCheck.website_id == site.id,
    HealthCheck.checked_at >= since_time
).all()

if recent_checks:
    total_checks = len(recent_checks)
    up_checks = sum(1 for c in recent_checks if c.is_up)
    uptime_percentage = round((up_checks / total_checks) * 100, 2)
else:
    uptime_percentage = 100.0
```

---

## 10. Recharts Visualization Engine

- **API Source**: `GET /api/websites/<id>/history?hours=24`.
- **Component**: `frontend/src/components/ResponseTimeChart.jsx`.
- **Timezone Conversion**: ISO UTC timestamp (e.g. `2026-08-12T08:00:14`) ko browser JavaScript local time parse karne ke liye `parseUtcDate` helper function string ke end mein `'Z'` check karta hai:
  ```javascript
  const parseUtcDate = (dateStr) => {
    if (!dateStr) return null;
    if (typeof dateStr === 'string' && !dateStr.endsWith('Z') && !dateStr.includes('+')) {
      return new Date(dateStr + 'Z');
    }
    return new Date(dateStr);
  };
  ```

---

## 11. Incident & Failure Log Pipeline

- Whenever `perform_health_check()` catches a HTTP error status (>= 400), timeout, connection error, or DNS failure, it creates a `HealthCheck` record with `is_up = False` and populates `error_message`.
- In `backend/app.py`, `get_website_health()` queries:
  ```python
  recent_errors = HealthCheck.query.filter(
      HealthCheck.website_id == site.id,
      HealthCheck.is_up == False
  ).order_by(HealthCheck.checked_at.desc()).limit(10).all()
  ```
- Component `RecentErrorsLog.jsx` checks if `allErrors.length === 0`. If no errors exist, it displays **"No Incidents Detected"**.

---

## 12. Phase 2 Architecture: Status History Timeline & Auto Cleanup

- **Status History Timeline (`frontend/src/components/StatusHistoryTimeline.jsx`)**:
  - SQLite database ke real health checks stream ko chronological timeline mein present karta hai.
  - Interactive Tab Filters (**All Sites**, **PetalRank**, **LinkSprig**) features provide karta hai, jo `site.id` based filtering perform karke individual site history inspect karne deta hai.
- **Automatic Database Cleanup (`backend/services/scheduler.py`)**:
  - `cleanup_old_health_checks(app, days=7)` function `HealthCheck.checked_at < (now - 7 days)` SQL query run karke 7 din se purane records ko memory bloated hone se pehle safe background transaction mein purge karta hai.

---

## Final Executive Summary & Learning Roadmap

### A. Complete Project Architecture Diagram

```text
+-----------------------------------------------------------------------------------+
|                                  BROWSER (UI Layer)                                |
|  [Header] [Website Cards (PetalRank / LinkSprig)] [Recharts 24h] [Timeline]       |
+-----------------------------------------+-----------------------------------------+
                                          |
                                HTTP Fetch / REST API
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                                VITE DEV SERVER PROXY                              |
|                          Proxy Rule: /api/* -> 127.0.0.1:5000                     |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                               FLASK WEB SERVER (Backend)                           |
|  Endpoints: GET /api/websites, POST /api/websites/<id>/check, GET /api/health     |
+--------------------+------------------------------------+-------------------------+
                     |                                    |
            Uses Service Modules                         DB Access
                     |                                    |
                     v                                    v
+------------------------------------------+  +-------------------------------------+
|        SERVICES & MONITOR ENGINE         |  |         SQLALCHEMY ORM / DB         |
|  - checker.py (HTTP Latency, Socket SSL) |  |  - models.py (Website, HealthCheck) |
|  - scheduler.py (APScheduler 5m & 7d DB) |  |  - SQLite (instance/website_monitor)|
+------------------------------------------+  +-------------------------------------+
```

---

### B. Frontend → Backend → Database Data Flow Table

| Flow Step | Action | Technical Mechanism |
| :--- | :--- | :--- |
| **1. UI Trigger** | User clicks "Check Now" or 30s auto-timer fires | React `fetchData()` in `App.jsx` |
| **2. Proxy Routing** | Request sent to `/api/websites/1/check` | Vite routes request to `http://127.0.0.1:5000` |
| **3. API Endpoint** | `@app.route('/api/websites/<id>/check')` | Executes `check_single_website(app, 1)` |
| **4. Network Check** | HTTP Request & Socket Handshake | `requests.get()` + `ssl.create_default_context()` |
| **5. DB Insert** | Write record to SQLite | `db.session.add(check)` + `db.session.commit()` |
| **6. Response & Render** | Return JSON -> State update -> Virtual DOM | `setWebsites()` -> Component Re-render |

---

### C. Complete API List

1. `GET /api/health` — System status & database connectivity check.
2. `GET /api/websites` — Lists monitored sites + latest check summary + 24h uptime %.
3. `GET /api/websites/<id>/health` — Single website detailed status & recent incident error logs.
4. `GET /api/websites/<id>/history?hours=24` — Time-series health check records for Recharts and Status Timeline.
5. `POST /api/websites/<id>/check` — Instant manual health check trigger.
6. `PUT /api/websites/<id>` — Configurable site update (Name/URL) with misattribution protection.

---

### D. 10 Most Important Concepts to Learn from This Codebase

1. **Non-Blocking Background Tasks**: Using `APScheduler` background threads to execute cron/interval jobs without blocking web server requests.
2. **Precision Performance Timing**: Using `time.perf_counter()` over wall-clock time for accurate latency measurement in milliseconds.
3. **Low-Level Socket TLS/SSL Inspection**: Using Python standard library `socket` and `ssl` modules to inspect X.509 certificate expiry without third-party tools.
4. **ORM Detached Instance Handling**: Converting SQLAlchemy models to dictionaries (`to_dict()`) inside active DB sessions before closing transactions.
5. **Database Transaction Safeguards & Exception Isolation**: Wrapping database writes in `try/except` with explicit `db.session.rollback()` to prevent SQLite file locking crashes.
6. **Vite Development Proxy Configuration**: Mapping frontend `/api` routes to backend ports to eliminate CORS issues during development.
7. **Timezone Representation Best Practices**: Storing all timestamps in UTC in backend/database and converting to user's local timezone in frontend using standard JavaScript `Date` methods.
8. **React Custom State Synchronization**: Managing application state (`websites`, `histories`) via `useCallback` and `useEffect` auto-polling loops.
9. **Data Misattribution Protection**: Purging legacy check records when a website's target URL is re-configured to prevent old errors from contaminating a new site.
10. **Data Retention & Auto-Cleanup Policies**: Implementing background database purge jobs (`HealthCheck.checked_at < cutoff`) to keep database sizes lean and performant.

---

### E. Recommended Code Study Order

1. **Start with Schemas (`backend/models.py`)**: Understand how data structures (`Website` and `HealthCheck`) are modeled.
2. **Study Core Engine (`backend/services/checker.py`)**: Understand how HTTP requests, latency measurement, and SSL checks operate.
3. **Study Routing & API Layer (`backend/app.py`)**: See how Flask connects URLs to DB queries and service functions.
4. **Study Background Scheduling (`backend/services/scheduler.py`)**: Understand how APScheduler runs non-blocking recurring tasks.
5. **Study Frontend State Flow (`frontend/src/App.jsx`)**: Understand React state management and API polling loops.
6. **Study UI Components (`WebsiteCard.jsx`, `ResponseTimeChart.jsx`, `StatusHistoryTimeline.jsx`)**: Learn how raw API data is transformed into glassmorphic dashboards, Recharts graphs, and interactive timelines.
