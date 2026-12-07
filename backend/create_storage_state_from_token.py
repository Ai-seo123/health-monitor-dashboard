import os
import json
import sys

def create_storage_state(token, user_json=None, origin="https://app.petalrank.com"):
    save_path = os.path.join(os.path.dirname(__file__), 'petalrank-storage-state.json')

    storage_entries = [
        {"name": "token", "value": token.strip()}
    ]

    if user_json:
        storage_entries.append({"name": "user", "value": user_json.strip()})

    storage_state_data = {
        "cookies": [],
        "origins": [
            {
                "origin": origin,
                "localStorage": storage_entries
            }
        ]
    }

    with open(save_path, 'w', encoding='utf-8') as f:
        json.dump(storage_state_data, f, indent=2)

    print("==================================================")
    print(f"[SUCCESS] Playwright storage state created successfully!")
    print(f"File path: {save_path}")
    print("==================================================")

if __name__ == '__main__':
    if len(sys.argv) > 1:
        tok = sys.argv[1]
        usr = sys.argv[2] if len(sys.argv) > 2 else None
        create_storage_state(tok, usr)
    else:
        print("Usage: python create_storage_state_from_token.py <JWT_TOKEN> [USER_JSON]")
