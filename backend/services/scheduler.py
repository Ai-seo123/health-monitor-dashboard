import logging
from datetime import datetime, timedelta
# pyrefly: ignore [missing-import]
from apscheduler.schedulers.background import BackgroundScheduler
from models import db, Website, HealthCheck, MonitoredService, ServiceHealthCheck
from services.checker import perform_health_check, check_smtp_service, check_wordpress_service, check_linksprig_ping, check_mongodb_atlas

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()

def run_service_checks(app):
    """
    Scheduled job function to execute safe read-only checks for monitored services.
    """
    with app.app_context():
        try:
            services = MonitoredService.query.all()
            for service in services:
                try:
                    if service.service_key == 'smtp':
                        res = check_smtp_service()
                        service.status = res['status']
                        service.response_time_ms = res['response_time_ms']
                        service.error_message = res['error_message']
                    elif service.service_key == 'wordpress':
                        site = db.session.get(Website, service.website_id)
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
                        site = db.session.get(Website, service.website_id)
                        res = check_linksprig_ping(site.url if site else 'https://app.linksprig.com')
                        service.status = res['status']
                        service.http_status = res['http_status']
                        service.response_time_ms = res['response_time_ms']
                        service.error_message = res['error_message']

                    service.last_checked_at = datetime.utcnow()
                    db.session.commit()
                except Exception as e:
                    logger.error(f"Error checking service {service.service_name}: {str(e)}")
                    db.session.rollback()
        except Exception as e:
            logger.error(f"Error querying services in scheduled check: {str(e)}")


def check_single_website(app, website_id):
    """
    Run health check for a single website within Flask app context.
    Safely captures all exceptions.
    """
    with app.app_context():
        try:
            site = db.session.get(Website, website_id)
            if not site:
                return None
            
            result = perform_health_check(site.url)
            check = HealthCheck(
                website_id=site.id,
                checked_at=result['checked_at'],
                is_up=result['is_up'],
                status_code=result['status_code'],
                response_time_ms=result['response_time_ms'],
                error_message=result['error_message'],
                ssl_valid=result['ssl_valid'],
                ssl_expiry=result['ssl_expiry']
            )
            db.session.add(check)
            db.session.commit()
            return check.to_dict()
        except Exception as e:
            logger.error(f"Error checking website id={website_id}: {str(e)}")
            db.session.rollback()
            return None

def cleanup_old_health_checks(app, days=7):
    """
    Automatically delete health_checks older than specified days (default 7 days).
    Safely handles database exceptions and logs progress.
    """
    with app.app_context():
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            deleted_count = HealthCheck.query.filter(HealthCheck.checked_at < cutoff_date).delete()
            db.session.commit()
            if deleted_count > 0:
                logger.info(f"Database Cleanup: Removed {deleted_count} health_check records older than {days} days.")
            return deleted_count
        except Exception as e:
            logger.error(f"Error during automatic database cleanup: {str(e)}")
            db.session.rollback()
            return 0

def run_all_checks(app):
    """
    Scheduled job function to check all registered websites.
    """
    with app.app_context():
        try:
            websites = Website.query.all()
            for site in websites:
                try:
                    check_single_website(app, site.id)
                except Exception as e:
                    logger.error(f"Failed scheduled check for site {site.name}: {str(e)}")
        except Exception as e:
            logger.error(f"Error querying websites in scheduled check: {str(e)}")

def init_scheduler(app):
    """
    Initialize APScheduler: schedule 5-minute health check job and daily 7-day DB cleanup job.
    """
    if not scheduler.running:
        scheduler.add_job(
            func=run_all_checks,
            args=[app],
            trigger='interval',
            minutes=5,
            id='website_health_check_job',
            replace_existing=True
        )
        scheduler.add_job(
            func=run_service_checks,
            args=[app],
            trigger='interval',
            minutes=15,
            id='service_health_check_job',
            replace_existing=True
        )
        scheduler.add_job(
            func=cleanup_old_health_checks,
            args=[app, 7],
            trigger='interval',
            hours=24,
            id='database_cleanup_job',
            replace_existing=True
        )
        scheduler.start()
        logger.info("APScheduler initialized: 5-minute health checks & daily 7-day DB cleanup active.")
        
        # Run cleanup once on startup
        cleanup_old_health_checks(app, 7)

