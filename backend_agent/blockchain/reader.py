import os, json, requests

TOPIC_ID = os.getenv("TOPIC_ID")
MIRROR = "https://testnet.mirrornode.hedera.com/api/v1"

def get_last_messages(limit=10):
    if not TOPIC_ID:
        return []
    url = f"{MIRROR}/topics/{TOPIC_ID}/messages?limit={limit}"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    out = []
    for m in r.json().get("messages", []):
        try:
            s = bytes.fromhex(m["message"]).decode("utf-8", errors="replace")
            out.append(json.loads(s))
        except Exception:
            # keep raw if not JSON
            out.append({"raw": s})
    # newest last → reverse to newest first
    return out[::-1]
