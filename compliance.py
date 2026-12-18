"""Task 4 - Law 18-07 helpers: consent check, data minimization, processing register."""
import json, time, hashlib

VALID_CONSENTS = {"c0ns3nt-9f1e"}          # demo store; in production: consent database
REGISTER_FILE = "processing_register.jsonl"  # exportable for the ANPDP

def check_consent(token: str) -> bool:
    return token in VALID_CONSENTS

def minimize(payload: dict) -> dict:
    """Keep only what pricing needs: age bracket, no birth date, no license number."""
    d = payload["driver"]
    return {"coverage": payload["coverage"], "vehicle": payload["vehicle"],
            "driver": {"ageBracket": d["ageBracket"], "licenseYears": d["licenseYears"],
                       "wilaya": d["wilaya"]}}

def log_processing(partner: str, endpoint: str, categories: list, purpose: str,
                   consent_token: str, status: int):
    """One line per API call: who, what data categories, why, which consent, where it stayed."""
    entry = {"ts": int(time.time()), "partner": partner, "endpoint": endpoint,
             "data_categories": categories, "purpose": purpose,
             "consent_ref": hashlib.sha256(consent_token.encode()).hexdigest()[:12],
             "transfer_abroad": False, "datacenter": "DZ", "status": status}
    with open(REGISTER_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
    return entry
