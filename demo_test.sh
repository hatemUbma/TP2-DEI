#!/bin/bash
# Starts the gateway and runs the 5 evidence calls (normal, no token, no consent, quota exceeded)
cd "$(dirname "$0")"; rm -f processing_register.jsonl
uvicorn gateway:app --port 8000 --log-level error & PID=$!; sleep 2
TOK=$(curl -s -X POST localhost:8000/oauth/token -H 'Content-Type: application/json' -d '{"client_id":"garage-001","client_secret":"s3cret-g"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
BODY='{"coverage":"TOUS_RISQUES","vehicle":{"registrationYear":2019,"brand":"Renault","model":"Symbol","fiscalPower":6},"driver":{"ageBracket":"26-35","licenseYears":6,"wilaya":"Annaba"},"consent_token":"c0ns3nt-9f1e"}'
call(){ curl -s -o /tmp/o -w "%{http_code}" -X POST localhost:8000/quotes/auto -H 'Content-Type: application/json' "$@" -d "$BODY"; echo "  $(cat /tmp/o)"; }
echo "1 normal call:";      call -H "Authorization: Bearer $TOK"
echo "2 no token:";         call
echo "3 no consent:";       curl -s -w "  %{http_code}\n" -X POST localhost:8000/quotes/auto -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d "${BODY/c0ns3nt-9f1e/bad}"
echo "4 third counted call (quota = 3/min per partner):"; call -H "Authorization: Bearer $TOK"
echo "5 fourth call -> quota exceeded:";         call -H "Authorization: Bearer $TOK"
kill $PID; echo; echo "--- processing register ---"; cat processing_register.jsonl
