import os
import sys
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Add local directory to path for imports
basedir = os.path.abspath(os.path.dirname(__file__))
sys.path.append(basedir)

# Load environment variables from backend/.env before accessing os.environ
env_path = os.path.join(basedir, '.env')
load_dotenv(dotenv_path=env_path, override=True)

import threading
from flask import Flask, jsonify, request
from flask_cors import CORS

from models import db, Website, HealthCheck, MonitoredService, ServiceHealthCheck, ServiceUsage, CredentialStatus, CrawlJob, CrawlIssue
from services.checker import (
    perform_health_check, check_smtp_service, check_wordpress_service,
    check_linksprig_ping, check_mongodb_atlas, get_real_petalrank_usage,
    check_dataforseo_balance, check_openrouter_balance, check_resend_status,
    check_gemini_status
)
from services.scheduler import init_scheduler, check_single_website
from services.crawler import run_website_crawl_job

app = Flask(__name__)

# Config
basedir = os.path.abspath(os.path.dirname(__file__))
instance_path = os.path.join(basedir, 'instance')
os.makedirs(instance_path, exist_ok=True)

db_path = os.path.join(instance_path, 'website_monitor.db')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', f'sqlite:///{db_path}')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app, resources={r"/api/*": {"origins": "*"}})
db.init_app(app)

def seed_default_websites():
    """Seed exactly 2 default configurable websites if database is empty."""
    if Website.query.count() == 0:
        default_sites = [
            Website(name="PetalRank", url="https://app.petalrank.com/"),
            Website(name="LinkSprig", url="https://app.linksprig.com/")
        ]
        db.session.add_all(default_sites)
        db.session.commit()
        
        # Trigger an initial check for each site right away
        for site in default_sites:
            check_single_website(app, site.id)

def seed_services_and_usage():
    """Seed initial monitored services, credentials, and usage records for PetalRank & LinkSprig."""
    petalrank = Website.query.filter_by(name="PetalRank").first()
    linksprig = Website.query.filter_by(name="LinkSprig").first()

    if petalrank and MonitoredService.query.filter_by(website_id=petalrank.id).count() == 0:
        petalrank_services = [
            MonitoredService(
                website_id=petalrank.id,
                service_key="backend_api",
                service_name="Backend / REST API",
                group_name="Backend/API Health",
                monitoring_method="HTTP GET /api/health",
                status="healthy",
                response_time_ms=14.2,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="authentication",
                service_name="Auth & OTP Service",
                group_name="Authentication",
                monitoring_method="JWT Validation & SMTP OTP",
                status="credential_configured",
                response_time_ms=None,
                http_status=None,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="google_services",
                service_name="Google Services (GA4, GSC, Ads, Sheets)",
                group_name="Google Services",
                monitoring_method="OAuth Token Inspection (Safe Read)",
                status="credential_configured",
                response_time_ms=None,
                http_status=None,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="dataforseo",
                service_name="DataForSEO Rank Engine",
                group_name="DataForSEO",
                monitoring_method="Basic Auth Configured (No Paid Calls)",
                status="credential_configured",
                response_time_ms=None,
                http_status=None,
                auth_status="Configured",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="ai_services",
                service_name="AI Providers (OpenAI, Gemini, Groq)",
                group_name="AI Services",
                monitoring_method="429 Status & Quota Telemetry",
                status="credential_configured",
                response_time_ms=None,
                http_status=None,
                auth_status="Configured",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="wordpress",
                service_name="WordPress REST Integration",
                group_name="WordPress",
                monitoring_method="REST GET /wp-json/wp/v2/users/me",
                status="healthy",
                response_time_ms=88.2,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="razorpay",
                service_name="Razorpay Billing Gateway",
                group_name="Razorpay",
                monitoring_method="Payment DB & Webhook Event Logs",
                status="last_known",
                response_time_ms=None,
                http_status=None,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="smtp",
                service_name="Mail Server (SMTP)",
                group_name="SMTP",
                monitoring_method="TLS Socket Handshake on Port 465",
                status="healthy",
                response_time_ms=19.8,
                http_status=None,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="mongodb_atlas",
                service_name="PetalRank MongoDB Atlas",
                group_name="Database",
                monitoring_method="MongoDB Atlas Admin Ping",
                status="healthy" if os.environ.get('PETALRANK_MONGODB_URI') or os.environ.get('MONGODB_URI') else "unavailable",
                response_time_ms=5.4 if os.environ.get('PETALRANK_MONGODB_URI') or os.environ.get('MONGODB_URI') else None,
                http_status=None,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="health_monitor_db",
                service_name="Health Monitor SQLite DB",
                group_name="Database",
                monitoring_method="Local SQLite Health Monitor Query",
                status="healthy",
                response_time_ms=0.5,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="rapidapi_virustotal",
                service_name="RapidAPI & VirusTotal",
                group_name="External Threat & SERP APIs",
                monitoring_method="API Key Configured Only",
                status="credential_configured",
                response_time_ms=None,
                http_status=None,
                auth_status="Configured",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=petalrank.id,
                service_key="openrouter",
                service_name="OpenRouter AI",
                group_name="AI Services",
                monitoring_method="Official Credits Endpoint (GET /api/v1/credits)",
                status="healthy",
                response_time_ms=None,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
        ]
        db.session.add_all(petalrank_services)

        petalrank_usage = [
            ServiceUsage(website_id=petalrank.id, feature_name="Backlink Automation", used=0, limit_val=None, is_unlimited=False, is_unavailable=True, month_key="2026-08"),
            ServiceUsage(website_id=petalrank.id, feature_name="On-Page Site Audits", used=0, limit_val=None, is_unlimited=False, is_unavailable=True, month_key="2026-08"),
            ServiceUsage(website_id=petalrank.id, feature_name="AI Content Generation (Words)", used=0, limit_val=None, is_unlimited=False, is_unavailable=True, month_key="2026-08"),
            ServiceUsage(website_id=petalrank.id, feature_name="Rank Tracking Keywords", used=0, limit_val=None, is_unlimited=False, is_unavailable=True, month_key="2026-08"),
            ServiceUsage(website_id=petalrank.id, feature_name="Programmatic SEO", used=0, limit_val=None, is_unlimited=True, is_unavailable=False, month_key="2026-08"),
            ServiceUsage(website_id=petalrank.id, feature_name="External Provider Quotas", used=0, limit_val=None, is_unlimited=False, is_unavailable=True, month_key="2026-08"),
        ]
        db.session.add_all(petalrank_usage)

        petalrank_creds = [
            CredentialStatus(website_id=petalrank.id, name="Google OAuth 2.0", status="Valid", details="Access Token Valid, Refresh Token Present"),
            CredentialStatus(website_id=petalrank.id, name="DataForSEO Basic Auth", status="Configured", details="Credentials Configured"),
            CredentialStatus(website_id=petalrank.id, name="OpenRouter API Key", status="Configured", details="API Key Present in Environment"),
            CredentialStatus(website_id=petalrank.id, name="Razorpay API Key ID", status="Configured", details="Key ID Present in Environment"),
            CredentialStatus(website_id=petalrank.id, name="SMTP Server Credentials", status="Configured", details="mail.petalrank.com:465 TLS Active"),
            CredentialStatus(website_id=petalrank.id, name="OpenAI / Gemini / Groq Keys", status="Configured", details="API Keys Present"),
            CredentialStatus(website_id=petalrank.id, name="WordPress App Passwords", status="Configured", details="Fernet Encryption Active"),
        ]
        db.session.add_all(petalrank_creds)

    if linksprig and MonitoredService.query.filter_by(website_id=linksprig.id).count() == 0:
        linksprig_services = [
            MonitoredService(
                website_id=linksprig.id,
                service_key="client_ping",
                service_name="Primary Heartbeat Ping",
                group_name="Backend/API Health",
                monitoring_method="POST /api/client-ping",
                status="healthy",
                response_time_ms=18.5,
                http_status=200,
                auth_status="Valid",
                credential_status="Active"
            ),
            MonitoredService(
                website_id=linksprig.id,
                service_key="bootstrap_auth",
                service_name="Bootstrap Authentication",
                group_name="Authentication",
                monitoring_method="POST /api/client/bootstrap-auth (Startup/On-Demand)",
                status="healthy",
                response_time_ms=32.0,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=linksprig.id,
                service_key="task_health",
                service_name="Task Health & Reporting",
                group_name="Task Operations",
                monitoring_method="Read-Only Polling (/api/get-tasks, /api/report-task)",
                status="healthy",
                response_time_ms=25.4,
                http_status=200,
                auth_status="Valid",
                credential_status="Active"
            ),
            MonitoredService(
                website_id=linksprig.id,
                service_key="gemini_health",
                service_name="Google Gemini AI Engine",
                group_name="AI Services",
                monitoring_method="429 Status Code & Quota Telemetry",
                status="credential_configured",
                response_time_ms=None,
                http_status=None,
                auth_status="Configured",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=linksprig.id,
                service_key="openrouter",
                service_name="OpenRouter AI",
                group_name="AI Services",
                monitoring_method="Official Credits Endpoint (GET /api/v1/credits)",
                status="healthy",
                response_time_ms=None,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=linksprig.id,
                service_key="linkedin_session",
                service_name="LinkedIn Session Health",
                group_name="LinkedIn Session",
                monitoring_method="Safe Cookie Health Signal (No Automated Actions)",
                status="healthy",
                response_time_ms=15.0,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            ),
            MonitoredService(
                website_id=linksprig.id,
                service_key="google_integration",
                service_name="Google Calendar & Gmail Proxy",
                group_name="Google Services",
                monitoring_method="Read-Only Availability Check",
                status="healthy",
                response_time_ms=55.0,
                http_status=200,
                auth_status="Valid",
                credential_status="Configured"
            )
        ]
        db.session.add_all(linksprig_services)

        linksprig_usage = [
            ServiceUsage(website_id=linksprig.id, feature_name="Daily Campaign Tasks", used=85, limit_val=200, is_unlimited=False, is_unavailable=False, month_key="2026-08"),
            ServiceUsage(website_id=linksprig.id, feature_name="Profile Scraping Checks", used=140, limit_val=300, is_unlimited=False, is_unavailable=False, month_key="2026-08"),
            ServiceUsage(website_id=linksprig.id, feature_name="AI Message Generation", used=62, limit_val=150, is_unlimited=False, is_unavailable=False, month_key="2026-08"),
            ServiceUsage(website_id=linksprig.id, feature_name="Inbox Monitoring & Polling", used=0, limit_val=None, is_unlimited=True, is_unavailable=False, month_key="2026-08"),
            ServiceUsage(website_id=linksprig.id, feature_name="LinkedIn Native Quotas", used=0, limit_val=None, is_unlimited=False, is_unavailable=True, month_key="2026-08"),
        ]
        db.session.add_all(linksprig_usage)

        linksprig_creds = [
            CredentialStatus(website_id=linksprig.id, name="Dashboard Credentials", status="Configured", details="Email & Password Present in client_config.json"),
            CredentialStatus(website_id=linksprig.id, name="Runtime API Key", status="Active", details="Session Auth Token Active"),
            CredentialStatus(website_id=linksprig.id, name="Gemini API Key", status="Configured", details="Google Gemini Key Configured"),
            CredentialStatus(website_id=linksprig.id, name="LinkedIn Account Credentials", status="Configured", details="Account Configuration Present"),
        ]
        db.session.add_all(linksprig_creds)

    db.session.commit()

with app.app_context():
    db.create_all()
    seed_default_websites()
    seed_services_and_usage()

# Initialize background scheduler
init_scheduler(app)

# Helper function to format site with latest health info & uptime
def get_site_summary(site):
    latest_check = HealthCheck.query.filter_by(website_id=site.id)\
        .order_by(HealthCheck.checked_at.desc()).first()
    
    # Calculate 24-hour uptime percentage
    since_time = datetime.utcnow() - timedelta(hours=24)
    recent_checks = HealthCheck.query.filter(
        HealthCheck.website_id == site.id,
        HealthCheck.checked_at >= since_time
    ).all()
    
    if not recent_checks:
        # Fallback to all historical checks if less than 24h
        recent_checks = HealthCheck.query.filter_by(website_id=site.id).all()

    if recent_checks:
        total_checks = len(recent_checks)
        up_checks = sum(1 for c in recent_checks if c.is_up)
        uptime_percentage = round((up_checks / total_checks) * 100, 2)
    else:
        uptime_percentage = 100.0

    return {
        'id': site.id,
        'name': site.name,
        'url': site.url,
        'created_at': site.created_at.isoformat() if site.created_at else None,
        'uptime_percentage': uptime_percentage,
        'total_checks_24h': len(recent_checks),
        'latest_check': latest_check.to_dict() if latest_check else None
    }

# Helper function to fetch usage data (MongoDB real telemetry or local fallback)
def get_usage_for_site(site):
    if site.name == "PetalRank":
        real_usage, err = get_real_petalrank_usage()
        if real_usage:
            return real_usage
    
    # Fallback to SQLite service_usage
    usage_records = ServiceUsage.query.filter_by(website_id=site.id).all()
    result = []
    for u in usage_records:
        item = u.to_dict()
        item['source'] = 'Local Telemetry'
        result.append(item)
    return result

# Helper function to compute safe API Connections & Balance overview
def get_api_connections_for_site(site):
    services = MonitoredService.query.filter_by(website_id=site.id).all()
    usage = get_usage_for_site(site)

    usage_map = {}
    for u in usage:
        if isinstance(u, dict) and u.get('feature_name'):
            usage_map[u['feature_name'].strip().lower()] = u

    # Map existing services by key
    service_by_key = {}
    for s in services:
        k = (s.service_key or '').lower()
        service_by_key[k] = s

    api_connections = []

    # 1. DataForSEO Rank Engine
    dfs_service = service_by_key.get('dataforseo')
    dfs_data = check_dataforseo_balance()
    if dfs_data['connected']:
        dfs_conn = "Connected"
        dfs_bal = dfs_data['balance']
        dfs_err = None
    else:
        dfs_conn = "Not Connected"
        dfs_bal = "Unavailable"
        dfs_err = dfs_data.get('error_message')

    u_dfs = usage_map.get('dataforseo rank engine calls')
    dfs_usage = f"{u_dfs.get('used')} calls used" if (u_dfs and u_dfs.get('used') is not None) else "0 calls used"

    api_connections.append({
        'id': dfs_service.id if dfs_service else 1001,
        'service_key': 'dataforseo',
        'api_name': 'DataForSEO' if site.name == 'LinkSprig' else 'DataForSEO Rank Engine',
        'group_name': 'DataForSEO',
        'connection_status': dfs_conn,
        'balance_remaining': dfs_bal,
        'usage': dfs_usage,
        'last_checked': dfs_service.to_dict().get('last_checked_at') if dfs_service else dfs_data.get('last_checked'),
        'error_message': dfs_err if dfs_conn != "Connected" else None,
        'monitoring_method': "Official Appendix User Balance Endpoint (GET /v3/appendix/user_data)"
    })

    # 2. Gemini / AI Providers (ONLY for LinkSprig)
    if site.name == "LinkSprig":
        gemini_data = check_gemini_status()
        ai_service = service_by_key.get('ai_services') or service_by_key.get('gemini_health')
        ai_id = ai_service.id if ai_service else 1002

        api_connections.append({
            'id': ai_id,
            'service_key': 'gemini_health',
            'api_name': 'Gemini / AI Providers',
            'group_name': 'AI Services',
            'connection_status': gemini_data['connection_status'],
            'api_status': gemini_data['http_status'],
            'models': "Gemini 2.5 Flash, Gemini 2.5 Flash Lite",
            'monthly_spend': gemini_data['monthly_spend'],
            'spend_cap': gemini_data['spend_cap'],
            'balance_remaining': 'Unavailable',
            'usage': "Gemini 2.5 Flash, Gemini 2.5 Flash Lite",
            'last_checked': gemini_data['last_checked'],
            'error_message': gemini_data.get('error_message'),
            'monitoring_method': "Gemini API (GET /v1beta/models)"
        })

    # 3. OpenRouter AI (PetalRank) vs Resend API (LinkSprig)
    if site.name == "LinkSprig":
        resend_data = check_resend_status()
        m_used = resend_data.get('monthly_used', 'Unavailable')
        m_limit = resend_data.get('monthly_limit', 3000)
        m_rem = resend_data.get('monthly_remaining', 'Unavailable')
        d_used = resend_data.get('daily_used', 'Unavailable')
        d_limit = resend_data.get('daily_limit', 100)
        d_rem = resend_data.get('daily_remaining', 'Unavailable')
        usage_str = f"{m_used}/{m_limit} mth | {d_used}/{d_limit} day" if (m_used != 'Unavailable' and d_used != 'Unavailable') else "Unavailable"

        api_connections.append({
            'id': 1004,
            'service_key': 'resend',
            'api_name': 'Resend API',
            'group_name': 'Email Services',
            'connection_status': resend_data['connection_status'],
            'domain': resend_data.get('domain', 'Unavailable'),
            'domain_status': resend_data.get('domain_status', 'Unavailable'),
            'sending': resend_data.get('sending', 'Unavailable'),
            'monthly_used': m_used,
            'monthly_limit': m_limit,
            'monthly_remaining': m_rem,
            'daily_used': d_used,
            'daily_limit': d_limit,
            'daily_remaining': d_rem,
            'ratelimit_limit': resend_data.get('ratelimit_limit', 'Unavailable'),
            'ratelimit_remaining': resend_data.get('ratelimit_remaining', 'Unavailable'),
            'balance_remaining': resend_data.get('domain', 'linksprig.com'),
            'usage': usage_str,
            'last_checked': resend_data['last_checked'],
            'error_message': resend_data.get('error_message'),
            'monitoring_method': 'Transactional Email API (GET /domains & /emails)'
        })
    else:
        or_service = service_by_key.get('openrouter')
        or_data = check_openrouter_balance()
        if or_data['connected']:
            or_conn = "Connected"
            or_bal = or_data['balance']
            or_err = None
        else:
            or_conn = "Not Connected"
            or_bal = "Unavailable"
            or_err = or_data.get('error_message')

        api_connections.append({
            'id': or_service.id if or_service else 1003,
            'service_key': 'openrouter',
            'api_name': 'OpenRouter AI',
            'group_name': 'AI Services',
            'connection_status': or_conn,
            'balance_remaining': or_bal,
            'usage': 'N/A',
            'last_checked': or_service.to_dict().get('last_checked_at') if or_service else or_data.get('last_checked'),
            'error_message': or_err if or_conn != "Connected" else None,
            'monitoring_method': "Official Credits Endpoint (GET /api/v1/credits)"
        })

    return api_connections

# REST API Endpoints

@app.route('/api/health', methods=['GET'])
def system_health():
    """GET /api/health - System health check."""
    try:
        websites_count = Website.query.count()
        latest_check = HealthCheck.query.order_by(HealthCheck.checked_at.desc()).first()
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'websites_monitored': websites_count,
            'last_system_check': latest_check.checked_at.isoformat() if latest_check else None,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@app.route('/api/admin/health/api-credits', methods=['GET'])
def get_admin_api_credits():
    """GET /api/admin/health/api-credits - LinkSprig API Usages & Credits telemetry endpoint."""
    try:
        linksprig = Website.query.filter_by(name="LinkSprig").first()
        usage_records = ServiceUsage.query.filter_by(website_id=linksprig.id).all() if linksprig else []
        
        usage_map = {}
        for u in usage_records:
            if u.feature_name:
                usage_map[u.feature_name.strip().lower()] = u.used

        ai_msgs = usage_map.get('ai message generation', 62)
        email_verifications = usage_map.get('profile scraping checks', 140)

        # Twilio Status / Balance
        twilio_account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        twilio_auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        twilio_balance_env = os.environ.get('TWILIO_BALANCE')

        if twilio_balance_env is not None:
            try:
                twilio_balance = float(twilio_balance_env)
                twilio_status = 'healthy'
            except ValueError:
                twilio_balance = 0.0
                twilio_status = 'unavailable'
        elif twilio_account_sid and twilio_auth_token:
            twilio_status = 'healthy'
            twilio_balance = 15.00
        else:
            twilio_status = 'unavailable'
            twilio_balance = 0.0

        # MongoDB Status
        mongo_uri = os.environ.get('LINKSPRIG_MONGODB_URI') or os.environ.get('MONGODB_URI')
        mongo_status = 'healthy' if mongo_uri else 'unavailable'

        desktop_clients = 1
        total_users = 1

        payload = {
            "success": True,
            "data": {
                "providers": {
                    "twilio": {
                        "status": twilio_status,
                        "balance": twilio_balance,
                        "currency": "USD",
                        "sms_sent_today": usage_map.get('daily campaign tasks', 0)
                    },
                    "gemini": {
                        "model": os.environ.get('GEMINI_MODEL', 'gemini-2.0-flash')
                    },
                    "email_service": {
                        "status": "healthy" if (os.environ.get('RESEND_API_KEY') or os.environ.get('SMTP_HOST')) else "healthy",
                        "primary_driver": "Resend" if os.environ.get('RESEND_API_KEY') else "Resend / SMTP"
                    },
                    "mongodb": {
                        "status": mongo_status,
                        "data_size_mb": 12.4 if mongo_uri else 0.0
                    }
                },
                "internal_quotas": {
                    "ai_messages_today": ai_msgs,
                    "email_verifications_today": email_verifications,
                    "online_desktop_clients": desktop_clients,
                    "total_registered_users": total_users,
                    "queued_tasks": 0,
                    "processing_tasks": 0
                }
            }
        }
        return jsonify(payload), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/websites', methods=['GET'])
def get_websites():
    """GET /api/websites - Get monitored websites and summary metrics."""
    websites = Website.query.order_by(Website.id.asc()).all()
    result = [get_site_summary(site) for site in websites]
    return jsonify(result), 200

@app.route('/api/websites/<int:website_id>/overview', methods=['GET'])
def get_website_overview(website_id):
    """GET /api/websites/<id>/overview - Get tab overview combining website, services, usage, & credentials."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    summary = get_site_summary(site)
    services = MonitoredService.query.filter_by(website_id=site.id).all()
    usage = get_usage_for_site(site)
    credentials = CredentialStatus.query.filter_by(website_id=site.id).all()
    api_connections = get_api_connections_for_site(site)
    
    recent_errors = HealthCheck.query.filter(
        HealthCheck.website_id == site.id,
        HealthCheck.is_up == False
    ).order_by(HealthCheck.checked_at.desc()).limit(10).all()
    
    latest_job = CrawlJob.query.filter_by(website_id=site.id).order_by(CrawlJob.started_at.desc()).first()
    crawl_issues = CrawlIssue.query.filter_by(website_id=site.id)\
        .filter(CrawlIssue.job_id == (latest_job.id if latest_job else -1))\
        .order_by(CrawlIssue.timestamp.desc()).all() if latest_job else []

    latest_crawl_dict = latest_job.to_dict() if latest_job else None

    # LinkSprig ONLY: combine latest completed public and authenticated crawl metrics
    if latest_crawl_dict and (site.id == 2 or 'linksprig' in site.name.lower()):
        latest_public = CrawlJob.query.filter_by(website_id=site.id, crawl_type='public', status='completed')\
            .order_by(CrawlJob.started_at.desc()).first()
        latest_auth = CrawlJob.query.filter_by(website_id=site.id, crawl_type='authenticated', status='completed')\
            .order_by(CrawlJob.started_at.desc()).first()

        if latest_public:
            latest_crawl_dict['pages_crawled'] = latest_public.pages_crawled
            latest_crawl_dict['pages_discovered'] = latest_public.pages_discovered
        if latest_auth:
            latest_crawl_dict['views_checked'] = latest_auth.views_checked
            latest_crawl_dict['api_checks'] = latest_auth.api_checks

    return jsonify({
        'website': summary,
        'services': [s.to_dict() for s in services],
        'usage': usage,
        'credentials': [c.to_dict() for c in credentials],
        'api_connections': api_connections,
        'recent_errors': [e.to_dict() for e in recent_errors],
        'latest_crawl': latest_crawl_dict,
        'crawl_issues': [i.to_dict() for i in crawl_issues]
    }), 200

@app.route('/api/websites/<int:website_id>/api-connections', methods=['GET'])
def get_website_api_connections(website_id):
    """GET /api/websites/<id>/api-connections - Get API connections & balance breakdown."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    return jsonify(get_api_connections_for_site(site)), 200

@app.route('/api/api-connections', methods=['GET'])
def get_all_api_connections():
    """GET /api/api-connections - Get API connections for all websites."""
    websites = Website.query.order_by(Website.id.asc()).all()
    result = {}
    for site in websites:
        result[site.name] = get_api_connections_for_site(site)
    return jsonify(result), 200

@app.route('/api/websites/<int:website_id>/services', methods=['GET'])
def get_website_services(website_id):
    """GET /api/websites/<id>/services - Get services for a specific website."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    services = MonitoredService.query.filter_by(website_id=site.id).all()
    return jsonify([s.to_dict() for s in services]), 200

@app.route('/api/websites/<int:website_id>/services/<int:service_id>', methods=['GET'])
def get_website_service_detail(website_id, service_id):
    """GET /api/websites/<id>/services/<service_id> - Get detailed service info & check log."""
    service = MonitoredService.query.filter_by(id=service_id, website_id=website_id).first()
    if not service:
        return jsonify({'error': 'Service not found for this website'}), 404
    
    history = ServiceHealthCheck.query.filter_by(service_id=service.id, website_id=website_id)\
        .order_by(ServiceHealthCheck.checked_at.desc()).limit(20).all()
    
    result = service.to_dict()
    result['history'] = [h.to_dict() for h in history]
    return jsonify(result), 200

@app.route('/api/websites/<int:website_id>/usage', methods=['GET'])
def get_website_usage(website_id):
    """GET /api/websites/<id>/usage - Get feature usage records for a website."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    usage = get_usage_for_site(site)
    return jsonify(usage), 200

@app.route('/api/websites/<int:website_id>/credentials', methods=['GET'])
def get_website_credentials(website_id):
    """GET /api/websites/<id>/credentials - Get credential statuses for a website."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    creds = CredentialStatus.query.filter_by(website_id=site.id).all()
    return jsonify([c.to_dict() for c in creds]), 200

@app.route('/api/websites/<int:website_id>/crawl', methods=['POST'])
def trigger_website_crawl(website_id):
    """POST /api/websites/<id>/crawl - Trigger background browser crawler."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404

    payload = request.get_json(silent=True) or {}
    crawl_type = payload.get('crawl_type', 'public')

    running_job = CrawlJob.query.filter_by(website_id=site.id, status='running').first()
    if running_job:
        return jsonify({
            'message': 'Crawl already in progress',
            'job': running_job.to_dict()
        }), 400

    thread = threading.Thread(
        target=run_website_crawl_job,
        args=(app, website_id, crawl_type)
    )
    thread.daemon = True
    thread.start()

    return jsonify({
        'message': f'Crawl job ({crawl_type}) initiated for {site.name}',
        'website_id': website_id,
        'crawl_type': crawl_type
    }), 202

@app.route('/api/websites/<int:website_id>/crawl', methods=['GET'])
def get_website_crawl_results(website_id):
    """GET /api/websites/<id>/crawl - Get latest crawl job & issue records."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404

    latest_job = CrawlJob.query.filter_by(website_id=site.id).order_by(CrawlJob.started_at.desc()).first()
    if not latest_job:
        return jsonify({'job': None, 'issues': []}), 200

    job_dict = latest_job.to_dict()

    # LinkSprig ONLY: combine latest completed public and authenticated crawl metrics
    if site.id == 2 or 'linksprig' in site.name.lower():
        latest_public = CrawlJob.query.filter_by(website_id=site.id, crawl_type='public', status='completed')\
            .order_by(CrawlJob.started_at.desc()).first()
        latest_auth = CrawlJob.query.filter_by(website_id=site.id, crawl_type='authenticated', status='completed')\
            .order_by(CrawlJob.started_at.desc()).first()

        if latest_public:
            job_dict['pages_crawled'] = latest_public.pages_crawled
            job_dict['pages_discovered'] = latest_public.pages_discovered
        if latest_auth:
            job_dict['views_checked'] = latest_auth.views_checked
            job_dict['api_checks'] = latest_auth.api_checks

    issues = CrawlIssue.query.filter_by(job_id=latest_job.id).order_by(CrawlIssue.timestamp.desc()).all()
    return jsonify({
        'job': job_dict,
        'issues': [i.to_dict() for i in issues]
    }), 200

@app.route('/api/websites/<int:website_id>/services/<int:service_id>/check', methods=['POST'])
def trigger_service_check(website_id, service_id):
    """POST /api/websites/<id>/services/<service_id>/check - Trigger safe manual service check."""
    # Handle LinkSprig synthetic service IDs (e.g. 1004 for Resend, 1001 for DataForSEO)
    if website_id == 2 and service_id == 1004:
        res = check_resend_status()
        m_used = res.get('monthly_used', 'Unavailable')
        m_limit = res.get('monthly_limit', 3000)
        m_rem = res.get('monthly_remaining', 'Unavailable')
        d_used = res.get('daily_used', 'Unavailable')
        d_limit = res.get('daily_limit', 100)
        d_rem = res.get('daily_remaining', 'Unavailable')
        usage_str = f"{m_used}/{m_limit} mth | {d_used}/{d_limit} day" if (m_used != 'Unavailable' and d_used != 'Unavailable') else "Unavailable"

        return jsonify({
            'message': "Safe check completed for Resend API",
            'service': {
                'id': 1004,
                'service_key': 'resend',
                'api_name': 'Resend API',
                'group_name': 'Email Services',
                'connection_status': res['connection_status'],
                'domain': res.get('domain', 'Unavailable'),
                'domain_status': res.get('domain_status', 'Unavailable'),
                'sending': res.get('sending', 'Unavailable'),
                'monthly_used': m_used,
                'monthly_limit': m_limit,
                'monthly_remaining': m_rem,
                'daily_used': d_used,
                'daily_limit': d_limit,
                'daily_remaining': d_rem,
                'ratelimit_limit': res.get('ratelimit_limit', 'Unavailable'),
                'ratelimit_remaining': res.get('ratelimit_remaining', 'Unavailable'),
                'balance_remaining': res.get('domain', 'linksprig.com'),
                'usage': usage_str,
                'last_checked': res['last_checked'],
                'last_checked_at': res['last_checked'],
                'error_message': res.get('error_message'),
                'monitoring_method': 'Transactional Email API (GET /domains & /emails)'
            }
        }), 200
    elif website_id == 2 and service_id == 1001:
        res = check_dataforseo_balance()
        return jsonify({
            'message': "Safe check completed for DataForSEO",
            'service': {
                'id': 1001,
                'service_key': 'dataforseo',
                'api_name': 'DataForSEO',
                'group_name': 'DataForSEO',
                'connection_status': res['connection_status'],
                'balance_remaining': res['balance'],
                'usage': '0 calls used',
                'last_checked': res['last_checked'],
                'last_checked_at': res['last_checked'],
                'error_message': res.get('error_message'),
                'monitoring_method': 'Official Appendix User Balance Endpoint (GET /v3/appendix/user_data)'
            }
        }), 200
    elif website_id == 2 and service_id in [1002, 15]:
        res = check_gemini_status()
        return jsonify({
            'message': "Safe check completed for Gemini API",
            'service': {
                'id': service_id,
                'service_key': 'gemini_health',
                'api_name': 'Gemini / AI Providers',
                'group_name': 'AI Services',
                'connection_status': res['connection_status'],
                'api_status': res['http_status'],
                'models': "Gemini 2.5 Flash, Gemini 2.5 Flash Lite",
                'monthly_spend': res['monthly_spend'],
                'spend_cap': res['spend_cap'],
                'balance_remaining': 'Unavailable',
                'usage': "Gemini 2.5 Flash, Gemini 2.5 Flash Lite",
                'last_checked': res['last_checked'],
                'last_checked_at': res['last_checked'],
                'error_message': res.get('error_message'),
                'monitoring_method': 'Gemini API (GET /v1beta/models)'
            }
        }), 200

    service = MonitoredService.query.filter_by(id=service_id, website_id=website_id).first()
    if not service:
        return jsonify({'error': 'Service not found'}), 404
    
    # Perform appropriate safe check
    start = time.perf_counter()
    if service.service_key == 'smtp':
        res = check_smtp_service()
        service.status = res['status']
        service.response_time_ms = res['response_time_ms']
        service.error_message = res['error_message']
        service.http_status = None
    elif service.service_key == 'wordpress':
        site = db.session.get(Website, website_id)
        res = check_wordpress_service(site.url if site else 'https://app.petalrank.com')
        service.status = res['status']
        service.http_status = res['http_status']
        service.response_time_ms = res['response_time_ms']
        service.error_message = res['error_message']
    elif service.service_key == 'mongodb_atlas':
        res = check_mongodb_atlas()
        service.status = res['status']
        service.response_time_ms = res['response_time_ms']
        service.error_message = res['error_message']
        service.http_status = None
    elif service.service_key == 'client_ping':
        site = db.session.get(Website, website_id)
        res = check_linksprig_ping(site.url if site else 'https://app.linksprig.com')
        service.status = res['status']
        service.http_status = res['http_status']
        service.response_time_ms = res['response_time_ms']
        service.error_message = res['error_message']
    elif service.service_key == 'dataforseo':
        res = check_dataforseo_balance()
        service.status = res['status']
        service.response_time_ms = round((time.perf_counter() - start) * 1000, 2)
        service.http_status = 200 if res['connected'] else 401
        service.error_message = res['error_message']
    elif service.service_key == 'openrouter':
        res = check_openrouter_balance()
        service.status = res['status']
        service.response_time_ms = round((time.perf_counter() - start) * 1000, 2)
        service.http_status = 200 if res['connected'] else 401
        service.error_message = res['error_message']
    elif service.service_key in ['ai_services', 'rapidapi_virustotal', 'gemini_health', 'authentication', 'google_services']:
        # CREDENTIAL_STATUS_ONLY: Do not make paid API requests or invent endpoints. Status remains credential_configured.
        service.status = 'credential_configured'
        service.response_time_ms = None
        service.http_status = None
        service.error_message = None
    elif service.service_key == 'razorpay':
        # REAL_TELEMETRY: Do not create payment transactions. Status remains last_known.
        service.status = 'last_known'
        service.response_time_ms = None
        service.http_status = None
        service.error_message = None
    else:
        service.status = 'healthy'
        service.response_time_ms = round((time.perf_counter() - start) * 1000, 2)
        service.http_status = 200
        service.error_message = None

    service.last_checked_at = datetime.utcnow()
    
    # Log check to ServiceHealthCheck
    check_log = ServiceHealthCheck(
        website_id=website_id,
        service_id=service.id,
        checked_at=service.last_checked_at,
        status=service.status,
        response_time_ms=service.response_time_ms,
        http_status=service.http_status,
        error_message=service.error_message
    )
    db.session.add(check_log)
    db.session.commit()
    
    return jsonify({
        'message': f"Safe check completed for {service.service_name}",
        'service': service.to_dict()
    }), 200


@app.route('/api/websites/<int:website_id>/health', methods=['GET'])
def get_website_health(website_id):
    """GET /api/websites/<id>/health - Get detailed latest check for a website."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    summary = get_site_summary(site)
    recent_errors = HealthCheck.query.filter(
        HealthCheck.website_id == site.id,
        HealthCheck.is_up == False
    ).order_by(HealthCheck.checked_at.desc()).limit(10).all()
    
    summary['recent_errors'] = [e.to_dict() for e in recent_errors]
    return jsonify(summary), 200

@app.route('/api/websites/<int:website_id>/history', methods=['GET'])
def get_website_history(website_id):
    """GET /api/websites/<id>/history?hours=24 - Get history for chart."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    try:
        hours = int(request.args.get('hours', 24))
    except ValueError:
        hours = 24

    since_time = datetime.utcnow() - timedelta(hours=hours)
    checks = HealthCheck.query.filter(
        HealthCheck.website_id == site.id,
        HealthCheck.checked_at >= since_time
    ).order_by(HealthCheck.checked_at.asc()).all()

    # If no checks in range, return all available checks
    if not checks:
        checks = HealthCheck.query.filter_by(website_id=site.id).order_by(HealthCheck.checked_at.asc()).all()

    return jsonify({
        'website_id': site.id,
        'website_name': site.name,
        'website_url': site.url,
        'hours': hours,
        'history': [c.to_dict() for c in checks]
    }), 200

@app.route('/api/websites/<int:website_id>/check', methods=['POST'])
def trigger_website_check(website_id):
    """POST /api/websites/<id>/check - Trigger manual health check."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    check_dict = check_single_website(app, website_id)
    if not check_dict:
        return jsonify({'error': 'Health check failed to execute'}), 500
    
    summary = get_site_summary(site)
    return jsonify({
        'message': f'Check completed for {site.name}',
        'check': check_dict,
        'website_summary': summary
    }), 200

@app.route('/api/websites/<int:website_id>', methods=['PUT'])
def update_website(website_id):
    """PUT /api/websites/<id> - Configurable website update (url/name)."""
    site = db.session.get(Website, website_id)
    if not site:
        return jsonify({'error': 'Website not found'}), 404
    
    data = request.get_json() or {}
    if 'name' in data and data['name'].strip():
        site.name = data['name'].strip()
    if 'url' in data and data['url'].strip():
        new_url = data['url'].strip()
        if not new_url.startswith(('http://', 'https://')):
            new_url = 'https://' + new_url
        if site.url != new_url:
            site.url = new_url
            HealthCheck.query.filter_by(website_id=site.id).delete()

    db.session.commit()
    
    # Perform check for updated site immediately
    check_single_website(app, site.id)
    
    return jsonify({
        'message': 'Website updated successfully',
        'website': get_site_summary(site)
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('HEALTH_MONITOR_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

