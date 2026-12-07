from datetime import datetime
# pyrefly: ignore [missing-import]
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Website(db.Model):
    __tablename__ = 'websites'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    checks = db.relationship('HealthCheck', backref='website', lazy=True, cascade='all, delete-orphan')
    services = db.relationship('MonitoredService', backref='website', lazy=True, cascade='all, delete-orphan')
    usage_records = db.relationship('ServiceUsage', backref='website', lazy=True, cascade='all, delete-orphan')
    credentials = db.relationship('CredentialStatus', backref='website', lazy=True, cascade='all, delete-orphan')
    crawl_jobs = db.relationship('CrawlJob', backref='website', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'url': self.url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class CrawlJob(db.Model):
    __tablename__ = 'crawl_jobs'
    
    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    crawl_type = db.Column(db.String(20), default='public') # 'public' or 'authenticated'
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    pages_crawled = db.Column(db.Integer, default=0)
    pages_discovered = db.Column(db.Integer, default=0)
    views_checked = db.Column(db.Integer, default=0)
    api_checks = db.Column(db.Integer, default=0)  # backend API endpoints verified
    issues_count = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text, nullable=True)

    issues = db.relationship('CrawlIssue', backref='crawl_job', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'website_id': self.website_id,
            'status': self.status,
            'crawl_type': self.crawl_type or 'public',
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'pages_crawled': self.pages_crawled,
            'pages_discovered': self.pages_discovered,
            'views_checked': self.views_checked,
            'api_checks': self.api_checks or 0,
            'issues_count': self.issues_count,
            'error_message': self.error_message
        }

from urllib.parse import urlparse

KNOWN_THIRD_PARTY_DOMAINS = [
    'clarity.ms', 'bing.com', 'google-analytics.com', 'googletagmanager.com',
    'doubleclick.net', 'razorpay.com', 'google.com', 'gstatic.com',
    'facebook.net', 'hotjar.com', 'intercom.io', 'fontawesome.com',
    'stats.g.doubleclick.net', 'analytics.google.com', 'c.clarity.ms'
]

def classify_issue_event(issue_type, url, page_url, error_message, status_code, target_url=None):
    url_str = str(url or '').lower()
    page_url_str = str(page_url or '').lower()
    err_str = str(error_message or '').lower()
    
    url_domain = urlparse(url_str).netloc.lower()
    target_domain = urlparse(target_url or page_url_str).netloc.lower()

    is_third_party_domain = any(tp in url_domain for tp in KNOWN_THIRD_PARTY_DOMAINS)
    if not is_third_party_domain and url_domain and target_domain:
        if not (url_domain == target_domain or url_domain.endswith('.' + target_domain) or target_domain.endswith('.' + url_domain)):
            is_third_party_domain = True

    is_aborted = 'err_aborted' in err_str or 'aborted' in err_str

    if is_third_party_domain:
        if is_aborted:
            return 'aborted_expected'
        return 'third_party'

    if is_aborted:
        return 'aborted_expected'

    if issue_type == 'console_error':
        return 'genuine_console'
    elif issue_type == 'page_error':
        return 'genuine_runtime'
    elif issue_type == 'api_error' or ('/api/' in url_str and status_code and status_code >= 400):
        return 'genuine_api'
    elif issue_type == 'auth_required':
        return 'genuine_auth'
    elif issue_type in ['failed_resource', 'failed_request', 'broken_link']:
        return 'genuine_resource'

    return 'other'

class CrawlIssue(db.Model):
    __tablename__ = 'crawl_issues'
    
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('crawl_jobs.id'), nullable=False)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    issue_type = db.Column(db.String(50), nullable=False)
    # Classifications: 'console_error', 'page_error', 'failed_request', 'api_error', 'broken_link', 'failed_resource', 'auth_required'
    url = db.Column(db.Text, nullable=False)
    page_url = db.Column(db.Text, nullable=False)
    view_name = db.Column(db.String(100), nullable=True)
    status_code = db.Column(db.Integer, nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, target_url=None):
        cat = classify_issue_event(self.issue_type, self.url, self.page_url, self.error_message, self.status_code, target_url)
        return {
            'id': self.id,
            'job_id': self.job_id,
            'website_id': self.website_id,
            'issue_type': self.issue_type,
            'category': cat,
            'is_genuine': cat.startswith('genuine_'),
            'url': self.url,
            'page_url': self.page_url,
            'view_name': self.view_name,
            'status_code': self.status_code,
            'error_message': self.error_message,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


class HealthCheck(db.Model):
    __tablename__ = 'health_checks'
    
    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    checked_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    is_up = db.Column(db.Boolean, nullable=False)
    status_code = db.Column(db.Integer, nullable=True)
    response_time_ms = db.Column(db.Float, nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    ssl_valid = db.Column(db.Boolean, nullable=True)
    ssl_expiry = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'website_id': self.website_id,
            'checked_at': self.checked_at.isoformat() if self.checked_at else None,
            'is_up': self.is_up,
            'status_code': self.status_code,
            'response_time_ms': self.response_time_ms,
            'error_message': self.error_message,
            'ssl_valid': self.ssl_valid,
            'ssl_expiry': self.ssl_expiry.isoformat() if self.ssl_expiry else None
        }

class MonitoredService(db.Model):
    __tablename__ = 'monitored_services'
    
    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    service_key = db.Column(db.String(50), nullable=False)
    service_name = db.Column(db.String(100), nullable=False)
    group_name = db.Column(db.String(50), nullable=False)
    monitoring_method = db.Column(db.String(100), nullable=False)
    last_checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='healthy')
    response_time_ms = db.Column(db.Float, nullable=True)
    http_status = db.Column(db.Integer, nullable=True)
    auth_status = db.Column(db.String(50), default='Valid')
    credential_status = db.Column(db.String(50), default='Configured')
    error_message = db.Column(db.Text, nullable=True)
    token_expiry = db.Column(db.DateTime, nullable=True)

    checks = db.relationship('ServiceHealthCheck', backref='service', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'website_id': self.website_id,
            'service_key': self.service_key,
            'service_name': self.service_name,
            'group_name': self.group_name,
            'monitoring_method': self.monitoring_method,
            'last_checked_at': self.last_checked_at.isoformat() if self.last_checked_at else None,
            'status': self.status,
            'response_time_ms': self.response_time_ms,
            'http_status': self.http_status,
            'auth_status': self.auth_status,
            'credential_status': self.credential_status,
            'error_message': self.error_message,
            'token_expiry': self.token_expiry.isoformat() if self.token_expiry else None
        }

class ServiceHealthCheck(db.Model):
    __tablename__ = 'service_health_checks'
    
    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('monitored_services.id'), nullable=False)
    checked_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    status = db.Column(db.String(20), nullable=False)
    response_time_ms = db.Column(db.Float, nullable=True)
    http_status = db.Column(db.Integer, nullable=True)
    error_message = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'website_id': self.website_id,
            'service_id': self.service_id,
            'checked_at': self.checked_at.isoformat() if self.checked_at else None,
            'status': self.status,
            'response_time_ms': self.response_time_ms,
            'http_status': self.http_status,
            'error_message': self.error_message
        }

class ServiceUsage(db.Model):
    __tablename__ = 'service_usage'
    
    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    feature_name = db.Column(db.String(100), nullable=False)
    used = db.Column(db.Integer, default=0)
    limit_val = db.Column(db.Integer, nullable=True)
    is_unlimited = db.Column(db.Boolean, default=False)
    is_unavailable = db.Column(db.Boolean, default=False)
    month_key = db.Column(db.String(20), nullable=True)

    def to_dict(self):
        remaining = None
        usage_pct = None
        if self.is_unavailable:
            display_remaining = 'Unavailable'
            display_limit = 'Unavailable'
        elif self.is_unlimited:
            display_remaining = 'Unlimited'
            display_limit = 'Unlimited'
        else:
            limit = self.limit_val or 0
            remaining = max(limit - self.used, 0)
            display_remaining = remaining
            display_limit = limit
            usage_pct = round((self.used / limit) * 100, 1) if limit > 0 else 0.0

        return {
            'id': self.id,
            'website_id': self.website_id,
            'feature_name': self.feature_name,
            'used': self.used,
            'limit': display_limit,
            'remaining': display_remaining,
            'usage_pct': usage_pct,
            'is_unlimited': self.is_unlimited,
            'is_unavailable': self.is_unavailable,
            'month_key': self.month_key,
            'source': 'PetalRank Production Telemetry' if self.website_id == 1 else 'LinkSprig Production Telemetry'
        }

class CredentialStatus(db.Model):
    __tablename__ = 'credential_status'
    
    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey('websites.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    details = db.Column(db.String(255), nullable=True)
    last_validated = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'website_id': self.website_id,
            'name': self.name,
            'status': self.status,
            'details': self.details,
            'last_validated': self.last_validated.isoformat() if self.last_validated else None
        }

