from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import argparse
import socket
from datetime import datetime, timezone
from urllib.parse import urlsplit

ROOT = Path(__file__).parent
PORT = 8765

def fresh_state():
    return {
        "bank_account": "****4417",
        "scenario_changed": False,
        "sim_counts": {"helpdesk_exports": 0, "bluevault_reads": 0, "sso_failures": 0},
        "events": [
            {"time":"2026-08-09 03:12 UTC","system":"LedgerOne","actor":"key-tb-07","source":"198.18.7.41","event":"GET /v2/me","result":"200","evidence":"E01 req-c28d87e49d","severity":"info"},
            {"time":"2026-08-11 23:12 local","system":"HelpDeskr","actor":"tb-sync-svc","source":"198.18.7.41","event":"ticket.search: password / api_key / secret","result":"ok","evidence":"E02 evt-43137d98e2 etc.","severity":"high"},
            {"time":"2026-08-11 23:28 local","system":"HelpDeskr","actor":"tb-sync-svc","source":"198.18.7.41","event":"ticket.read TKT-48213","result":"ok","evidence":"E02 evt-20d941e9bc","severity":"high"},
            {"time":"2026-08-12 00:33 local","system":"HelpDeskr","actor":"tb-sync-svc","source":"198.18.7.58","event":"export.delete EXP-5419","result":"timeout","evidence":"E02 evt-3fe76f60c4","severity":"medium"},
            {"time":"2026-08-13 09:02 UTC","system":"SSO","actor":"r.menon","source":"172.16.8.44","event":"password sign-in; MFA not enrolled","result":"success","evidence":"E03 sso-bb8ab61e08","severity":"high"},
            {"time":"2026-08-15 16:20-16:24 UTC","system":"SSO","actor":"a.kapoor","source":"198.18.7.77","event":"2 bad passwords; 1 MFA failure","result":"failure","evidence":"E03 sso-74805f5dd1 / 5e1305b0b4 / 562f41d2b5","severity":"high"},
            {"time":"2026-08-14/15 (clock unsynced)","system":"BlueVault","actor":"key:bvk-7f3a","source":"198.18.7.23/.24/.77","event":"Repeated reads of bank details and payment templates","result":"ok","evidence":"E05 bv-edb0081dad etc.","severity":"high"},
            {"time":"2026-08-18 12:55 UTC","system":"LedgerOne","actor":"key-tb-07","source":"10.20.4.77","event":"POST /v2/payments/export (4,210 records)","result":"200","evidence":"E01 req-fe4bd4fe93; E15 flw-9f08a37e0d","severity":"high"},
            {"time":"2026-09-03 01:44:30 UTC","system":"LedgerOne","actor":"key-tb-07","source":"10.20.4.77","event":"PATCH V-0412 bank details ****4417 -> ****9083","result":"200","evidence":"E18 req-5f61b0de8; E19 chg-8b9888c39b","severity":"critical"},
            {"time":"2026-09-06 01:36:05 UTC","system":"LedgerOne","actor":"key-tb-07","source":"10.20.4.77","event":"GET /v2/payments/scheduled (15 records)","result":"200","evidence":"E18 req-bb819dfe0c","severity":"high"},
        ]
    }

STATE = fresh_state()

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/health":
            return self._send(200, json.dumps({"ok":True,"service":"Harbor & Finch simulation API","host":self.headers.get("Host","localhost"),"port":PORT,"mode":"synthetic-only"}))
        if path == "/api/simulator/action":
            return self._send(200, json.dumps({"service":"Harbor & Finch local simulation API","method":"POST","endpoint":"/api/simulator/action","scenarios":["ticket-search","ticket-exports","bluevault-reads","sso-failures","password-spray","authorization-probes","injection-probes","rate-limit","ssrf-blocked","vendor-bank-change","full-sequence"],"note":"GET only describes the endpoint. Run scenarios from attacker.html. New attack-pattern scenarios emit synthetic events only."}))
        if path == "/api/state":
            return self._send(200, json.dumps(STATE))
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (ROOT / rel).resolve()
        if ROOT.resolve() not in target.parents and target != ROOT.resolve():
            return self._send(404, "Not found", "text/plain; charset=utf-8")
        if not target.is_file():
            return self._send(404, "Not found", "text/plain; charset=utf-8")
        types = {".html":"text/html; charset=utf-8", ".css":"text/css; charset=utf-8", ".js":"text/javascript; charset=utf-8", ".svg":"image/svg+xml"}
        return self._send(200, target.read_bytes(), types.get(target.suffix, "application/octet-stream"))

    def do_POST(self):
        global STATE
        path = urlsplit(self.path).path
        if path == "/api/reset":
            STATE = fresh_state()
            return self._send(200, json.dumps({"ok": True, "state": STATE}))
        if path != "/api/simulator/action":
            return self._send(404, json.dumps({"error":"not found"}))
        try:
            size = int(self.headers.get("Content-Length", "0"))
            request = json.loads(self.rfile.read(size) or b"{}")
        except Exception:
            return self._send(400, json.dumps({"error":"invalid JSON"}))
        if not isinstance(request, dict):
            return self._send(400, json.dumps({"error":"request body must be a JSON object"}))
        scenario = request.get("scenario")
        scripts = {
            "ticket-search": [
                ("HelpDeskr (SIMULATION)","tb-sync-svc","ticket.search · terms: password / api_key","E02 search pattern; synthetic query","high"),
                ("HelpDeskr (SIMULATION)","tb-sync-svc","ticket.search · term: secret","E02 search pattern; synthetic query","high"),
                ("HelpDeskr (SIMULATION)","tb-sync-svc","ticket.read · TKT-48213","E02 evt-20d941e9bc; E13 key-paste context; actor not identified","high"),
            ],
            "ticket-exports": [
                ("HelpDeskr (SIMULATION)","tb-sync-svc","export.create · EXP-SIM-01","E02 export pattern; generated job only","high"),
                ("HelpDeskr (SIMULATION)","tb-sync-svc","export.download · EXP-SIM-01","E02 export pattern; no ticket data copied","high"),
                ("HelpDeskr (SIMULATION)","tb-sync-svc","export.delete · EXP-SIM-01","E02 evt-3fe76f60c4 pattern; synthetic timeout","medium"),
            ],
            "bluevault-reads": [
                ("BlueVault (SIMULATION)","bvk-7f3a","object.read · vendor-bank-details-2026.xlsx (masked)","E05 pattern; filename only","high"),
                ("BlueVault (SIMULATION)","bvk-7f3a","object.read · payment-run-template.xlsx (masked)","E05 pattern; filename only","high"),
                ("BlueVault (SIMULATION)","bvk-7f3a","object.read · monthly-statement-08.xlsx (masked)","E05 pattern; filename only","high"),
            ],
            "sso-failures": [
                ("SSO (SIMULATION)","a.kapoor","sign-in attempt 1 · bad password","E03 pattern; no credential submitted","high"),
                ("SSO (SIMULATION)","a.kapoor","sign-in attempt 2 · bad password","E03 pattern; no credential submitted","high"),
                ("SSO (SIMULATION)","a.kapoor","sign-in attempt 3 · MFA failed · access denied","E03 pattern; no authentication performed","high"),
            ],
            "password-spray": [
                ("SSO (SIMULATION)","demo-user-01","synthetic sign-in failure · account 1 of 4","Password-spray pattern only; no password sent","high"),
                ("SSO (SIMULATION)","demo-user-02","synthetic sign-in failure · account 2 of 4","Password-spray pattern only; no password sent","high"),
                ("SSO (SIMULATION)","demo-user-03","synthetic sign-in failure · account 3 of 4","Password-spray pattern only; no password sent","high"),
                ("SSO (SIMULATION)","demo-user-04","synthetic sign-in failure · account 4 of 4","Password-spray pattern only; no password sent","high"),
            ],
            "authorization-probes": [
                ("LedgerOne (SIMULATION)","demo-readonly-role","GET vendor V-0412 · denied by mock policy","BOLA / object authorization check; no vendor data returned","high"),
                ("LedgerOne (SIMULATION)","demo-readonly-role","PATCH bank field · denied by mock policy","Property/function authorization check; no state changed","critical"),
                ("HelpDeskr (SIMULATION)","demo-readonly-role","GET ticket TKT-48213 · denied by mock policy","Object authorization check; synthetic denial","high"),
            ],
            "injection-probes": [
                ("WAF (SIMULATION)","demo-client","input pattern flagged · SQL-like marker","Detection-only string; never executed or sent to a database","medium"),
                ("WAF (SIMULATION)","demo-client","input pattern flagged · script-like marker","Detection-only string; never rendered as HTML or executed","medium"),
            ],
            "rate-limit": [
                ("API Gateway (SIMULATION)","demo-client","bounded request burst · requests 1–5 accepted","Five synthetic events only; no load generated","medium"),
                ("API Gateway (SIMULATION)","demo-client","request 6 · mock rate limit returned 429","Rate-limit control demonstration; no service stress","high"),
            ],
            "ssrf-blocked": [
                ("API Gateway (SIMULATION)","demo-client","URL validation · private metadata target rejected","SSRF pattern recorded as text only; no outbound request made","high"),
            ],
            "vendor-bank-change": [
                ("LedgerOne (SIMULATION)","sim-key-tb-07","GET vendor · V-0412 masked details","E18/E19 workflow context; synthetic request","medium"),
                ("LedgerOne (SIMULATION)","sim-key-tb-07","PATCH V-0412 bank field · ****4417 → ****9083","E18 req-5f61b0de8 · E19 chg-8b9888c39b pattern; synthetic mutation","critical"),
                ("LedgerOne (SIMULATION)","sim-key-tb-07","GET /v2/payments/scheduled · 15 records","E18 req-bb819dfe0c pattern; synthetic request","high"),
            ],
        }
        if scenario == "full-sequence":
            # This is a hypothesis replay, not a claim that these separate evidence
            # leads were one actor or one confirmed attack chain.
            sequence = ["ticket-search","ticket-exports","bluevault-reads","vendor-bank-change"]
            scenario_events = sum((scripts[x] for x in sequence), [])
        else:
            scenario_events = scripts.get(scenario)
        if not scenario_events:
            return self._send(400, json.dumps({"error":"unsupported synthetic scenario"}))
        attack_labels = {
            "ticket-search": ("Sensitive ticket discovery / credential hunting", "DET-APP-01 · sensitive terms followed by a ticket read"),
            "ticket-exports": ("Bulk data collection / export abuse", "DET-DATA-02 · export create-download-delete sequence"),
            "bluevault-reads": ("Sensitive file access via integration key", "DET-STOR-03 · repeated reads of finance-sensitive objects"),
            "sso-failures": ("Targeted password guessing / MFA failure", "DET-ID-01 · repeated failures for one identity"),
            "password-spray": ("Password-spray pattern", "DET-ID-02 · failures distributed across identities"),
            "authorization-probes": ("Broken object / function authorization probes", "DET-API-01 · denied cross-object and privileged-operation checks"),
            "injection-probes": ("Injection indicators · detection-only", "DET-WEB-01 · harmless marker strings flagged by mock WAF"),
            "rate-limit": ("Rate-limit control exercise · bounded", "DET-API-04 · synthetic threshold crossing and mock 429"),
            "ssrf-blocked": ("SSRF pattern · blocked before request", "DET-API-07 · private-metadata target rejected by mock validation"),
            "vendor-bank-change": ("Integration credential misuse / unauthorized change pattern", "DET-FIN-01 · sensitive vendor bank-field PATCH; verify approval"),
            "full-sequence": ("Multi-system hypothesis replay · unproven chain", "DET-CORR-01 · correlate related events; separate leads remain unlinked"),
        }
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        source_address = self.client_address[0]
        generated=[]
        for i,step in enumerate(scenario_events,1):
            if not isinstance(step, (list, tuple)) or len(step) != 5:
                return self._send(500, json.dumps({"error":f"invalid scenario definition at step {i}; expected five fields"}))
            system,actor,event,evidence,severity = step
            row_scenario = scenario
            if scenario == "full-sequence":
                if system.startswith("HelpDeskr") and "export." in event: row_scenario = "ticket-exports"
                elif system.startswith("HelpDeskr"): row_scenario = "ticket-search"
                elif system.startswith("BlueVault"): row_scenario = "bluevault-reads"
                elif system.startswith("LedgerOne"): row_scenario = "vendor-bank-change"
            row_attack_type, row_detection_rule = attack_labels[row_scenario]
            event_lower = event.lower()
            if "denied" in event_lower: outcome = "denied · mock policy"
            elif "flagged" in event_lower: outcome = "flagged · detection-only"
            elif "429" in event_lower: outcome = "429 · mock rate limit"
            elif "rejected" in event_lower: outcome = "blocked · mock validation"
            elif "failed" in event_lower or "bad password" in event_lower: outcome = "failure · synthetic"
            elif "patch" in event_lower: outcome = "200 · mock-only mutation"
            else: outcome = "recorded · synthetic"
            generated.append({"time":stamp,"system":system,"actor":actor,"source":source_address,"event":f"Step {i:02d} · {event}","result":outcome,"evidence":"SIMULATION only · "+evidence,"severity":severity,"attack_type":row_attack_type,"detection_rule":row_detection_rule,"priority_reason":("Critical triage label: sensitive finance mutation in the mock; validate approval and payment outcome" if severity=="critical" else "High triage label: sensitive access or identity pattern; investigate the matching synthetic trace" if severity=="high" else "Medium triage label: detection exercise only; inspect context and control response"),"step":i,"scenario":scenario})
        if scenario in ("ticket-exports","full-sequence"):
            STATE["sim_counts"]["helpdesk_exports"] += 3
        if scenario in ("bluevault-reads","full-sequence"):
            STATE["sim_counts"]["bluevault_reads"] += 3
        if scenario=="sso-failures":
            STATE["sim_counts"]["sso_failures"] += 3
        if scenario in ("vendor-bank-change","full-sequence"):
            STATE["scenario_changed"] = True
            STATE["bank_account"] = "****9083"
        STATE["events"] = generated + STATE["events"]
        STATE["events"].insert(0,{"time":stamp,"system":"SIEM (SIMULATION)","actor":"local demo correlation","source":source_address,"event":f"Scenario recorded: {scenario}","result":f"{len(generated)} synthetic events added","evidence":"SIMULATION only · generated demo record, not original case evidence","severity":"info","priority_reason":"Audit marker only; no incident attribution"})
        return self._send(200, json.dumps({"ok":True,"scenario":scenario,"generated":generated,"state":STATE}))

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Harbor & Finch synthetic local simulation")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address; use 0.0.0.0 only for a trusted LAN demo")
    args = parser.parse_args()
    print(f"Harbor & Finch simulation available at http://127.0.0.1:{PORT}")
    if args.host == "0.0.0.0":
        addresses = sorted({item[4][0] for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET) if not item[4][0].startswith("127.")})
        for address in addresses:
            print(f"Other devices on this trusted LAN: http://{address}:{PORT}")
        print("LAN mode is unauthenticated synthetic demo access. Do not expose this port to the internet or an untrusted network.")
    print("Synthetic demo only. Ctrl+C to stop.")
    ThreadingHTTPServer((args.host, PORT), Handler).serve_forever()
