import os
import sys
from playwright.sync_api import sync_playwright

def run():
    state_path = os.path.join(os.path.dirname(__file__), 'petalrank-storage-state.json')

    print("==================================================")
    print("PLAYWRIGHT STORAGE STATE VERIFICATION")
    print("==================================================")
    
    if not os.path.exists(state_path):
        print(f"[FAIL] Storage state file not found at: {state_path}")
        sys.exit(1)

    print(f"[1] Verified Storage State file exists: {os.path.basename(state_path)}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=state_path,
            ignore_https_errors=True,
            user_agent='HealthMonitorWebCrawler/1.0'
        )
        page = context.new_page()

        print("[2] Navigating to https://app.petalrank.com/dashboard with saved session...")
        response = page.goto("https://app.petalrank.com/dashboard", wait_until='domcontentloaded', timeout=15000)
        page.wait_for_timeout(2000)

        final_url = page.url
        status_code = response.status if response else None

        print(f"    - Final Loaded URL: {final_url}")
        print(f"    - HTTP Status: {status_code}")

        # Check authentication status
        if '/dashboard' in final_url and '/login' not in final_url:
            print("\n[VERIFICATION RESULT] SUCCESS: Dashboard authenticated successfully!")
        else:
            print(f"\n[VERIFICATION RESULT] FAILED: Session redirected to {final_url}")

        browser.close()

    print("==================================================")

if __name__ == '__main__':
    run()
