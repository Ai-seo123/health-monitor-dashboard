import requests
import json

base_url = 'http://127.0.0.1:5000'

def run_tests():
    print("==================================================")
    print("POST-FIX MONGODB & ENVIRONMENT VERIFICATION")
    print("==================================================")

    # 1. System Health
    r_sys = requests.get(f"{base_url}/api/health")
    print(f"[TEST 1] System Health: HTTP {r_sys.status_code} - {r_sys.json().get('status')}")

    # 2. PetalRank Overview & Services
    r_ov = requests.get(f"{base_url}/api/websites/1/overview")
    print(f"[TEST 2] PetalRank Overview: HTTP {r_ov.status_code}")
    ov = r_ov.json()

    # Locate MongoDB Atlas service
    mongo_svc = next((s for s in ov['services'] if s['service_key'] in ['mongodb_atlas', 'database']), None)
    if mongo_svc:
        print(f"[TEST 3] MongoDB Atlas Status in Overview: '{mongo_svc['status']}'")

        # Trigger manual check on MongoDB Atlas
        r_chk = requests.post(f"{base_url}/api/websites/1/services/{mongo_svc['id']}/check")
        chk_data = r_chk.json()['service']
        print(f"[TEST 4] MongoDB Ping Check: HTTP {r_chk.status_code} - Status='{chk_data['status']}', Latency={chk_data['response_time_ms']}ms")

    # 3. Usage Telemetry
    r_usg = requests.get(f"{base_url}/api/websites/1/usage")
    print(f"[TEST 5] Feature Usage Endpoint: HTTP {r_usg.status_code}")
    usg_list = r_usg.json()
    for item in usg_list:
        print(f"  - Feature: {item['feature_name']} | Used: {item['used']} | Limit: {item['limit']} | Remaining: {item['remaining']} | Source: {item['source']}")

    # 4. Security Audit
    raw_str = json.dumps(ov)
    leaks = [w for w in ['mongodb+srv://', 'bearer ', 'sk-proj', 'fernet:'] if w in raw_str.lower()]
    if leaks:
        print(f"[TEST 6] Security Audit: FAILED - Leaked raw secrets: {leaks}")
    else:
        print("[TEST 6] Security Audit: PASSED - Zero credentials, tokens, or secrets exposed.")

    print("==================================================")

if __name__ == '__main__':
    run_tests()
