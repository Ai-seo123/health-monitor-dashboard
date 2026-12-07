import os
import time
import json
import sys
from playwright.sync_api import sync_playwright

def run():
    save_path = os.path.join(os.path.dirname(__file__), 'petalrank-storage-state.json')
    login_url = "https://app.petalrank.com/login"

    print("==================================================")
    print("PETALRANK VISIBLE BROWSER AUTHENTICATION SETUP")
    print("==================================================")
    print(f"Opening visible Chromium browser to: {login_url}")
    print("Please log in with your PetalRank account in the opened window.")
    print("==================================================")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent='HealthMonitorWebCrawler/1.0',
            ignore_https_errors=True
        )
        page = context.new_page()

        page.goto(login_url, wait_until='domcontentloaded')

        print("\n[INFO] Waiting for user sign-in...")
        saved = False
        start_time = time.time()
        max_wait = 600

        try:
            while time.time() - start_time < max_wait:
                time.sleep(1)
                try:
                    user_str = page.evaluate("() => localStorage.getItem('user')")
                    token_str = page.evaluate("() => localStorage.getItem('token')")

                    # Both token and user are required by PetalRank frontend
                    if user_str and token_str and len(token_str) > 10:
                        page.wait_for_timeout(1500)
                        context.storage_state(path=save_path)
                        saved = True
                        print("\n[SUCCESS] Authentication token & user profile detected!")
                        print(f"[SUCCESS] Playwright storage state file saved to:\n  {save_path}")
                        break
                except Exception:
                    pass
        except KeyboardInterrupt:
            print("\n[INFO] Interrupt signal received. Saving current session state...")
            try:
                page.wait_for_timeout(1000)
                context.storage_state(path=save_path)
                saved = True
                print(f"[SUCCESS] Playwright storage state file saved to:\n  {save_path}")
            except Exception as e:
                print(f"[ERROR] Could not save state: {e}")

        browser.close()

    if saved:
        print("\n[VERIFYING SAVED STORAGE STATE...]")
        with sync_playwright() as p:
            v_browser = p.chromium.launch(headless=True)
            v_context = v_browser.new_context(storage_state=save_path, ignore_https_errors=True)
            v_page = v_context.new_page()
            resp = v_page.goto("https://app.petalrank.com/dashboard", wait_until='domcontentloaded')
            v_page.wait_for_timeout(2000)
            final_url = v_page.url
            print(f"  - Verified Dashboard Load URL: {final_url}")
            if '/dashboard' in final_url and '/login' not in final_url:
                print("  - Verification Status: PASSED (Dashboard authenticated)")
            else:
                print("  - Verification Status: REDIRECTED TO LOGIN")
            v_browser.close()

    print("==================================================")

if __name__ == '__main__':
    run()
