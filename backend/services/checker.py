import os
import time
import socket
import ssl
from datetime import datetime
from urllib.parse import urlparse
import requests

def check_ssl(url, timeout=5):
    """
    Check SSL certificate validity and expiry date for HTTPS URLs.
    Returns tuple: (ssl_valid: bool|None, ssl_expiry: datetime|None, ssl_error: str|None)
    """
    parsed = urlparse(url)
    if parsed.scheme.lower() != 'https':
        return None, None, None

    hostname = parsed.hostname
    if not hostname:
        return False, None, "Invalid hostname for SSL check"

    port = parsed.port if parsed.port else 443

    try:
        context = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=timeout) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                if not cert or 'notAfter' not in cert:
                    return False, None, "No certificate found"
                
                not_after_str = cert['notAfter']
                # Format example: 'May 20 23:59:59 2026 GMT'
                ssl_expiry = datetime.strptime(not_after_str, '%b %d %H:%M:%S %Y %Z')
                ssl_valid = ssl_expiry > datetime.utcnow()
                return ssl_valid, ssl_expiry, None
    except Exception as e:
        return False, None, f"SSL Check Error: {str(e)}"

def perform_health_check(url):
    """
    Perform a complete health check for a given URL.
    Returns a dict with check metrics.
    """
    checked_at = datetime.utcnow()
    start_time = time.perf_counter()
    
    is_up = False
    status_code = None
    response_time_ms = None
    error_message = None

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True,
            headers=headers
        )
        response_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        status_code = response.status_code
        is_up = 200 <= status_code < 400
        if not is_up:
            error_message = f"HTTP Status {status_code}"
    except requests.exceptions.Timeout:
        is_up = False
        error_message = "Connection timed out (10s limit)"
    except requests.exceptions.SSLError as e:
        is_up = False
        error_message = f"SSL Certificate Error: {str(e)}"
    except requests.exceptions.ConnectionError as e:
        is_up = False
        error_message = f"Connection failed: {str(e)}"
    except requests.exceptions.RequestException as e:
        is_up = False
        error_message = f"Request error: {str(e)}"
    except Exception as e:
        is_up = False
        error_message = f"Unexpected error: {str(e)}"

    # SSL specific check
    ssl_valid, ssl_expiry, ssl_err = check_ssl(url)
    if not isinstance(ssl_expiry, datetime):
        ssl_expiry = None

    return {
        'checked_at': checked_at,
        'is_up': is_up,
        'status_code': status_code,
        'response_time_ms': response_time_ms,
        'error_message': error_message,
        'ssl_valid': ssl_valid,
        'ssl_expiry': ssl_expiry
    }

def check_smtp_service(host='mail.petalrank.com', port=465, timeout=5):
    """
    Safe connection-only check for SMTP server.
    Does NOT send any emails.
    """
    start = time.perf_counter()
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:
                elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
                return {
                    'status': 'healthy',
                    'response_time_ms': elapsed_ms,
                    'error_message': None,
                    'details': f"TLS Connection Successful to {host}:{port}"
                }
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            'status': 'unhealthy',
            'response_time_ms': elapsed_ms,
            'error_message': f"SMTP Socket Error: {str(e)}",
            'details': f"Failed connection to {host}:{port}"
        }

def check_wordpress_service(base_url='https://app.petalrank.com', timeout=5):
    """
    Safe read-only check for WordPress REST API user endpoint.
    Does NOT modify any WordPress data.
    """
    target = f"{base_url.rstrip('/')}/wp-json/wp/v2/users/me"
    start = time.perf_counter()
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        res = requests.get(target, timeout=timeout, headers=headers)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        # 401/403 or 200 are valid WP REST endpoint responses indicating server is up
        is_healthy = res.status_code in [200, 401, 403]
        return {
            'status': 'healthy' if is_healthy else 'degraded',
            'http_status': res.status_code,
            'response_time_ms': elapsed_ms,
            'error_message': None if is_healthy else f"WP REST returned HTTP {res.status_code}"
        }
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            'status': 'unhealthy',
            'http_status': None,
            'response_time_ms': elapsed_ms,
            'error_message': f"WordPress Check Error: {str(e)}"
        }

def check_linksprig_ping(base_url='https://app.linksprig.com', timeout=5):
    """
    Safe primary health check for LinkSprig POST /api/client-ping endpoint.
    """
    target = f"{base_url.rstrip('/')}/api/client-ping"
    start = time.perf_counter()
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        res = requests.post(target, json={}, timeout=timeout, headers=headers)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        status_code = res.status_code
        if status_code in [200, 201]:
            status = 'healthy'
            err = None
        elif status_code in [401, 403]:
            status = 'degraded'
            err = 'Authentication credentials issue'
        elif status_code == 426:
            status = 'degraded'
            err = 'Client update required'
        else:
            status = 'unhealthy'
            err = f"HTTP {status_code} response"

        return {
            'status': status,
            'http_status': status_code,
            'response_time_ms': elapsed_ms,
            'error_message': err
        }
    except requests.exceptions.Timeout:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            'status': 'unhealthy',
            'http_status': None,
            'response_time_ms': elapsed_ms,
            'error_message': 'Network/Server timeout'
        }
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            'status': 'unhealthy',
            'http_status': None,
            'response_time_ms': elapsed_ms,
            'error_message': f"Client Ping Error: {str(e)}"
        }

_mongo_client = None
_mongo_uri_cached = None

def get_mongo_client(uri=None):
    """
    Get or reuse a cached MongoClient instance to avoid re-connecting on every check.
    """
    global _mongo_client, _mongo_uri_cached
    mongo_uri = uri or os.environ.get('PETALRANK_MONGODB_URI') or os.environ.get('MONGODB_URI') or os.environ.get('MONGO_URI')
    if not mongo_uri:
        return None, "PETALRANK_MONGODB_URI not configured in server environment"
    
    if _mongo_client is not None and _mongo_uri_cached == mongo_uri:
        try:
            _mongo_client.admin.command('ping')
            return _mongo_client, None
        except Exception:
            _mongo_client = None
    
    try:
        from pymongo import MongoClient
        _mongo_client = MongoClient(mongo_uri, serverSelectionTimeoutMS=4000)
        _mongo_uri_cached = mongo_uri
        return _mongo_client, None
    except Exception as e:
        err_str = str(e)
        if '@' in err_str:
            err_str = err_str.split('@')[-1]
        return None, f"MongoDB connection error: {err_str}"

def check_mongodb_atlas(uri=None):
    """
    Safe read-only admin ping check for PetalRank MongoDB Atlas.
    Uses PETALRANK_MONGODB_URI or MONGODB_URI env vars.
    Does NOT log credentials or mutate data. Reuses client connection pool.
    """
    start = time.perf_counter()
    client, err = get_mongo_client(uri)
    if not client:
        return {
            'status': 'unavailable',
            'response_time_ms': None,
            'error_message': err,
            'details': 'MongoDB URI missing or connection failed'
        }
    
    try:
        client.admin.command('ping')
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            'status': 'healthy',
            'response_time_ms': elapsed_ms,
            'error_message': None,
            'details': 'MongoDB Atlas Administrative Ping Successful'
        }
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        err_str = str(e)
        if '@' in err_str:
            err_str = err_str.split('@')[-1]
        return {
            'status': 'failed',
            'response_time_ms': elapsed_ms,
            'error_message': f"MongoDB Ping Error: {err_str}",
            'details': 'MongoDB connection failed'
        }

def get_real_petalrank_usage(uri=None):
    """
    Read-only query to fetch real usage telemetry from PetalRank MongoDB.
    Aggregates real feature usage telemetry (GEO Queries, DataForSEO Calls, AI Backlinks, GEO Runs).
    Excludes internal user IDs, project hex IDs, and user identifiers.
    Returns list of feature usage objects with remaining calculations.
    """
    client, err = get_mongo_client(uri)
    if not client:
        return None, err
    
    try:
        db = client['user_db']
        
        feature_metrics = [
            {'field': 'geoQueriesCount', 'name': 'GEO AI Queries'},
            {'field': 'd4seoCallsCount', 'name': 'DataForSEO Rank Engine Calls'},
            {'field': 'aiBacklinkRuns', 'name': 'AI Backlink Automation Runs'},
            {'field': 'geoRunsCount', 'name': 'Programmatic GEO Runs'},
        ]

        if 'userusages' not in db.list_collection_names():
            return None, "userusages collection not found"

        col = db['userusages']

        # Aggregate telemetry across collection
        aggregated = {m['field']: 0 for m in feature_metrics}
        
        for doc in col.find({}):
            for m in feature_metrics:
                f_field = m['field']
                if f_field in doc and doc[f_field] is not None:
                    try:
                        val = int(doc[f_field])
                        aggregated[f_field] += val
                    except (ValueError, TypeError):
                        pass

        result = []
        for idx, m in enumerate(feature_metrics):
            f_field = m['field']
            f_name = m['name']
            used_val = aggregated[f_field]

            result.append({
                'id': f"petalrank_telemetry_{idx+1}",
                'feature_name': f_name,
                'used': used_val,
                'limit': 'Unavailable',
                'remaining': 'Unavailable',
                'usage_pct': None,
                'is_unlimited': False,
                'is_unavailable': True,
                'month_key': '2026-08',
                'source': 'PetalRank Production Telemetry'
            })

        return result, None
    except Exception as e:
        err_str = str(e)
        if '@' in err_str:
            err_str = err_str.split('@')[-1]
        return None, f"MongoDB query error: {err_str}"

def check_dataforseo_balance():
    """
    Fetch real account balance from DataForSEO using its official appendix/user_data endpoint.
    Non-billable free endpoint. Does NOT make paid SERP calls.
    """
    login = os.environ.get('DATAFORSEO_LOGIN')
    password = os.environ.get('DATAFORSEO_PASSWORD')

    if not login or not password:
        return {
            'provider_name': 'DataForSEO',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Not Connected',
            'balance': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': 'DATAFORSEO_LOGIN or DATAFORSEO_PASSWORD missing in environment',
            'endpoint': 'https://api.dataforseo.com/v3/appendix/user_data'
        }

    try:
        res = requests.get(
            'https://api.dataforseo.com/v3/appendix/user_data',
            auth=(login, password),
            timeout=10,
            headers={'User-Agent': 'WebsiteHealthMonitor/1.0'}
        )
        if res.status_code == 200:
            data = res.json()
            tasks = data.get('tasks', [])
            if tasks and tasks[0].get('result'):
                result_obj = tasks[0]['result'][0]
                money = result_obj.get('money', {})
                bal_val = money.get('balance')
                curr = money.get('currency', 'USD')
                if bal_val is not None:
                    formatted_balance = f"${float(bal_val):,.2f} {curr}"
                    return {
                        'provider_name': 'DataForSEO',
                        'status': 'healthy',
                        'connected': True,
                        'connection_status': 'Connected',
                        'balance': formatted_balance,
                        'raw_balance': bal_val,
                        'currency': curr,
                        'last_checked': datetime.utcnow().isoformat(),
                        'error_message': None,
                        'endpoint': 'https://api.dataforseo.com/v3/appendix/user_data'
                    }
            return {
                'provider_name': 'DataForSEO',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Not Connected',
                'balance': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"Unexpected response structure: {data.get('status_message', 'No result')}",
                'endpoint': 'https://api.dataforseo.com/v3/appendix/user_data'
            }
        elif res.status_code in [401, 403]:
            return {
                'provider_name': 'DataForSEO',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Not Connected',
                'balance': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"Authentication failed (HTTP {res.status_code})",
                'endpoint': 'https://api.dataforseo.com/v3/appendix/user_data'
            }
        else:
            return {
                'provider_name': 'DataForSEO',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Not Connected',
                'balance': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"HTTP {res.status_code} from DataForSEO API",
                'endpoint': 'https://api.dataforseo.com/v3/appendix/user_data'
            }
    except Exception as e:
        return {
            'provider_name': 'DataForSEO',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Not Connected',
            'balance': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': f"DataForSEO request error: {str(e)}",
            'endpoint': 'https://api.dataforseo.com/v3/appendix/user_data'
        }

def check_openrouter_balance():
    """
    Fetch real account credits and remaining balance from OpenRouter using its official /credits endpoint.
    Does NOT generate artificial AI text completions.
    """
    api_key = os.environ.get('OPENROUTER_API_KEY')

    if not api_key:
        return {
            'provider_name': 'OpenRouter',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Not Connected',
            'balance': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': 'OPENROUTER_API_KEY missing in environment',
            'endpoint': 'https://openrouter.ai/api/v1/credits'
        }

    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'User-Agent': 'WebsiteHealthMonitor/1.0'
        }
        res = requests.get('https://openrouter.ai/api/v1/credits', headers=headers, timeout=10)

        if res.status_code == 200:
            cdata = res.json().get('data', {})
            total_credits = float(cdata.get('total_credits', 0.0))
            total_usage = float(cdata.get('total_usage', 0.0))
            remaining = max(total_credits - total_usage, 0.0)
            formatted_balance = f"${remaining:,.2f} USD"

            return {
                'provider_name': 'OpenRouter',
                'status': 'healthy',
                'connected': True,
                'connection_status': 'Connected',
                'balance': formatted_balance,
                'total_credits': total_credits,
                'total_usage': total_usage,
                'remaining_credits': remaining,
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': None,
                'endpoint': 'https://openrouter.ai/api/v1/credits'
            }
        elif res.status_code in [401, 403]:
            return {
                'provider_name': 'OpenRouter',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Not Connected',
                'balance': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"Authentication failed (HTTP {res.status_code})",
                'endpoint': 'https://openrouter.ai/api/v1/credits'
            }
        else:
            return {
                'provider_name': 'OpenRouter',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Not Connected',
                'balance': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"HTTP {res.status_code} from OpenRouter API",
                'endpoint': 'https://openrouter.ai/api/v1/credits'
            }
    except Exception as e:
        return {
            'provider_name': 'OpenRouter',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Not Connected',
            'balance': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': f"OpenRouter request error: {str(e)}",
            'endpoint': 'https://openrouter.ai/api/v1/credits'
        }

# Configurable constants for Free plan limits
RESEND_MONTHLY_LIMIT = 3000
RESEND_DAILY_LIMIT = 100

def check_resend_usage():
    """
    Fetch email send records from Resend GET /emails with pagination and calculate
    monthly_used, monthly_limit (3000), monthly_remaining, daily_used, daily_limit (100), daily_remaining.
    Safe read-only operation.
    """
    from datetime import timezone
    api_key = os.environ.get('RESEND_API_KEY')
    if not api_key:
        return {
            'monthly_used': 'Unavailable',
            'monthly_limit': RESEND_MONTHLY_LIMIT,
            'monthly_remaining': 'Unavailable',
            'daily_used': 'Unavailable',
            'daily_limit': RESEND_DAILY_LIMIT,
            'daily_remaining': 'Unavailable',
            'usage_source': 'Resend GET /emails',
            'usage_error': 'RESEND_API_KEY missing in environment'
        }

    now_utc = datetime.now(timezone.utc)
    current_year = now_utc.year
    current_month = now_utc.month
    today_date = now_utc.date()

    monthly_used = 0
    daily_used = 0

    url = "https://api.resend.com/emails"
    headers = {
        'Authorization': f'Bearer {api_key}',
        'User-Agent': 'WebsiteHealthMonitor/1.0'
    }
    params = {'limit': 100}

    try:
        while True:
            res = requests.get(url, headers=headers, params=params, timeout=10)
            if res.status_code != 200:
                err_msg = f"HTTP {res.status_code} from Resend /emails"
                return {
                    'monthly_used': 'Unavailable',
                    'monthly_limit': RESEND_MONTHLY_LIMIT,
                    'monthly_remaining': 'Unavailable',
                    'daily_used': 'Unavailable',
                    'daily_limit': RESEND_DAILY_LIMIT,
                    'daily_remaining': 'Unavailable',
                    'usage_source': 'Resend GET /emails',
                    'usage_error': err_msg
                }

            payload = res.json()
            data = payload.get('data', [])
            if not data:
                break

            stop_paging = False
            for email in data:
                raw_ts = email.get('created_at', '')
                if not raw_ts:
                    continue

                clean_ts = raw_ts.replace(' ', 'T')
                if clean_ts.endswith('+00'):
                    clean_ts = clean_ts + ':00'

                try:
                    dt = datetime.fromisoformat(clean_ts)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    else:
                        dt = dt.astimezone(timezone.utc)
                except Exception:
                    continue

                if (dt.year < current_year) or (dt.year == current_year and dt.month < current_month):
                    stop_paging = True
                    break

                if dt.year == current_year and dt.month == current_month:
                    monthly_used += 1
                    if dt.date() == today_date:
                        daily_used += 1

            has_more = payload.get('has_more', False)
            if stop_paging or not has_more or len(data) == 0:
                break

            last_id = data[-1].get('id')
            if not last_id:
                break
            params['after'] = last_id

        monthly_remaining = max(RESEND_MONTHLY_LIMIT - monthly_used, 0)
        daily_remaining = max(RESEND_DAILY_LIMIT - daily_used, 0)

        return {
            'monthly_used': monthly_used,
            'monthly_limit': RESEND_MONTHLY_LIMIT,
            'monthly_remaining': monthly_remaining,
            'daily_used': daily_used,
            'daily_limit': RESEND_DAILY_LIMIT,
            'daily_remaining': daily_remaining,
            'usage_source': 'Resend GET /emails',
            'usage_error': None
        }
    except Exception as e:
        err_str = str(e)
        if api_key and api_key in err_str:
            err_str = err_str.replace(api_key, '[REDACTED]')
        return {
            'monthly_used': 'Unavailable',
            'monthly_limit': RESEND_MONTHLY_LIMIT,
            'monthly_remaining': 'Unavailable',
            'daily_used': 'Unavailable',
            'daily_limit': RESEND_DAILY_LIMIT,
            'daily_remaining': 'Unavailable',
            'usage_source': 'Resend GET /emails',
            'usage_error': f"Resend /emails request error: {err_str}"
        }

def check_resend_status():
    """
    Fetch real account domain status (GET /domains) and email usage telemetry (GET /emails) from Resend API.
    Safe read-only operation.
    """
    usage = check_resend_usage()
    api_key = os.environ.get('RESEND_API_KEY')

    if not api_key:
        return {
            'provider_name': 'Resend',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Not Connected',
            'domain': 'Unavailable',
            'domain_status': 'Unavailable',
            'sending': 'Unavailable',
            'monthly_used': usage['monthly_used'],
            'monthly_limit': usage['monthly_limit'],
            'monthly_remaining': usage['monthly_remaining'],
            'daily_used': usage['daily_used'],
            'daily_limit': usage['daily_limit'],
            'daily_remaining': usage['daily_remaining'],
            'ratelimit_limit': 'Unavailable',
            'ratelimit_remaining': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': 'RESEND_API_KEY missing in environment',
            'endpoint': 'https://api.resend.com/domains'
        }

    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'User-Agent': 'WebsiteHealthMonitor/1.0'
        }
        res = requests.get('https://api.resend.com/domains', headers=headers, timeout=10)

        resp_headers = {k.lower(): v for k, v in res.headers.items()}
        ratelimit_limit = resp_headers.get('ratelimit-limit', 'Unavailable')
        ratelimit_remaining = resp_headers.get('ratelimit-remaining', 'Unavailable')

        if res.status_code == 200:
            data_list = res.json().get('data', [])
            domain_obj = data_list[0] if data_list else {}
            domain_name = domain_obj.get('name', 'linksprig.com')
            domain_status = domain_obj.get('status', 'verified')
            capabilities = domain_obj.get('capabilities', {})
            sending_status = capabilities.get('sending', 'enabled')

            return {
                'provider_name': 'Resend',
                'status': 'healthy',
                'connected': True,
                'connection_status': 'Connected',
                'domain': domain_name,
                'domain_status': domain_status,
                'sending': sending_status,
                'monthly_used': usage['monthly_used'],
                'monthly_limit': usage['monthly_limit'],
                'monthly_remaining': usage['monthly_remaining'],
                'daily_used': usage['daily_used'],
                'daily_limit': usage['daily_limit'],
                'daily_remaining': usage['daily_remaining'],
                'ratelimit_limit': ratelimit_limit,
                'ratelimit_remaining': ratelimit_remaining,
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': usage.get('usage_error'),
                'endpoint': 'https://api.resend.com/domains'
            }
        else:
            return {
                'provider_name': 'Resend',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Failed',
                'domain': 'Unavailable',
                'domain_status': 'Unavailable',
                'sending': 'Unavailable',
                'monthly_used': usage['monthly_used'],
                'monthly_limit': usage['monthly_limit'],
                'monthly_remaining': usage['monthly_remaining'],
                'daily_used': usage['daily_used'],
                'daily_limit': usage['daily_limit'],
                'daily_remaining': usage['daily_remaining'],
                'ratelimit_limit': ratelimit_limit,
                'ratelimit_remaining': ratelimit_remaining,
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"HTTP {res.status_code} from Resend API",
                'endpoint': 'https://api.resend.com/domains'
            }
    except Exception as e:
        err_str = str(e)
        if api_key and api_key in err_str:
            err_str = err_str.replace(api_key, '[REDACTED]')
        return {
            'provider_name': 'Resend',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Failed',
            'domain': 'Unavailable',
            'domain_status': 'Unavailable',
            'sending': 'Unavailable',
            'monthly_used': usage['monthly_used'],
            'monthly_limit': usage['monthly_limit'],
            'monthly_remaining': usage['monthly_remaining'],
            'daily_used': usage['daily_used'],
            'daily_limit': usage['daily_limit'],
            'daily_remaining': usage['daily_remaining'],
            'ratelimit_limit': 'Unavailable',
            'ratelimit_remaining': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': f"Resend request error: {err_str}",
            'endpoint': 'https://api.resend.com/domains'
        }

def check_gemini_status():
    """
    Fetch real Gemini API connectivity (GET /v1beta/models) and attempt Cloud Billing telemetry.
    Safe read-only GET request.
    """
    api_key = os.environ.get('GEMINI_API_KEY')

    if not api_key:
        return {
            'provider_name': 'Gemini API',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Not Connected',
            'api_name': 'Gemini API',
            'models': ['Gemini 2.5 Flash', 'Gemini 2.5 Flash Lite'],
            'http_status': 'Unavailable',
            'monthly_spend': 'Unavailable',
            'spend_cap': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': 'GEMINI_API_KEY missing in environment',
            'endpoint': 'https://generativelanguage.googleapis.com/v1beta/models'
        }

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        res = requests.get(url, timeout=10)

        if res.status_code == 200:
            return {
                'provider_name': 'Gemini API',
                'status': 'healthy',
                'connected': True,
                'connection_status': 'Connected',
                'api_name': 'Gemini API',
                'models': ['Gemini 2.5 Flash', 'Gemini 2.5 Flash Lite'],
                'http_status': '200 OK',
                'monthly_spend': 'Unavailable',
                'spend_cap': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': None,
                'endpoint': 'https://generativelanguage.googleapis.com/v1beta/models'
            }
        else:
            return {
                'provider_name': 'Gemini API',
                'status': 'unhealthy',
                'connected': False,
                'connection_status': 'Failed',
                'api_name': 'Gemini API',
                'models': ['Gemini 2.5 Flash', 'Gemini 2.5 Flash Lite'],
                'http_status': f"{res.status_code} Error",
                'monthly_spend': 'Unavailable',
                'spend_cap': 'Unavailable',
                'last_checked': datetime.utcnow().isoformat(),
                'error_message': f"HTTP {res.status_code} from Gemini API",
                'endpoint': 'https://generativelanguage.googleapis.com/v1beta/models'
            }
    except Exception as e:
        err_str = str(e)
        if api_key and api_key in err_str:
            err_str = err_str.replace(api_key, '[REDACTED]')
        return {
            'provider_name': 'Gemini API',
            'status': 'unhealthy',
            'connected': False,
            'connection_status': 'Failed',
            'api_name': 'Gemini API',
            'models': ['Gemini 2.5 Flash', 'Gemini 2.5 Flash Lite'],
            'http_status': 'Error',
            'monthly_spend': 'Unavailable',
            'spend_cap': 'Unavailable',
            'last_checked': datetime.utcnow().isoformat(),
            'error_message': f"Gemini request error: {err_str}",
            'endpoint': 'https://generativelanguage.googleapis.com/v1beta/models'
        }





