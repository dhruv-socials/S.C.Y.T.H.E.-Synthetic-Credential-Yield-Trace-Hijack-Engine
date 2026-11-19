# S.C.Y.T.H.E.

**Synthetic Credential Yield Trace Hijack Engine** is a local, evidence-led offensive attack simulator for the Harbor & Finch case study. It replays selected integration and identity activity as synthetic events, then shows how a demonstration SIEM could prioritize those events.

## What this demo does

The project has two connected pages:

- **Attack simulator:** sends named scenario requests to the local Python service and displays the generated steps.
- **Company system:** provides mock Finance/LedgerOne, Support/HelpDeskr, BlueVault, SSO/HR, Integrations, Operations, Logs, and a demonstration SIEM.

The local service stores mock state in memory. The vendor bank-field scenario changes only the masked V-0412 value in that mock state. Reset clears generated events and restores the original mock value.

## Important implementation boundary

This repository is a controlled mock, not a working exploit. It does **not** send a PATCH request to a real LedgerOne service, use a Flask database, authenticate with a real TallyBridge key, export real data, or contact any external host. Scenario buttons post a scenario name to this local app; the app generates clearly labeled `SIMULATION` events.

The case register identifies `key-tb-07` as a current LedgerOne credential with broad permissions. `key-tb-03` is the key marked legacy. The demo uses a mock actor label for simulation and does not test either credential.

The SIEM is a new project demonstration tool; the case file does not list a company SIEM. It sorts the selected case excerpts and synthetic events into a triage queue. This demonstrates a monitoring concept; it does not prove that the source systems failed to detect an attack, that a breach occurred, or that a payment was made.

## Run locally

Requirements: Python 3.10 or newer. The application uses Python's standard library; no package installation or Node.js is required.

1. On Windows, double-click `start_demo.bat`.
2. Keep the server terminal open.
3. The simulator opens at <http://127.0.0.1:8765/attacker.html>.
4. The company system is at <http://127.0.0.1:8765/>.

To start manually, open a terminal in this folder and run:

```powershell
python server.py
```

Then open the localhost URLs above. Do not open `attacker.html` directly from File Explorer; the pages need to be served by the local Python app so they can share mock state.

## Scenarios

| Scenario | Demo behavior | Case pattern |
|---|---|---|
| `ticket-search` | Synthetic credential-term searches and a TKT-48213 read | E02, E13 |
| `ticket-exports` | Synthetic export create, download, and delete sequence | E02 |
| `bluevault-reads` | Masked finance-document filename reads; no file contents | E05 |
| `sso-failures` | Three simulated failed sign-in steps; no authentication | E03 |
| `vendor-bank-change` | Updates the masked V-0412 field in mock memory and records synthetic API-shaped events | E18, E19 |
| `full-sequence` | Replays HelpDeskr → BlueVault → LedgerOne patterns as a hypothesis | E02, E05, E18, E19 |

The full sequence does not include Aditi's sign-in failures, which remain a separate case lead. The records do not prove that separate leads share an actor, credential path, or attack chain.

## Local API

- `GET /api/health` — local service status
- `GET /api/state` — current mock state
- `GET /api/simulator/action` — describes the endpoint and available scenarios
- `POST /api/simulator/action` with `{"scenario":"full-sequence"}` — runs a named synthetic scenario
- `POST /api/reset` — restores seeded mock state and clears generated activity

Opening a POST endpoint in the browser address bar sends GET, so it will not run a scenario or reset the state. Use the simulator buttons or a POST client. If the page opens but a replay fails, stop the server with `Ctrl+C` and restart `start_demo.bat` to load the current code.

## Case evidence and limitations

Seeded records are selected excerpts, not the complete source logs. Each record retains its evidence ID where available. Relevant case records include E01–E05, E13–E20. The case confirms a LedgerOne bank-field update but does not identify the human operator, establish fraud, or show a completed payment. E02 uses tenant-local time; BlueVault's clock is unsynchronized and some addresses are missing; the TallyBridge internal logs and full network ACL/routing map were not supplied.

All names, records, and values are presented as case-study material or masked mock data. Generated actions are visibly marked `SIMULATION`; original evidence files are not included or modified by this demo.
