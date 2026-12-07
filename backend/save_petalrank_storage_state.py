import os
import time
from playwright.sync_api import sync_playwright

def run():
    save_path = os.path.join(os.path.dirname(__file__), 'petalrank-storage-state.json')
    login_url = "https://app.petalrank.com/login"

    print("==================================================")
    print("PETALRANK INTERACTIVE AUTHENTICATION SETUP")
    print("==================================================")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(ignore_https_errors=True)
        page = context.new_page()

        page.goto(login_url, wait_until='domcontentloaded')
        print(f"\nBrowser opened to: {login_url}")
        print("Please log in to PetalRank inside THIS opened Chromium browser window.")

        auth_saved = False
        start_time = time.time()

        while time.time() - start_time < 600:
            time.sleep(1)
            try:
                user_str = page.evaluate("() => localStorage.getItem('user')")
                token_str = page.evaluate("() => localStorage.getItem('token')")
                
                # PetalRank requires BOTH 'token' and 'user' in localStorage
                if user_str and token_str and len(token_str) > 10:
                    page.wait_for_timeout(1500)
                    context.storage_state(path=save_path)
                    auth_saved = True
                    print("\n[SUCCESS] BOTH 'token' AND 'user' detected in localStorage!")
                    print(f"[SUCCESS] Playwright storage state saved securely to:\n  {save_path}")
                    break
            except Exception:
                pass

        if not auth_saved:
            print("\n[TIMEOUT] Login not completed in opened Chromium window.")

        browser.close()

    print("==================================================")

if __name__ == '__main__':
    run()
