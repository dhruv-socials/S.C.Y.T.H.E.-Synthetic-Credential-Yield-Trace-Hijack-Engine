# Setup and demo flow

## Start the company system

1. Install Python 3.10 or newer. The demo uses Python's standard library; no Node.js or package installation is needed.
2. Double-click `start_demo.bat` in this folder. It opens a server terminal and launches the attack simulator in your browser.
3. Keep the server terminal open while using the demo. The simulator checks `/api/health` and shows an offline message if it cannot contact the local service.
4. The company system is at `http://127.0.0.1:8765`; the simulator is at `http://127.0.0.1:8765/attacker.html`. Do not open `attacker.html` directly from File Explorer.
5. Press `Ctrl+C` in the server terminal to stop the demo.

The server listens on localhost only. It does not contact any external host.

## Company-system tour

Use the left navigation to open each fictional tool separately:

- Finance / LedgerOne
- Support / HelpDeskr
- Shared files / BlueVault
- Identity / SSO and HR
- Integrations
- Operations
- SIEM alerts
- Searchable log excerpts

The UI is a compact case dashboard, based on the supplied case facts. Values are synthetic or masked. Each log excerpt keeps its original evidence ID. The app does not load or change the original evidence files.

## Attack simulator connection

The attack simulator is a separate page and communicates with this company-system mock through one local endpoint. It is a controlled hypothesis replay, not an exploit and not a claim that all evidence leads share one operator:

```text
Simulator --HTTP POST--> http://127.0.0.1:8765/api/simulator/action
                              |
                              +--> mock HelpDeskr / BlueVault / SSO / LedgerOne events
                              +--> matching department views update
                              +--> SIEM ranks alerts; Logs show the audit trail
```

The mock endpoint accepts only named scenarios: `ticket-search`, `ticket-exports`, `bluevault-reads`, `sso-failures`, `vendor-bank-change`, and `full-sequence`. It accepts no arbitrary command, host, vendor, credential, or payload. The first five create individual synthetic events. The vendor-bank-change scenario (also included in full-sequence) changes only the masked synthetic V-0412 value from `****4417` to `****9083`. BlueVault events contain filenames only. SSO events are failed attempts only. The full replay sequences HelpDeskr discovery and exports, BlueVault reads, and LedgerOne vendor-change/payment lookup; it leaves Aditi's failed sign-ins as a separate scenario because the case does not prove a relationship. All generated records are labeled `SIMULATION`.

The SIEM is a new demo tool, not a tool shown as present in the case environment. It orders events Critical → High → Medium → Info and gives a short triage reason. A priority is a demonstration assessment, not a finding that an event was malicious or detected at the time.

Opening `/api/simulator/action` in a browser uses GET, so it displays endpoint instructions rather than running a scenario. Use the attack-page buttons to send POST requests. Each run returns the generated event list on the simulator page; navigate to the matching company tool, SIEM, or Logs to see shared state. “Failed to fetch” means the page cannot reach the local server; start it with `start_demo.bat` and use the localhost URL.

To restore the demo state, use **Reset simulation** in SIEM, or run this in PowerShell while the server is active: `Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8765/api/reset`. Typing that URL into a browser address bar uses GET and does not reset. Open the attack site at `http://127.0.0.1:8765/attacker.html`.

If the page opens but a replay fails, stop the server with `Ctrl+C` in its terminal and rerun `start_demo.bat` to load the latest code. Leave the server terminal open while replaying.

## Suggested live demonstration

1. Show the separate company department tools and explain that the original case company had no SIEM in the supplied system inventory.
2. Review seeded case events, their evidence IDs, and limitations in Logs/SIEM.
3. Open the simulator and run the hypothesis replay. Show generated ticket searches/reads and export actions, masked BlueVault file reads, then the mock LedgerOne field change and scheduled-payment lookup.
4. Open each matching department view, then SIEM and Logs. Point out the SIMULATION labels and priority reason.
5. Run Aditi's failed-sign-in scenario separately. Explain that it is a separate lead, not proven to be part of the integration sequence. The case confirms a bank-field change but not the operator, authorization, fraud, or payment outcome.
