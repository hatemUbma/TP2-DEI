"""Task 3 - Minimal API Gateway: OAuth2 (client credentials) + JWT + quotas + transformation + mock legacy core.
Run: uvicorn gateway:app --port 8000"""
import time, uuid, jwt
from fastapi import FastAPI, Depends, HTTPException, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from compliance import check_consent, minimize, log_processing

SECRET = "change-me-and-rotate-every-90-days"
CLIENTS = {  # client_id -> (secret, scopes, quota per minute)  same tier = equal access
    "garage-001": ("s3cret-g", ["quote:write"], 3),
    "ouedkniss":  ("s3cret-o", ["quote:write"], 3),
}
app = FastAPI(title="Insurer API Gateway")
calls: dict = {}   # (client, minute) -> count   (use Redis in production)

# ---------- OAuth2 server ----------
class TokenReq(BaseModel):
    client_id: str
    client_secret: str

@app.post("/oauth/token")
def token(r: TokenReq):
    c = CLIENTS.get(r.client_id)
    if not c or c[0] != r.client_secret:
        raise HTTPException(401, "invalid_client")
    claims = {"sub": r.client_id, "scope": " ".join(c[1]), "exp": int(time.time()) + 900}
    return {"access_token": jwt.encode(claims, SECRET, "HS256"), "token_type": "Bearer", "expires_in": 900}

# ---------- Gateway: validate JWT, scope, quota ----------
def authenticate(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing token")
    try:
        claims = jwt.decode(authorization[7:], SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "invalid or expired token")
    if "quote:write" not in claims["scope"].split():
        raise HTTPException(403, "scope not granted")
    return claims["sub"]

def rate_limit(client: str = Depends(authenticate)):
    key = (client, int(time.time() // 60))
    calls[key] = calls.get(key, 0) + 1
    if calls[key] > CLIENTS[client][2]:
        raise HTTPException(429, "quota exceeded", headers={"Retry-After": str(60 - int(time.time()) % 60)})
    return client

# ---------- Transformation JSON -> legacy fixed-width record ----------
def to_legacy(p: dict) -> str:
    v, d = p["vehicle"], p["driver"]
    return (f"{p['coverage'][:5]:<5}{v['brand'][:10]:<10}{v['model'][:10]:<10}"
            f"{v['registrationYear']:04d}{v['fiscalPower']:02d}{d['ageBracket'][:5]:<5}{d['licenseYears']:02d}{d['wilaya'][:10]:<10}")

def legacy_core(record: str) -> str:   # mock of the monolithic Core: fixed-width in, fixed-width out
    base = 30000 + int(record[25:27]) * 1500 + (8000 if record.startswith("TOUS") else 0)
    return f"{base:010d}"

# ---------- Exposed API ----------
class Vehicle(BaseModel):
    registrationYear: int; brand: str; model: str; fiscalPower: int
class Driver(BaseModel):
    ageBracket: str; licenseYears: int; wilaya: str
class QuoteRequest(BaseModel):
    coverage: str; vehicle: Vehicle; driver: Driver; consent_token: str

@app.post("/quotes/auto")
def quote(req: QuoteRequest, client: str = Depends(rate_limit)):
    if not check_consent(req.consent_token):
        log_processing(client, "/quotes/auto", [], "motor quote", req.consent_token, 403)
        raise HTTPException(403, "consent missing or invalid")
    data = minimize(req.model_dump())
    premium = int(legacy_core(to_legacy(data)))
    log_processing(client, "/quotes/auto", ["vehicle", "age_bracket", "wilaya"], "motor quote", req.consent_token, 200)
    return {"quoteId": str(uuid.uuid4()), "annualPremium": float(premium), "currency": "DZD",
            "validUntil": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 86400)),
            "subscriptionUrl": f"https://insurer.dz/subscribe/{uuid.uuid4()}"}
