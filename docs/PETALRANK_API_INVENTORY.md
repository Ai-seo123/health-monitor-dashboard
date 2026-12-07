# PETALRANK API INVENTORY

This inventory is based only on actual backend source references in the PetalRank backend. It intentionally does not include secret values or environment-variable contents.

## 1. Internal APIs

| Method | Route | File | Function | Auth | Read Only | Safe Health Check |
|---|---|---|---|---|---|---|
| GET | /screenshots/<path:filename> | app.py | serve_screenshot | No | Yes | Yes |
| POST | /api/do-premium-task | app.py | do_premium_task | Likely required | No | No |
| POST | /api/dev/toggle-plan | app.py | toggle_plan | Likely required | No | No |
| GET | /api/subscription/status | app.py | subscription_status | Likely required | Yes | Yes |
| POST | /api/subscription/create | app.py | create_subscription | Likely required | No | No |
| GET | /api/subscription/billing-info | app.py | billing_info | Likely required | Yes | Yes |
| POST | /api/subscription/cancel | app.py | cancel_subscription | Likely required | No | No |
| POST | /api/webhooks/subscription | app.py | subscription_webhook | No (webhook) | No | No |
| POST | /api/create-subscription | app.py | create_subscription_flow | Likely required | No | No |
| POST | /api/webhook/razorpay | app.py | razorpay_webhook | No (webhook) | No | No |
| POST | /api/send-otp | app.py | send_otp | No | No | No |
| POST | /api/verify-otp | app.py | verify_otp | No | No | No |
| POST | /api/resend-otp | app.py | resend_otp | No | No | No |
| POST | /api/register | app.py | register_user | No | No | No |
| POST | /api/login | app.py | login_user | No | No | No |
| POST | /api/admin/add-user | app.py | add_user_admin | Likely required | No | No |
| GET | /api/admin/employees | app.py | get_employees | Likely required | Yes | Yes |
| POST | /api/admin/assign-project | app.py | assign_project | Likely required | No | No |
| PUT | /api/admin/employees/<employee_id> | app.py | update_employee | Likely required | No | No |
| DELETE | /api/admin/delete-employee/<employee_id> | app.py | delete_employee | Likely required | No | No |
| GET | /api/admin/analytics | app.py | admin_analytics | Likely required | Yes | Yes |
| POST | /api/forgot-password | app.py | forgot_password | No | No | No |
| POST | /api/reset-password/<token> | app.py | reset_password | No | No | No |
| PUT | /api/users/profile | app.py | update_profile | Likely required | No | No |
| GET | /api/users/profile-status | app.py | profile_status | Likely required | Yes | Yes |
| GET | /api/projects | app.py | get_projects | Likely required | Yes | Yes |
| POST | /api/projects | app.py | create_project | Likely required | No | No |
| PUT | /api/projects/<id> | app.py | update_project | Likely required | No | No |
| GET | /api/projects/<id>/credentials | app.py | get_project_credentials | Likely required | Yes | Yes |
| DELETE | /api/projects/<id> | app.py | delete_project | Likely required | No | No |
| POST | /api/ai/generate-backlink | app.py | generate_backlink | Likely required | No | No |
| GET | /api/auth/google/url | app.py | google_auth_url | Likely required | Yes | No |
| GET | /api/projects/<project_id>/check-gsc-scope | app.py | check_gsc_scope | Likely required | Yes | Yes |
| GET | /api/projects/<id>/traffic-trend | app.py | traffic_trend | Likely required | Yes | Yes |
| GET | /api/projects/<id>/gsc | app.py | get_gsc_data | Likely required | Yes | Yes |
| GET | /api/projects/<id>/traffic | app.py | traffic_metrics | Likely required | Yes | Yes |
| GET | /api/projects/<id>/direct-traffic | app.py | direct_traffic | Likely required | Yes | Yes |
| GET | /api/projects/<id>/unassigned-traffic | app.py | unassigned_traffic | Likely required | Yes | Yes |
| GET | /api/projects/<id>/realtime-metrics | app.py | realtime_metrics | Likely required | Yes | Yes |
| GET | /api/recommendations/<project_id> | app.py | recommendations | Likely required | Yes | Yes |
| GET | /get_all_projects | app.py | get_all_projects | Likely required | Yes | Yes |
| GET | /api/projects/<id>/search-analytics | app.py | search_analytics | Likely required | Yes | Yes |
| GET | /api/projects/<id>/search-analytics/detailed | app.py | detailed_search_analytics | Likely required | Yes | Yes |
| GET | /api/projects/<id>/country-device-data | app.py | country_device_data | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/analytics/traffic-acquisition | app.py | traffic_acquisition | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/analytics/ai-traffic | app.py | ai_traffic | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/analytics | app.py | project_analytics | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/analytics/dashboard | app.py | analytics_dashboard | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/debug/google-token | app.py | debug_google_token | Likely required | Yes | Yes |
| POST | /api/keyword-planner/free | app.py | keyword_planner_free | Likely required | No | No |
| GET | /api/content-optimizer/usage | app.py | content_optimizer_usage | Likely required | Yes | Yes |
| POST | /api/content-optimizer | app.py | content_optimizer | Likely required | No | No |
| POST | /api/ai-rewrite | app.py | ai_rewrite | Likely required | No | No |
| POST | /api/onpage/generate | app.py | onpage_generate | Likely required | No | No |
| POST | /api/upload-log | app.py | upload_log | Likely required | No | No |
| GET | /api/seo/opportunities | app.py | seo_opportunities | Likely required | Yes | Yes |
| POST | /api/keywords | app.py | add_keyword | Likely required | No | No |
| POST | /api/keywords/add | app.py | add_keyword_v2 | Likely required | No | No |
| GET | /api/keywords | app.py | get_keywords | Likely required | Yes | Yes |
| POST | /api/keywords/refresh | app.py | refresh_keywords | Likely required | No | No |
| POST | /api/keywords/refresh/<id> | app.py | refresh_keyword | Likely required | No | No |
| DELETE | /api/keywords/<id> | app.py | delete_keyword | Likely required | No | No |
| GET | /api/gsc/keywords | app.py | get_gsc_keywords | Likely required | Yes | Yes |
| GET | /api/projects/<id>/page-speed | app.py | page_speed | Likely required | Yes | Yes |
| GET | /api/projects/<id>/js-errors | app.py | js_errors | Likely required | Yes | Yes |
| POST | /api/projects/<id>/js-errors/scan | app.py | scan_js_errors | Likely required | No | No |
| POST | /api/projects/<id>/js-errors/ai-fix | app.py | ai_fix_js_errors | Likely required | No | No |
| GET | /api/projects/<id>/error-report | app.py | get_error_report | Likely required | Yes | Yes |
| POST | /api/projects/<id>/error-report/ai-fix | app.py | ai_fix_error_report | Likely required | No | No |
| GET | /debug-traffic/<domain> | app.py | debug_traffic | No | Yes | Yes |
| POST | /api/backlinks/refresh-one/<id> | app.py | refresh_backlink_one | Likely required | No | No |
| POST | /api/backlinks/refresh | app.py | refresh_backlinks | Likely required | No | No |
| GET | /api/backlinks | app.py | get_backlinks | Likely required | Yes | Yes |
| POST | /api/backlinks | app.py | create_backlink | Likely required | No | No |
| PUT | /api/backlinks/<id> | app.py | update_backlink | Likely required | No | No |
| DELETE | /api/backlinks/<id> | app.py | delete_backlink | Likely required | No | No |
| POST | /login-websites | app.py | login_websites | No | No | No |
| GET | /api/get-current-user | app.py | get_current_user | Likely required | Yes | Yes |
| GET | /puppet-login-stream | app.py | puppet_login_stream | No | Yes | Yes |
| POST | /api/ga4/migrate | app.py | ga4_migrate | Likely required | No | No |
| GET | /api/ga4/properties/<project_id> | app.py | get_ga4_properties | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/ai-visibility | app.py | ai_visibility | Likely required | Yes | Yes |
| POST | /api/projects/<project_id>/verify_google | app.py | verify_google | Likely required | No | No |
| GET | /api/geo-analytics/<path:subpath> | app.py | geo_analytics_proxy | Likely required | Yes | Yes |
| GET | /api/google-intelligence/<path:subpath> | app.py | google_intelligence_proxy | Likely required | Yes | Yes |
| GET | /wordpress/posts/<project_id> | app.py | wordpress_posts | Likely required | Yes | Yes |
| PUT | /wordpress/update/<project_id>/<post_id> | app.py | update_wordpress_post | Likely required | No | No |
| POST | /wordpress/create/<project_id> | app.py | create_wordpress_post | Likely required | No | No |
| POST | /wordpress/validate-seo | app.py | validate_seo | Likely required | No | No |
| POST | /api/ai/wp-suggest | app.py | wp_suggest | Likely required | No | No |
| POST | /api/projects/<project_id>/scan-issues | app.py | scan_issues | Likely required | No | No |
| PATCH | /api/issues/<issue_id>/apply | app.py | apply_issue_fix | Likely required | No | No |
| GET | /api/test | app.py | test_endpoint | No | Yes | Yes |
| POST | /api/projects/<project_id>/keyword-gap | app.py | keyword_gap | Likely required | No | No |
| POST | /api/analyze-content | app.py | analyze_content | Likely required | No | No |
| POST | /api/generate-ai-fixes | app.py | generate_ai_fixes | Likely required | No | No |
| GET | /api/projects/<project_id>/manual-actions | app.py | manual_actions | Likely required | Yes | Yes |
| GET | /api/recent-runs/<run_type> | app.py | get_recent_runs | Likely required | Yes | Yes |
| POST | /api/backlink-analytics | app.py | backlink_analytics | Likely required | No | No |
| POST | /api/consulting/contact | app.py | consulting_contact | No | No | No |
| POST | /api/backlink-gap | app.py | backlink_gap | Likely required | No | No |
| POST | /api/domain-summary | app.py | domain_summary_api | Likely required | No | No |
| POST | /api/prefetch-domain-summary | app.py | prefetch_domain_summary | Likely required | No | No |
| POST | /api/site-audit/run | app.py | site_audit_run | Likely required | No | No |
| GET | /api/site-audit/results/<task_id> | app.py | site_audit_get_results | Likely required | Yes | Yes |
| POST | /api/auth/google/callback | app.py | google_auth_callback | No (callback) | No | No |
| GET | /api/projects/<project_id>/sitemap-status | app.py | sitemap_status | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/realtime-enhancements | app.py | realtime_enhancements | Likely required | Yes | Yes |
| GET | /api/projects/<project_id>/coverage-report | app.py | coverage_report | Likely required | Yes | Yes |
| POST | /api/site-audit-gsc | app.py | site_audit_gsc | Likely required | No | No |
| POST | /api/site-audit | app.py | site_audit | Likely required | No | No |
| POST | /api/site-audit-advanced | app.py | site_audit_advanced | Likely required | No | No |
| POST | /api/projects/<project_id>/performance-forecast | app.py | performance_forecast | Likely required | No | No |
| PUT | /api/account/change-password | app.py | change_password | Likely required | No | No |
| DELETE | /api/account/delete | app.py | delete_account | Likely required | No | No |
| GET | /api/pending-blogs | app.py | pending_blogs | Likely required | Yes | Yes |
| POST | /api/payment/webhook | app.py | payment_webhook | No (webhook) | No | No |
| GET | /api/backlinks/master | app.py | get_master_backlinks | Likely required | Yes | Yes |
| POST | /api/backlinks/generate-content | app.py | generate_module_backlink_content | Likely required | No | No |
| POST | /api/backlinks/campaign | app.py | create_backlink_campaign | Likely required | No | No |
| GET | /api/backlinks/campaigns | app.py | get_campaigns | Likely required | Yes | Yes |
| GET | /api/backlinks/jobs/<campaign_id> | app.py | get_campaign_jobs | Likely required | Yes | Yes |
| POST | /api/site-audit/ai-plan | app.py | generate_ai_plan | Likely required | No | No |
| POST | /api/traffic-trends | app.py | get_native_traffic_trends | Likely required | No | No |
| POST | /api/keyword-gap | app.py | get_native_keyword_gap | Likely required | No | No |
| POST | /api/traffic-comparison | app.py | get_traffic_comparison | Likely required | No | No |
| POST | /api/traffic-ai-fixes | app.py | traffic_ai_fixes | Likely required | No | No |
| POST | /api/content-benchmark | app.py | get_content_benchmark | Likely required | No | No |
| POST | /api/backlink-health | app.py | backlink_health | Likely required | No | No |
| POST | /api/backlink-toxic | app.py | backlink_toxic | Likely required | No | No |
| POST | /api/backlink-disavow | app.py | backlink_disavow | Likely required | No | No |
| GET | /api/performance-forecast/<project_id> | app.py | performance_forecast_endpoint | Likely required | Yes | Yes |
| POST | /api/bot/discover | app.py | bot_discover | Likely required | No | No |
| POST | /api/bot/execute | app.py | bot_execute | Likely required | No | No |
| GET | /api/bot/recipes | app.py | get_bot_recipes | Likely required | Yes | Yes |
| GET | /api/bot/executions | app.py | get_bot_executions | Likely required | Yes | Yes |
| POST | /api/upload | app.py | upload_file | Likely required | No | No |
| POST | /api/analytics-dashboard/fetch | app.py | fetch_analytics_dashboard_data | Likely required | No | No |
| POST | /api/analytics-dashboard/save | app.py | save_analytics_report | Likely required | No | No |
| GET | /api/analytics-dashboard/saved | app.py | get_saved_analytics_reports | Likely required | Yes | Yes |
| GET | /api/analytics-dashboard/saved/<report_id> | app.py | get_saved_analytics_report | Likely required | Yes | Yes |
| DELETE | /api/analytics-dashboard/saved/<report_id> | app.py | delete_saved_analytics_report | Likely required | No | No |
| GET | /api/ga4/properties | ga4.py | get_ga4_properties | Likely required | Yes | Yes |
| POST | /api/rank-tracker/keywords | routes/rank_tracker_routes.py | add_keyword | Likely required | No | No |
| GET | /api/rank-tracker/keywords | routes/rank_tracker_routes.py | get_keywords | Likely required | Yes | Yes |
| DELETE | /api/rank-tracker/keywords/<id> | routes/rank_tracker_routes.py | delete_keyword | Likely required | No | No |
| POST | /api/advisor/chat | routes/advisor_routes.py | advisor_chat | Likely required | No | No |
| GET | /api/advisor/history | routes/advisor_routes.py | get_history | Likely required | Yes | Yes |
| POST | /api/advisor/clear | routes/advisor_routes.py | clear_history | Likely required | No | No |
| POST | /api/automation/start | routes/automation_routes.py | start_automation | Likely required | No | No |
| GET | /api/automation/status/<job_id> | routes/automation_routes.py | get_status | Likely required | Yes | Yes |
| POST | /api/automation/resolve-mfa/<job_id> | routes/automation_routes.py | resolve_mfa | Likely required | No | No |
| GET | /api/automation/history | routes/automation_routes.py | get_history | Likely required | Yes | Yes |
| POST | /api/wordpress/connect | routes/wordpress.py | connect_site | Likely required | No | No |
| GET | /api/wordpress/sites/<workspace_id> | routes/wordpress.py | get_sites | Likely required | Yes | Yes |
| GET | /api/wordpress/site-details/<site_id> | routes/wordpress.py | get_site_details | Likely required | Yes | Yes |
| POST | /api/wordpress/audit/<site_id> | routes/wordpress.py | run_audit | Likely required | No | No |
| POST | /api/wordpress/fix/<site_id> | routes/wordpress.py | apply_fix | Likely required | No | No |
| GET | /api/wordpress/activity/<site_id> | routes/wordpress.py | get_activity | Likely required | Yes | Yes |
| GET | /api/wordpress/posts/<site_id> | routes/wordpress.py | get_posts | Likely required | Yes | Yes |
| POST | /api/wordpress/sync/<site_id> | routes/wordpress.py | trigger_sync | Likely required | No | No |
| POST | /api/wordpress/proxy | routes/wordpress.py | wp_proxy | Likely required | No | No |
| POST | /api/wordpress/update-plugins/<site_id> | routes/wordpress.py | update_plugins | Likely required | No | No |
| POST | /api/wordpress/clear-cache/<site_id> | routes/wordpress.py | clear_cache | Likely required | No | No |
| POST | /api/wordpress/optimize-db/<site_id> | routes/wordpress.py | optimize_db | Likely required | No | No |
| GET | /api/wordpress/performance/<site_id> | routes/wordpress.py | get_performance | Likely required | Yes | Yes |
| POST | /api/wordpress/profiles | routes/wordpress.py | save_profile | Likely required | No | No |
| GET | /api/wordpress/profiles | routes/wordpress.py | get_profiles | Likely required | Yes | Yes |
| GET | /api/wordpress/profiles/<profile_id>/credentials | routes/wordpress.py | get_profile_credentials | Likely required | Yes | Yes |
| POST | /api/wordpress/install-bridge/<site_id> | routes/wordpress.py | install_bridge | Likely required | No | No |
| GET | /api/wordpress/download-bridge | routes/wordpress.py | download_bridge | Likely required | Yes | Yes |
| POST | /api/wordpress/upload | routes/wordpress.py | upload_file | Likely required | No | No |
| GET | /api/wordpress/jobs | routes/wordpress.py | get_jobs | Likely required | Yes | Yes |
| DELETE | /api/wordpress/jobs/<path:filename> | routes/wordpress.py | delete_job | Likely required | No | No |
| POST | /api/wordpress/programmatic-seo/validate-site | routes/programmatic_seo.py | validate_site | Likely required | No | No |
| POST | /api/wordpress/programmatic-seo/jobs | routes/programmatic_seo.py | create_job | Likely required | No | No |
| GET | /api/wordpress/programmatic-seo/jobs | routes/programmatic_seo.py | get_jobs | Likely required | Yes | Yes |
| GET | /api/wordpress/programmatic-seo/posts | routes/programmatic_seo.py | get_posts | Likely required | Yes | Yes |
| POST | /api/wordpress/programmatic-seo/jobs/<job_id>/cancel | routes/programmatic_seo.py | cancel_job | Likely required | No | No |
| GET | /api/wordpress/programmatic-seo/jobs/<job_id> | routes/programmatic_seo.py | get_job | Likely required | Yes | Yes |
| POST | /api/wordpress/programmatic-seo/jobs/<job_id>/retry-failed | routes/programmatic_seo.py | retry_failed_job | Likely required | No | No |
| POST | /api/wordpress/programmatic-seo/posts/<post_id>/retry | routes/programmatic_seo.py | retry_post | Likely required | No | No |

## 2. External APIs

| Service | Domain | Endpoint | Method | Auth | Source File | Safe Health Check | Credit Cost |
|---|---|---|---|---|---|---|---|
| Google Analytics Admin API | analyticsadmin.googleapis.com | https://analyticsadmin.googleapis.com/v1beta/accountSummaries | GET | OAuth token / Google service account | app.py; ga4.py | Likely yes, read-only | No |
| Google Analytics Data API | analyticsdata.googleapis.com | https://analyticsdata.googleapis.com/v1beta/properties/{property_id}:runReport | GET | OAuth token / Google service account | app.py | Likely yes, read-only | No |
| Google Search Console API | searchconsole.googleapis.com | https://searchconsole.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query | GET | OAuth token / Google service account | app.py | Likely yes, read-only | No |
| Google OAuth 2.0 | accounts.google.com | https://accounts.google.com/o/oauth2/v2/auth | GET | OAuth client ID + redirect | app.py | No | No |
| Google OAuth token exchange | oauth2.googleapis.com | https://oauth2.googleapis.com/token | POST | client_id + client_secret + code | app.py | No | No |
| Google Pagespeed Insights | www.googleapis.com | https://www.googleapis.com/pagespeedonline/v5/runPagespeed | GET | API key | page_speed.py | Yes, read-only | No |
| DataForSEO | api.dataforseo.com | https://api.dataforseo.com/v3/serp/google/organic/live/advanced | POST | Basic auth (DATAFORSEO_LOGIN + DATAFORSEO_PASSWORD) | services/dataforseo_service.py | SAFE HEALTH CHECK: NOT AVAILABLE | Yes |
| Groq | api.groq.com | https://api.groq.com/openai/v1/chat/completions | POST | API key | services/semantic_engine.py; ai/advisor_engine.py | SAFE HEALTH CHECK: NOT AVAILABLE | Yes |
| OpenAI | api.openai.com | https://api.openai.com/v1/chat/completions | POST | API key | services/image_generator.py | SAFE HEALTH CHECK: NOT AVAILABLE | Yes |
| Gemini | generativelanguage.googleapis.com | https://generativelanguage.googleapis.com/v1beta/models | POST | API key | app.py; dynamic_publishing/*.py | SAFE HEALTH CHECK: NOT AVAILABLE | Yes |
| Razorpay | razorpay.com | https://api.razorpay.com | POST | API key + webhook secret | app.py; services/payment_service.py | Use MongoDB subscription state and webhook validation; no dedicated health endpoint in app | Yes |
| WordPress REST API | site wp-json endpoint | {site}/wp-json/wp/v2/... and /wp-json/ | GET/POST/PUT/DELETE | Basic auth / app password | routes/wordpress.py; dynamic_publishing/*.py | Yes for read-only validation checks | No |
| SMTP / Gmail | smtp.gmail.com | smtp://smtp.gmail.com:587 | SMTP | EMAIL_ADDRESS + EMAIL_PASSWORD | config.py; app.py; services/email_service.py; otp.py | Use SMTP server check or app send logs; no dedicated API health endpoint | No |
| RapidAPI | google-keyword-insight1.p.rapidapi.com | https://google-keyword-insight1.p.rapidapi.com/keysuggest | GET | X-RapidAPI-Key | app.py | SAFE HEALTH CHECK: NOT AVAILABLE | Unknown |
| VirusTotal | www.virustotal.com | https://www.virustotal.com/api/v3/urls/{url_id} | GET | API key | app.py | SAFE HEALTH CHECK: NOT AVAILABLE | Unknown |
| OpenPageRank | openpagerank.com | https://openpagerank.com/api/v1.0/getPageRank | GET | API key | app.py | SAFE HEALTH CHECK: NOT AVAILABLE | Unknown |
| Hypestat | www.hypestat.com | https://www.hypestat.com/info/{domain} | GET | none/public | app.py | Yes, public read-only page | No |
| ipify | api.ipify.org | https://api.ipify.org | GET | none/public | services/wp_diagnostics.py | Yes, public read-only endpoint | No |
| MongoDB Atlas | mongodb.net | mongodb+srv://... | MongoDB driver | MONGODB_URI | core/db.py; app.py | Not HTTP; health by DB connectivity / app startup | No |

## 3. Credentials

| Service | Environment Variable | Auth Type | Secret Required |
|---|---|---|---|
| Google | GOOGLE_CLIENT_ID | OAuth client ID | Yes |
| Google | GOOGLE_CLIENT_SECRET | OAuth client secret | Yes |
| Google | GENAI_API_KEY | API key | Yes |
| Google | GOOGLE_PAGESPEED_API_KEY | API key | Yes |
| Google | GOOGLE_PSI_KEY | API key | Yes |
| Google | GOOGLE_SERVICE_ACCOUNT_FILE | Service account file path | Yes |
| DataForSEO | DATAFORSEO_LOGIN | Basic auth username | Yes |
| DataForSEO | DATAFORSEO_PASSWORD | Basic auth password | Yes |
| OpenAI | OPENAI_API_KEY | API key / bearer token | Yes |
| Gemini | GEMINI_API_KEY | API key | Yes |
| Groq | GROQ_API_KEY | API key | Yes |
| Razorpay | RAZORPAY_KEY_ID | API key / public key | Yes |
| Razorpay | RAZORPAY_KEY_SECRET | API secret | Yes |
| Razorpay | RAZORPAY_WEBHOOK_SECRET | Webhook secret | Yes |
| WordPress | WP_URL | Site URL / Basic auth target | Yes |
| WordPress | WP_USER | Username | Yes |
| WordPress | WP_APP_PASSWORD | Application password / basic auth secret | Yes |
| SMTP | SMTP_SERVER | Server hostname | No |
| SMTP | SMTP_PORT | Server port | No |
| SMTP | EMAIL_ADDRESS | Sender address / SMTP login | Yes |
| SMTP | EMAIL_PASSWORD | SMTP password / app password | Yes |
| MongoDB | MONGODB_URI | Database URI | Yes |
| MongoDB | MONGO_URI | Database URI | Yes |
| JWT | JWT_SECRET | JWT signing secret | Yes |
| Encryption | FERNET_KEY | Symmetric encryption key | Yes |
| RapidAPI | RAPID_API_KEY | API key | Yes |
| VirusTotal | VT_API_KEY | API key | Yes |
| SafeBrowsing | SAFEBROWSING_KEY | API key | Yes |
| SerpAPI | SERPAPI_KEY | API key | Yes |
| Bot | BOT_URL | Base URL / endpoint | No |
| Frontend | FRONTEND_URL | Base URL | No |
| Backend | BACKEND_URL | Base URL | No |
| Redis | REDIS_URL | Connection URL | No |
| PUPPETEER | PUPPETEER_BASE | Base URL | No |
| Other | RAISEATICKET_BASE_URL | Base URL | No |

## 4. Usage / Quota

| Service | Usage Source | Used | Limit | Remaining | 429 Tracking |
|---|---|---|---|---|---|
| DataForSEO | MongoDB api_usage_tracker; application logs; response metadata | Yes, tracked by app and usage cache | Not explicitly stored in code | Not explicitly stored in code | Yes, retry/backoff logic handles 401/429 and temporary errors |
| Groq | Application logs; SDK response metadata | Partially recorded by application runtime and logs | Not explicitly present in code | Not explicitly present in code | Yes, fallback logic checks rate_limit_exceeded / 429 / 503 |
| Google Analytics | MongoDB project analytics/cache; response metadata | Yes | No explicit code-level limit field | No explicit code-level remaining field | No explicit 429 tracking |
| Google Search Console | MongoDB project records and cached traffic metrics | Yes | No explicit code-level limit field | No explicit code-level remaining field | No explicit 429 tracking |
| Razorpay | MongoDB subscriptions + payments collections | Yes | No explicit limit field in code | No explicit remaining field in code | No explicit 429 tracking |
| WordPress REST API | MongoDB project credentials and site metadata | Not converted to quota metric | No | No | No |
| SMTP / Gmail | Application logs; send exceptions | No explicit usage counter found | No | No | No |
| Google Pagespeed Insights | Cached PageSpeed results in app/cache | Yes, app caches results | No explicit quota logic found | No explicit quota logic found | No explicit 429 tracking |

Note: The codebase references a MongoDB collection named api_usage_tracker, but the audit did not find a complete quota-model implementation that records used/limit/remaining for all services. The actual source is MongoDB state + app logs + response metadata.

## 5. Environment Variables

| Category | Variable Name | Used By |
|---|---|---|
| DATABASE | MONGODB_URI | app.py; core/db.py; database/mongodb.py |
| DATABASE | MONGO_URI | app.py; core/db.py |
| GOOGLE | GOOGLE_CLIENT_ID | OAuth flow and Google API auth |
| GOOGLE | GOOGLE_CLIENT_SECRET | OAuth flow and Google API auth |
| GOOGLE | GOOGLE_SERVICE_ACCOUNT_FILE | Google Sheets / service-account auth |
| GOOGLE | GOOGLE_SHEETS_NAME | Google Sheets service |
| GOOGLE | GOOGLE_PAGESPEED_API_KEY | PageSpeed API |
| GOOGLE | GOOGLE_PSI_KEY | Google PSI usage |
| GOOGLE | GENAI_API_KEY | Google Generative AI / Gemini |
| DATAFORSEO | DATAFORSEO_LOGIN | DataForSEO Basic Auth |
| DATAFORSEO | DATAFORSEO_PASSWORD | DataForSEO Basic Auth |
| OPENAI | OPENAI_API_KEY | OpenAI SDK |
| GEMINI | GEMINI_API_KEY | Gemini SDK |
| GROQ | GROQ_API_KEY | Groq SDK |
| RAZORPAY | RAZORPAY_KEY_ID | Razorpay client init |
| RAZORPAY | RAZORPAY_KEY_SECRET | Razorpay client init |
| RAZORPAY | RAZORPAY_WEBHOOK_SECRET | Razorpay webhook validation |
| RAZORPAY | PLAN_MONTHLY_ID | Payment plan config |
| RAZORPAY | PLAN_QUARTERLY_ID | Payment plan config |
| RAZORPAY | PLAN_YEARLY_ID | Payment plan config |
| WORDPRESS | WP_URL | WordPress automation |
| WORDPRESS | WP_USER | WordPress automation |
| WORDPRESS | WP_APP_PASSWORD | WordPress automation |
| WORDPRESS | WP_POST_STATUS | WordPress publishing |
| WORDPRESS | EXPORT_MODE | Dynamic publishing exporters |
| WORDPRESS | RUN_QA_VALIDATOR | Dynamic publishing QA |
| SMTP | SMTP_SERVER | Email service |
| SMTP | SMTP_PORT | Email service |
| SMTP | EMAIL_ADDRESS | Email service |
| SMTP | EMAIL_PASSWORD | Email service |
| SMTP | SUPPORT_EMAIL | Email service |
| LINKEDIN | LINKEDIN_ACCESS_TOKEN | Not found in active backend code paths |
| LINKEDIN | LINKEDIN_REFRESH_TOKEN | Not found in active backend code paths |
| OTHER | JWT_SECRET | Authentication tokens |
| OTHER | FERNET_KEY | Encryption |
| OTHER | RAPID_API_KEY | RapidAPI keyword insight |
| OTHER | SERPAPI_KEY | SerpAPI usage |
| OTHER | SAFEBROWSING_KEY | SafeBrowsing integration |
| OTHER | VT_API_KEY | VirusTotal integration |
| OTHER | BOT_URL | Bot automation base URL |
| OTHER | FRONTEND_URL | Frontend base URL |
| OTHER | BACKEND_URL | Backend base URL |
| OTHER | PUPPETEER_BASE | Browser automation base URL |
| OTHER | REDIS_URL | Automation worker config |
| OTHER | BROWSER_HEADLESS | Playwright/browser automation |
| OTHER | PLAYWRIGHT_HEADLESS | Playwright/browser automation |
| OTHER | RAISEATICKET_BASE_URL | Support / ticketing integration |
| OTHER | LOGIN_URL | Email login redirect |
| OTHER | UNSPLASH_ACCESS_KEY | Image generation service |

## 6. Health Monitor Recommendation

| Service | Recommended Monitoring Method | Why |
|---|---|---|
| Google Analytics | Use the app’s existing cached project analytics and a read-only metrics call | The service is read-only and already represented in MongoDB project metrics |
| Google Search Console | Use the app’s cached Search Console data or a read-only searchAnalytics query | The app is already using read-only GSC queries and stores results in project data |
| DataForSEO | SAFE HEALTH CHECK: NOT AVAILABLE | The code only calls live SERP endpoints with retries and does not expose a health endpoint |
| Groq | SAFE HEALTH CHECK: NOT AVAILABLE | It is a generation API and the app handles 429/503 fallback; no dedicated health-check exists |
| Razorpay | Use MongoDB subscription/payment records and webhook validation | This is a payment/transaction service; the app maintains lifecycle in the database |
| WordPress REST API | Validate by calling a read-only /wp-json/ or /wp-json/wp/v2/users/me check | The app already does site validation before credentialed tasks |
| SMTP / Gmail | Use SMTP connectivity checks or mail-send failure logs | The app sends outbound mail via SMTP and handles errors in the mail service |
| Google Pagespeed Insights | Use a read-only Pagespeed API call or cached page-speed metrics | This is a lightweight, read-only, cache-friendly service |
| MongoDB Atlas | Use app startup health + database connectivity check | MongoDB is the primary datastore and is not an HTTP API |

## Notes

- The backend uses Flask app routes plus blueprint-based routes for advisor, automation, keyword tracking, programmatic SEO, and WordPress integrations.
- The actual external service calls found in code include Google APIs, DataForSEO, Groq, OpenAI, Gemini, Razorpay, WordPress REST, SMTP, RapidAPI, VirusTotal, OpenPageRank, Hypestat, and ipify.
- No .env values are included here.
- No application code was modified to create this inventory.
