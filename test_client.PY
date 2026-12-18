import httpx
B = "http://localhost:8000"
body = {"coverage": "TOUS_RISQUES",
        "vehicle": {"registrationYear": 2019, "brand": "Renault", "model": "Symbol", "fiscalPower": 6},
        "driver": {"ageBracket": "26-35", "licenseYears": 6, "wilaya": "Annaba"},
        "consent_token": "c0ns3nt-9f1e"}
tok = httpx.post(f"{B}/oauth/token", json={"client_id": "garage-001", "client_secret": "s3cret-g"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
def show(label, r): print(label, r.status_code, r.text[:120])
show("1 normal call   ", httpx.post(f"{B}/quotes/auto", json=body, headers=H))
show("2 no token      ", httpx.post(f"{B}/quotes/auto", json=body))
show("3 bad consent   ", httpx.post(f"{B}/quotes/auto", json={**body, "consent_token": "bad"}, headers=H))
show("4 normal call   ", httpx.post(f"{B}/quotes/auto", json=body, headers=H))
show("5 quota exceeded", httpx.post(f"{B}/quotes/auto", json=body, headers=H))