# PetalRank Health Monitor Service Mapping & Telemetry Architecture

This document defines the authoritative monitoring mapping for all PetalRank internal endpoints and external services identified in `PETALRANK_API_INVENTORY.md`.

---

## 1. Monitoring Principles & Security Rules

1. **Zero Credit Consumption**: External services that charge per API call (DataForSEO, Groq, OpenAI, Gemini, RapidAPI, VirusTotal, OpenPageRank) must **never** be invoked directly for health monitoring.
2. **Zero Side-Effects / Zero Data Mutation**: Monitoring operations must **never** create subscriptions, trigger Razorpay payments, send emails, generate AI content, alter WordPress posts, or modify MongoDB production records.
3. **No Secret Exposure**: Environment variable names only (`DATAFORSEO_LOGIN`, `OPENAI_API_KEY`, etc.) are referenced. Raw keys, tokens, passwords, database URIs, or session cookies are strictly prohibited from logs, REST endpoints, and UI components.
4. **No Fake / Seeded Quotas**: Seeded SQLite values must **never** be represented as production usage. If production telemetry or database tracking (`api_usage_tracker`) does not safely expose a remaining quota balance, the Health Monitor displays **`Unavailable`**.

---

## 2. Comprehensive Service Health & Quota Mappings

### 1. Google Analytics Data & Admin APIs
- **Service Name**: Google Analytics 4 (Data & Admin APIs)
- **Actual Endpoint / Client**: `https://analyticsdata.googleapis.com/v1beta/properties/{property_id}:runReport`
- **Authentication Type**: OAuth 2.0 (Access Token / Refresh Token) / Service Account
- **Required Environment Variable Name**: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_SERVICE_ACCOUNT_FILE`
- **Safe Health-Check Method**: Inspect OAuth token freshness / safe read-only property metadata query.
- **Can Consume Credits**: **No** (Standard Google API tier).
- **Can Modify Data**: **No** (Read-only query).
- **Check Location**: Via PetalRank telemetry & read-only token status.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE** (No remaining quota balance API exposed in code).
- **Display Status When Unavailable**: `Quota: Unavailable`
- **Classification**: `REAL_SAFE_CHECK`

---

### 2. Google Search Console API
- **Service Name**: Google Search Console API
- **Actual Endpoint / Client**: `https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query`
- **Authentication Type**: OAuth 2.0 (Access Token / Refresh Token)
- **Required Environment Variable Name**: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- **Safe Health-Check Method**: Verify GSC OAuth scope and token presence (`GET /api/projects/{id}/check-gsc-scope`).
- **Can Consume Credits**: **No**.
- **Can Modify Data**: **No** (Read-only query).
- **Check Location**: Via PetalRank telemetry / token verification.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Quota: Unavailable`
- **Classification**: `REAL_SAFE_CHECK`

---

### 3. Google PageSpeed Insights
- **Service Name**: Google PageSpeed Insights API
- **Actual Endpoint / Client**: `https://www.googleapis.com/pagespeedonline/v5/runPagespeed`
- **Authentication Type**: API Key
- **Required Environment Variable Name**: `GOOGLE_PSI_KEY`, `GOOGLE_PAGESPEED_API_KEY`
- **Safe Health-Check Method**: Read-only lightweight GET query or cached PageSpeed report inspection.
- **Can Consume Credits**: **No** (Free quota).
- **Can Modify Data**: **No**.
- **Check Location**: Direct read-only GET / Cached application state.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Quota: Unavailable`
- **Classification**: `REAL_SAFE_CHECK`

---

### 4. DataForSEO Rank Engine
- **Service Name**: DataForSEO SERP & Keyword API
- **Actual Endpoint / Client**: `https://api.dataforseo.com/v3/serp/google/organic/live/advanced`
- **Authentication Type**: Basic Auth (Username + Password)
- **Required Environment Variable Name**: `DATAFORSEO_LOGIN`, `DATAFORSEO_PASSWORD`
- **Safe Health-Check Method**: **DO NOT CHECK DIRECTLY**. Inspect Basic Auth configuration status and application error logs (e.g. 401/429 status code retries).
- **Can Consume Credits**: **YES** (Direct calls consume paid credits).
- **Can Modify Data**: **No**.
- **Check Location**: PetalRank telemetry / Credential configuration status only.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE** (Remaining credit balance is not provided without a credit-draining call).
- **Display Status When Unavailable**: `Remaining credits: Unavailable`
- **Classification**: `CREDENTIAL_STATUS_ONLY`

---

### 5. OpenAI GPT API
- **Service Name**: OpenAI GPT API
- **Actual Endpoint / Client**: `https://api.openai.com/v1/chat/completions` (`openai.OpenAI` SDK)
- **Authentication Type**: Bearer API Key
- **Required Environment Variable Name**: `OPENAI_API_KEY`
- **Safe Health-Check Method**: **DO NOT CHECK DIRECTLY**. Track response telemetry, HTTP 429 rate limit exceptions, and API key presence.
- **Can Consume Credits**: **YES** (Direct completions consume paid tokens).
- **Can Modify Data**: **No**.
- **Check Location**: PetalRank response metadata & application error logs.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE** (No provider quota balance endpoint in app).
- **Display Status When Unavailable**: `Quota: Provider data unavailable`
- **Classification**: `CREDENTIAL_STATUS_ONLY`

---

### 6. Google Gemini AI Engine
- **Service Name**: Google Generative AI (Gemini)
- **Actual Endpoint / Client**: `https://generativelanguage.googleapis.com/v1beta/models` (`google.generativeai` SDK)
- **Authentication Type**: API Key
- **Required Environment Variable Name**: `GENAI_API_KEY`, `GEMINI_API_KEY`
- **Safe Health-Check Method**: **DO NOT CHECK DIRECTLY**. Track HTTP 429 quota exhaustion telemetry from application logs.
- **Can Consume Credits**: **YES** (Consumes quota).
- **Can Modify Data**: **No**.
- **Check Location**: Application telemetry & 429 exception logging.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Quota: Provider data unavailable`
- **Classification**: `CREDENTIAL_STATUS_ONLY`

---

### 7. Groq AI Engine
- **Service Name**: Groq Fast AI Inference Engine
- **Actual Endpoint / Client**: `https://api.groq.com/openai/v1/chat/completions` (`groq.Groq` SDK)
- **Authentication Type**: Bearer API Key
- **Required Environment Variable Name**: `GROQ_API_KEY`
- **Safe Health-Check Method**: **DO NOT CHECK DIRECTLY**. Monitor application fallback logs for `rate_limit_exceeded`, `429`, or `503`.
- **Can Consume Credits**: **YES**.
- **Can Modify Data**: **No**.
- **Check Location**: Application error logs & response metadata.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Quota: Provider data unavailable`
- **Classification**: `CREDENTIAL_STATUS_ONLY`

---

### 8. Razorpay Billing Gateway
- **Service Name**: Razorpay Subscriptions & Payment Gateway
- **Actual Endpoint / Client**: `https://api.razorpay.com/v1/subscriptions` (`razorpay.Client` SDK)
- **Authentication Type**: API Key ID + API Key Secret / Webhook Signature
- **Required Environment Variable Name**: `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`
- **Safe Health-Check Method**: Validate presence of API Key ID and inspect database payment webhook event logs.
- **Can Consume Credits**: **No** (API administration), but transactions mutate billing state.
- **Can Modify Data**: **Yes** (If live payment calls are executed).
- **Check Location**: Database subscription/payment records (`db.subscriptions`, `db.payments`) & credential status.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `REAL_TELEMETRY`

---

### 9. WordPress REST Integration
- **Service Name**: WordPress REST API Integration
- **Actual Endpoint / Client**: `{site_url}/wp-json/wp/v2/users/me`
- **Authentication Type**: Basic Auth (Username + Application Password)
- **Required Environment Variable Name**: `WP_URL`, `WP_USER`, `WP_APP_PASSWORD`
- **Safe Health-Check Method**: Execute safe read-only GET request to `/wp-json/wp/v2/users/me` or `/wp-json/`.
- **Can Consume Credits**: **No**.
- **Can Modify Data**: **No** (Read-only check).
- **Check Location**: Direct read-only GET check.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE** (No site post quota).
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `REAL_SAFE_CHECK`

---

### 10. SMTP Mail Server
- **Service Name**: SMTP Email Server
- **Actual Endpoint / Client**: `mail.petalrank.com:465` (SSL/TLS) / `smtp.gmail.com:587`
- **Authentication Type**: Basic Auth (EMAIL_ADDRESS + EMAIL_PASSWORD)
- **Required Environment Variable Name**: `SMTP_SERVER`, `SMTP_PORT`, `EMAIL_ADDRESS`, `EMAIL_PASSWORD`
- **Safe Health-Check Method**: Perform TLS socket connection handshake only (`socket.create_connection` + `ssl.wrap_socket`). **Do not send emails**.
- **Can Consume Credits**: **No**.
- **Can Modify Data**: **No** (Connection only).
- **Check Location**: Direct socket handshake.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `REAL_SAFE_CHECK`

---

### 11. RapidAPI Keyword Insight
- **Service Name**: RapidAPI Google Keyword Insight
- **Actual Endpoint / Client**: `https://google-keyword-insight1.p.rapidapi.com/keysuggest`
- **Authentication Type**: API Key (`X-RapidAPI-Key`)
- **Required Environment Variable Name**: `RAPID_API_KEY`
- **Safe Health-Check Method**: **DO NOT CHECK DIRECTLY**. Check API key configuration status.
- **Can Consume Credits**: **YES**.
- **Can Modify Data**: **No**.
- **Check Location**: Credential status only.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `CREDENTIAL_STATUS_ONLY`

---

### 12. VirusTotal Domain Reputation
- **Service Name**: VirusTotal API
- **Actual Endpoint / Client**: `https://www.virustotal.com/api/v3/urls/{url_id}`
- **Authentication Type**: API Key
- **Required Environment Variable Name**: `VT_API_KEY`
- **Safe Health-Check Method**: **DO NOT CHECK DIRECTLY**. Check API key configuration status.
- **Can Consume Credits**: **YES** (Consumes API request quota).
- **Can Modify Data**: **No**.
- **Check Location**: Credential status only.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `CREDENTIAL_STATUS_ONLY`

---

### 13. MongoDB Atlas Database
- **Service Name**: MongoDB Atlas Database
- **Actual Endpoint / Client**: `mongodb+srv://...` (`pymongo` / `core/db.py`)
- **Authentication Type**: Connection String Auth
- **Required Environment Variable Name**: `MONGODB_URI`, `MONGO_URI`
- **Safe Health-Check Method**: Execute lightweight database ping (`db.command('ping')` or `db.users.find_one({}, {'_id': 1})`).
- **Can Consume Credits**: **No**.
- **Can Modify Data**: **No** (Read-only ping).
- **Check Location**: Direct connection ping.
- **Quota / Remaining Available**: **QUOTA_UNAVAILABLE**.
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `REAL_SAFE_CHECK`

---

### 14. PetalRank Internal Feature Usage (`api_usage_tracker`)
- **Service Name**: PetalRank `api_usage_tracker` Collection Telemetry
- **Actual Endpoint / Client**: MongoDB collection `api_usage_tracker` (`user_id`, `feature`, `month_key`, `used`, `limit`)
- **Authentication Type**: Internal Database Query
- **Required Environment Variable Name**: `MONGODB_URI`
- **Safe Health-Check Method**: Query `api_usage_tracker` collection for real user feature usage metrics.
- **Can Consume Credits**: **No**.
- **Can Modify Data**: **No** (Read-only query).
- **Check Location**: Direct MongoDB collection query.
- **Quota / Remaining Available**: **QUOTA_AVAILABLE** (For features tracked in `api_usage_tracker` with explicit `used` & `limit`).
- **Display Status When Unavailable**: `Unavailable`
- **Classification**: `REAL_TELEMETRY`

---

## 3. Summary Mapping Matrix

| Service | Health Method | Auth | Source | Credit Risk | Quota | Recommended Monitoring | Classification |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **GA4 / GSC** | Read-only OAuth scope / token test | OAuth 2.0 | Google APIs | No | Unavailable | Token inspection & cached project metrics | `REAL_SAFE_CHECK` |
| **PageSpeed Insights** | Lightweight GET / cached report | API Key | Google PSI | No | Unavailable | Read-only GET / cached results | `REAL_SAFE_CHECK` |
| **DataForSEO** | Basic Auth config & error logs | Basic Auth | Application logs | **High** | Unavailable | Credential status & 429 error logs | `CREDENTIAL_STATUS_ONLY` |
| **OpenAI GPT** | Telemetry & 429 log tracking | API Key | Application logs | **High** | Unavailable | Credential status & 429 telemetry | `CREDENTIAL_STATUS_ONLY` |
| **Google Gemini** | Telemetry & 429 log tracking | API Key | Application logs | **High** | Unavailable | Credential status & 429 telemetry | `CREDENTIAL_STATUS_ONLY` |
| **Groq AI** | Fallback exception log tracking | API Key | Application logs | **High** | Unavailable | Credential status & 429 telemetry | `CREDENTIAL_STATUS_ONLY` |
| **Razorpay** | Payment DB log & Webhook status | Key ID + Secret | `db.payments` | No | Unavailable | DB subscription/payment event logs | `REAL_TELEMETRY` |
| **WordPress REST** | Read-only GET `/wp-json/` | Basic / App Pass | WP Site REST | No | Unavailable | Read-only GET check | `REAL_SAFE_CHECK` |
| **SMTP Mail** | TLS socket handshake on 465 | Basic Auth | Mail Server | No | Unavailable | Connection-only TLS socket test | `REAL_SAFE_CHECK` |
| **RapidAPI / VT** | Credential configuration check | API Key | Environment | **High** | Unavailable | Credential status only | `CREDENTIAL_STATUS_ONLY` |
| **MongoDB Atlas** | Database `ping` command | Connection String | MongoDB | No | Unavailable | Connection ping query | `REAL_SAFE_CHECK` |
| **Internal Usage** | Query `api_usage_tracker` | Database Query | `api_usage_tracker` | No | **Available** | Real MongoDB collection query | `QUOTA_AVAILABLE` |
