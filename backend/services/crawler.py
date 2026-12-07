import os
import re
import time
import requests as _requests
from datetime import datetime
from urllib.parse import urlparse, urljoin
from playwright.sync_api import sync_playwright

# ──────────────────────────────────────────────────────────────────
# Approved LinkSprig monitoring scope (12 targets total)
# ──────────────────────────────────────────────────────────────────
LINKSPRIG_PUBLIC_ROUTES = [
    {'route': '/',                'label': '/ (Home)'},
    {'route': '/login',           'label': '/login'},
    {'route': '/register',        'label': '/register'},
    {'route': '/pricing',         'label': '/pricing'},
    {'route': '/forgot-password', 'label': '/forgot-password'},
    {'route': '/terms',           'label': '/terms'},
]

LINKSPRIG_AUTH_ROUTES = [
    {'route': '/dashboard',       'label': 'Dashboard'},
    {'route': '/keyword_search',  'label': 'Keyword Search'},
    {'route': '/outreach',        'label': 'Outreach'},
    {'route': '/ai_inbox',        'label': 'AI Inbox'},
    {'route': '/settings',        'label': 'Settings'},
]

LINKSPRIG_API_HEALTH_ENDPOINTS = [
    {'path': '/api/admin/health/api-credits', 'label': 'Backend API Health'},
]

# PetalRank Original Auth Views (Preserved Byte-for-Byte for Website ID 1)
PETALRANK_AUTH_VIEWS = [
    {'view_name': 'dashboard/organic', 'route': '/dashboard'},
    {'view_name': 'google', 'route': '/dashboard'},
    {'view_name': 'ai-visibility', 'route': '/dashboard'},
    {'view_name': 'top-keywords', 'route': '/dashboard'},
    {'view_name': 'rank-tracker', 'route': '/dashboard'},
    {'view_name': 'geo-analytics', 'route': '/dashboard'},
    {'view_name': 'geo-recommendation', 'route': '/dashboard'},
    {'view_name': 'site-audit', 'route': '/dashboard'},
    {'view_name': 'website-analytics', 'route': '/dashboard'},
    {'view_name': 'onpage', 'route': '/dashboard'},
    {'view_name': 'offpage', 'route': '/dashboard'},
    {'view_name': 'technical', 'route': '/dashboard'},
    {'view_name': 'competitor', 'route': '/dashboard'},
    {'view_name': 'wordpress', 'route': '/dashboard'},
    {'view_name': 'consulting', 'route': '/dashboard'},
    {'view_name': '/onpage-content-writer', 'route': '/onpage-content-writer'},
    {'view_name': '/content-optimizer', 'route': '/content-optimizer'},
    {'view_name': '/adaptive-bot', 'route': '/adaptive-bot'}
]
# ──────────────────────────────────────────────────────────────────

def sanitize_str(text):
    if not text:
        return ""
    s = str(text)
    s = re.sub(r'(bearer\s+|token=)[a-zA-Z0-9_\-\.]+', r'\1***MASKED***', s, flags=re.IGNORECASE)
    s = re.sub(r'(password=)[^&]+', r'\1***MASKED***', s, flags=re.IGNORECASE)
    return s[:1000]


def run_website_crawl_job(app, website_id, crawl_type='public', max_pages=500):
    """
    Background crawler task using Playwright Chromium.
    Fully isolated:
      - website_id 1 (PetalRank): Preserves PetalRank's original 18-view & BFS logic with PETALRANK_STORAGE_STATE_PATH.
      - website_id 2 (LinkSprig): Executes LinkSprig's 12-target scope (6 Public + 5 App Views + 1 API) with LINKSPRIG_STORAGE_STATE_PATH.
    Captures console errors, page runtime errors, API failures, broken links, failed resources.
    Issue classification (genuine / third_party / aborted_expected) is preserved unchanged.
    """
    from models import db, Website, CrawlJob, CrawlIssue

    with app.app_context():
        site = db.session.get(Website, website_id)
        if not site:
            return

        is_petalrank = (website_id == 1 or 'petalrank' in site.name.lower())

        job = CrawlJob(
            website_id=website_id,
            status='running',
            crawl_type=crawl_type,
            started_at=datetime.utcnow(),
            pages_crawled=0,
            pages_discovered=0,
            views_checked=0,
            api_checks=0,
            issues_count=0
        )
        db.session.add(job)
        db.session.commit()
        job_id = job.id

        target_url = site.url.strip().rstrip('/')
        parsed_target = urlparse(target_url)
        target_netloc = parsed_target.netloc.lower()

        # Dedicated Storage State per platform
        storage_state_path = None
        if crawl_type == 'authenticated':
            if is_petalrank:
                storage_state_path = os.getenv('PETALRANK_STORAGE_STATE_PATH', 'petalrank-storage-state.json')
            else:
                storage_state_path = os.getenv('LINKSPRIG_STORAGE_STATE_PATH', 'linksprig-storage-state.json')

            if not storage_state_path or not os.path.exists(storage_state_path):
                job.status = 'not_configured'
                job.completed_at = datetime.utcnow()
                job.error_message = f"Authenticated monitoring session not configured ({'PetalRank' if is_petalrank else 'LinkSprig'})"
                db.session.commit()
                return

        visited_urls = set()
        captured_issues = []

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)

                ctx_kwargs = {
                    'user_agent': 'HealthMonitorWebCrawler/1.0',
                    'ignore_https_errors': True
                }
                if is_petalrank:
                    ctx_kwargs['user_agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

                if crawl_type == 'authenticated' and storage_state_path and os.path.exists(storage_state_path):
                    ctx_kwargs['storage_state'] = storage_state_path

                context = browser.new_context(**ctx_kwargs)
                page = context.new_page()
                page.set_default_timeout(15000)

                current_page_url = {"url": target_url, "view_name": None}

                is_initializing = [False]

                # ── Event Listeners (unchanged) ──────────────────────────────
                def handle_console(msg):
                    if is_initializing[0]:
                        return
                    if msg.type == 'error':
                        captured_issues.append({
                            'job_id': job_id,
                            'website_id': website_id,
                            'issue_type': 'console_error',
                            'url': sanitize_str(current_page_url['url']),
                            'page_url': sanitize_str(current_page_url['url']),
                            'view_name': current_page_url['view_name'],
                            'status_code': None,
                            'error_message': sanitize_str(msg.text),
                            'timestamp': datetime.utcnow()
                        })

                def handle_page_error(exc):
                    if is_initializing[0]:
                        return
                    captured_issues.append({
                        'job_id': job_id,
                        'website_id': website_id,
                        'issue_type': 'page_error',
                        'url': sanitize_str(current_page_url['url']),
                        'page_url': sanitize_str(current_page_url['url']),
                        'view_name': current_page_url['view_name'],
                        'status_code': None,
                        'error_message': sanitize_str(str(exc)),
                        'timestamp': datetime.utcnow()
                    })

                def handle_request_failed(req):
                    if is_initializing[0]:
                        return
                    err_text = req.failure or "Request Failed"
                    captured_issues.append({
                        'job_id': job_id,
                        'website_id': website_id,
                        'issue_type': 'failed_request',
                        'url': sanitize_str(req.url),
                        'page_url': sanitize_str(current_page_url['url']),
                        'view_name': current_page_url['view_name'],
                        'status_code': None,
                        'error_message': sanitize_str(str(err_text)),
                        'timestamp': datetime.utcnow()
                    })

                def handle_response(resp):
                    if is_initializing[0]:
                        return
                    if resp.status in [401, 403]:
                        # Do not classify expected unauthenticated 401/403 responses as genuine issues in Public Crawl
                        if crawl_type == 'authenticated':
                            req_url = resp.url
                            if req_url not in [i['url'] for i in captured_issues if i['issue_type'] == 'auth_required']:
                                captured_issues.append({
                                    'job_id': job_id,
                                    'website_id': website_id,
                                    'issue_type': 'auth_required',
                                    'url': sanitize_str(req_url),
                                    'page_url': sanitize_str(current_page_url['url']),
                                    'view_name': current_page_url['view_name'],
                                    'status_code': resp.status,
                                    'error_message': f"Authentication Required (HTTP {resp.status})",
                                    'timestamp': datetime.utcnow()
                                })
                    elif resp.status >= 400:
                        req = resp.request
                        res_type = req.resource_type.lower()
                        req_url = resp.url
                        if res_type in ['fetch', 'xhr'] or '/api/' in req_url.lower():
                            classification = 'api_error'
                        elif res_type in ['stylesheet', 'script', 'image', 'font', 'media']:
                            classification = 'failed_resource'
                        elif res_type == 'document':
                            classification = 'broken_link'
                        else:
                            classification = 'failed_resource'
                        captured_issues.append({
                            'job_id': job_id,
                            'website_id': website_id,
                            'issue_type': classification,
                            'url': sanitize_str(req_url),
                            'page_url': sanitize_str(current_page_url['url']),
                            'view_name': current_page_url['view_name'],
                            'status_code': resp.status,
                            'error_message': sanitize_str(f"HTTP {resp.status} {resp.status_text}"),
                            'timestamp': datetime.utcnow()
                        })

                page.on("console", handle_console)
                page.on("pageerror", handle_page_error)
                page.on("requestfailed", handle_request_failed)
                page.on("response", handle_response)

                # ────────────────────────────────────────────────────────────
                # CRAWL BRANCHING: PetalRank (ID 1) vs LinkSprig (ID 2)
                # ────────────────────────────────────────────────────────────
                if is_petalrank:
                    # ── PETALRANK ORIGINAL LOGIC (Byte-for-byte preserved) ──
                    if crawl_type == 'authenticated':
                        for item in PETALRANK_AUTH_VIEWS:
                            v_name = item['view_name']
                            v_route = item['route']
                            full_v_url = urljoin(target_url, v_route)
                            current_page_url['url'] = full_v_url
                            current_page_url['view_name'] = v_name
                            try:
                                page.goto(full_v_url, wait_until='domcontentloaded', timeout=12000)
                                page.wait_for_timeout(800)
                                visited_urls.add(f"{full_v_url}#{v_name}")
                            except Exception as e:
                                captured_issues.append({
                                    'job_id': job_id,
                                    'website_id': website_id,
                                    'issue_type': 'broken_link',
                                    'url': sanitize_str(full_v_url),
                                    'page_url': sanitize_str(full_v_url),
                                    'view_name': v_name,
                                    'status_code': None,
                                    'error_message': sanitize_str(f"View navigation error: {str(e)}"),
                                    'timestamp': datetime.utcnow()
                                })
                        job.views_checked = len(PETALRANK_AUTH_VIEWS)
                        job.pages_crawled = len(visited_urls)
                    else:
                        # PetalRank BFS Public Crawl
                        queue = [target_url]
                        discovered = {target_url}
                        while queue and len(visited_urls) < max_pages:
                            url = queue.pop(0)
                            parsed = urlparse(url)
                            clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                            if parsed.query:
                                clean_url += f"?{parsed.query}"
                            if clean_url in visited_urls or parsed.netloc.lower() != target_netloc:
                                continue
                            visited_urls.add(clean_url)
                            current_page_url['url'] = clean_url
                            current_page_url['view_name'] = None
                            try:
                                page.goto(clean_url, wait_until='domcontentloaded', timeout=12000)
                                page.wait_for_timeout(1000)
                                links_loc = page.locator('a[href]')
                                for i in range(links_loc.count()):
                                    h = links_loc.nth(i).get_attribute('href')
                                    if h and not h.startswith(('javascript:', 'mailto:', 'tel:')):
                                        full_u = urljoin(clean_url, h)
                                        if urlparse(full_u).netloc.lower() == target_netloc:
                                            discovered.add(full_u)
                                            if full_u not in visited_urls and full_u not in queue:
                                                queue.append(full_u)
                            except Exception as e:
                                captured_issues.append({
                                    'job_id': job_id,
                                    'website_id': website_id,
                                    'issue_type': 'broken_link',
                                    'url': sanitize_str(clean_url),
                                    'page_url': sanitize_str(clean_url),
                                    'view_name': None,
                                    'status_code': None,
                                    'error_message': sanitize_str(f"Page navigation error: {str(e)}"),
                                    'timestamp': datetime.utcnow()
                                })
                        job.pages_crawled = len(visited_urls)
                        job.pages_discovered = len(discovered)
                else:
                    # ── LINKSPRIG SPECIFIC 12-TARGET SCOPE LOGIC ────────────
                    if crawl_type == 'public':
                        public_routes = LINKSPRIG_PUBLIC_ROUTES
                        pages_ok = 0

                        for item in public_routes:
                            route = item['route']
                            label = item.get('label', route)
                            full_url = target_url + route
                            current_page_url['url'] = full_url
                            current_page_url['view_name'] = label

                            try:
                                response = page.goto(full_url, wait_until='domcontentloaded', timeout=15000)
                                page.wait_for_timeout(800)
                                visited_urls.add(full_url)
                                pages_ok += 1
                            except Exception as e:
                                visited_urls.add(full_url)
                                captured_issues.append({
                                    'job_id': job_id,
                                    'website_id': website_id,
                                    'issue_type': 'broken_link',
                                    'url': sanitize_str(full_url),
                                    'page_url': sanitize_str(full_url),
                                    'view_name': label,
                                    'status_code': None,
                                    'error_message': sanitize_str(f"Page navigation error: {str(e)}"),
                                    'timestamp': datetime.utcnow()
                                })

                        job.pages_crawled = pages_ok
                        job.pages_discovered = len(public_routes)

                    else:
                        # LinkSprig Authenticated App Monitor (5 routes + 1 API)
                        # Phase 1: Initialize LinkSprig Session & Wait for App Readiness
                        is_initializing[0] = True
                        try:
                            page.goto(target_url + '/login', wait_until='domcontentloaded', timeout=15000)
                            page.wait_for_timeout(1000)
                        except Exception:
                            pass
                        is_initializing[0] = False

                        # Phase 2: Crawl 5 Authenticated Protected App Views
                        auth_routes = LINKSPRIG_AUTH_ROUTES
                        views_ok = 0

                        for item in auth_routes:
                            v_route = item['route']
                            v_name = item.get('label', v_route)
                            full_v_url = target_url + v_route
                            current_page_url['url'] = full_v_url
                            current_page_url['view_name'] = v_name

                            try:
                                resp = page.goto(full_v_url, wait_until='domcontentloaded', timeout=15000)
                                page.wait_for_timeout(800)
                                visited_urls.add(f"{full_v_url}#{v_name}")
                                views_ok += 1
                            except Exception as e:
                                captured_issues.append({
                                    'job_id': job_id,
                                    'website_id': website_id,
                                    'issue_type': 'broken_link',
                                    'url': sanitize_str(full_v_url),
                                    'page_url': sanitize_str(full_v_url),
                                    'view_name': v_name,
                                    'status_code': None,
                                    'error_message': sanitize_str(f"View navigation error: {str(e)}"),
                                    'timestamp': datetime.utcnow()
                                })

                        job.views_checked = views_ok

                        # LinkSprig Backend API Health Check
                        api_ok = 0
                        backend_api_base = os.getenv('VITE_API_BASE_URL') or os.getenv('BACKEND_API_URL') or 'http://127.0.0.1:5000'
                        for ep in LINKSPRIG_API_HEALTH_ENDPOINTS:
                            ep_urls = [
                                target_url + ep['path'],
                                backend_api_base.rstrip('/') + ep['path'],
                                'http://127.0.0.1:5000' + ep['path']
                            ]
                            ep_label = ep.get('label', ep['path'])
                            checked_success = False

                            for ep_url in ep_urls:
                                try:
                                    r = _requests.get(
                                        ep_url,
                                        timeout=8,
                                        headers={'User-Agent': 'HealthMonitorWebCrawler/1.0'},
                                        allow_redirects=True
                                    )
                                    if r.status_code == 200:
                                        api_ok += 1
                                        checked_success = True
                                        break
                                except Exception:
                                    pass

                            if not checked_success:
                                captured_issues.append({
                                    'job_id': job_id,
                                    'website_id': website_id,
                                    'issue_type': 'api_error',
                                    'url': sanitize_str(ep_urls[0]),
                                    'page_url': sanitize_str(ep_urls[0]),
                                    'view_name': ep_label,
                                    'status_code': None,
                                    'error_message': sanitize_str(f"API health check failed for {ep_label}"),
                                    'timestamp': datetime.utcnow()
                                })
                        job.api_checks = api_ok

                browser.close()

            # ── Save issues & complete job (identical for both platforms) ──
            from models import classify_issue_event

            genuine_count = 0
            for iss in captured_issues:
                cat = classify_issue_event(
                    iss['issue_type'], iss['url'], iss['page_url'],
                    iss['error_message'], iss['status_code'], target_url
                )
                if cat.startswith('genuine_'):
                    genuine_count += 1

            job.issues_count = genuine_count
            job.status = 'completed'
            job.completed_at = datetime.utcnow()

            for iss in captured_issues:
                issue_obj = CrawlIssue(
                    job_id=iss['job_id'],
                    website_id=iss['website_id'],
                    issue_type=iss['issue_type'],
                    url=iss['url'],
                    page_url=iss['page_url'],
                    view_name=iss.get('view_name'),
                    status_code=iss['status_code'],
                    error_message=iss['error_message'],
                    timestamp=iss['timestamp']
                )
                db.session.add(issue_obj)

            db.session.commit()

        except Exception as e:
            job.status = 'failed'
            job.completed_at = datetime.utcnow()
            job.error_message = sanitize_str(f"Crawl process failure: {str(e)}")
            db.session.commit()
