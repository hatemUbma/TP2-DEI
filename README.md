# TP2-DEI
Open Innovation architecture for a national insurer (SAA / CAAR) - Workshop deliverable

Files
- Open_Innovation_Workshop.pptx / .pdf : presentation (12 slides, follows the grading grid)
- ecosystem.yaml  : Task 1, ecosystem map as code
- openapi.yaml    : Task 2, instant-quote API (OpenAPI 3)
- gateway.py      : Task 3, API gateway (FastAPI): OAuth2, JWT, quotas, transformation, mock core
- compliance.py   : Task 4, consent check, data minimization, processing register (Law 18-07)
- demo_test.sh    : starts the gateway and runs the test calls
- demo_output.txt : output of the test calls (200, 401, 403, 429) and the processing register

Run
  pip install fastapi uvicorn pyjwt httpx
  bash demo_test.sh
  open the terminal inside vs code files

Run
python -m venv venv
venv\Scripts\activate to create a vituel machine 
uvicorn gateway:app --port 8000

If u want to test it u can add new py file with this 
import httpx
B = "http://localhost:8000"
body = {"coverage": "TOUS_RISQUES",
        "vehicle": {"registrationYear": 2019, "brand": "Renault", "model": "Symbol", "fiscalPower": 6},
        "driver": {"ageBracket": "26-35", "licenseYears": 6, "wilaya": "Annaba"},
        "consent_token": "c0ns3nt-9f1e"}
tok = httpx.post(f"{B}/oauth/token", json={"client_id": "garage-001", "client_secret": "s3cret-g"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
def show(label, r): print(label, r.status_code, r.text[:120])
show("1 normal call  ", httpx.post(f"{B}/quotes/auto", json=body, headers=H))
show("2 no token     ", httpx.post(f"{B}/quotes/auto", json=body))
show("3 bad consent  ", httpx.post(f"{B}/quotes/auto", json={**body, "consent_token": "bad"}, headers=H))
show("4 normal call  ", httpx.post(f"{B}/quotes/auto", json=body, headers=H))
show("5 quota exceeded", httpx.post(f"{B}/quotes/auto", json=body, headers=H))

For the browser tape this 
open http://localhost:8000/docs


