# S.C.Y.T.H.E. Proof Pack

## Purpose and boundary

S.C.Y.T.H.E. (Synthetic Credential Yield Trace Hijack Engine) is a local prototype for demonstrating attack-pattern telemetry and SIEM triage in an authorized synthetic company environment. It does not connect to Harbor & Finch, TallyBridge, real accounts, real credentials, or external hosts. The service uses in-memory mock state. Original evidence files are not imported or modified by the demo.

## Reproduction steps

1. Use Windows with Python 3.10 or later. No third-party Python packages or Node.js are required.
2. Open this `demo` folder and run `start_demo.bat`. Keep the server terminal open.
3. Open `http://127.0.0.1:8765/attacker.html` for the attack simulator and `http://127.0.0.1:8765/` for the company system. Do not open the HTML files directly from Explorer.
4. Open SIEM before running a scenario. It should show zero simulated detections; seeded case records are available under **All Logs**.
5. Run one scenario from the simulator. The generated trace should appear in the attack page, relevant department view, Logs, and SIEM after its shared state refreshes. The SIEM shows only generated simulation events, ranked Critical → High → Medium → Info.
6. Use **Reset company simulation** or the SIEM reset control. Generated events should clear, the mock bank value should return to `****4417`, and seeded evidence excerpts should remain.

For a two-computer demonstration on one trusted private LAN, run `start_demo_lan.bat` on the host and use its printed LAN URL on both devices. LAN mode has no authentication; do not expose or port-forward it to the internet. Full instructions and scenario descriptions are in `README.md` and `SETUP_AND_FLOW.md`.

## Inputs and formats

- Interactive input: one JSON object with a supported scenario name, for example `{"scenario":"ticket-exports"}`, sent by POST to `/api/simulator/action`.
- Supported scenarios: `ticket-search`, `ticket-exports`, `bluevault-reads`, `sso-failures`, `password-spray`, `authorization-probes`, `injection-probes`, `rate-limit`, `ssrf-blocked`, `vendor-bank-change`, and `full-sequence`.
- Evidence shown in the company console: selected, curated excerpts embedded in the mock service, with original evidence IDs and record IDs where available. The prototype does not accept or parse the original CSV/PDF/XLSX files as runtime input.
- Output: JSON event objects shared in memory by the company pages; generated rows are explicitly labeled `SIMULATION`.

## Results on supplied case material

The prototype seeds selected evidence excerpts from these records: E01 (LedgerOne API), E02 (HelpDeskr audit), E03 (SSO), E05 (BlueVault), E18 (LedgerOne API, 1–7 Sep), and E19 (vendor changes). Supporting context in the interface includes E04 (integration register), E06 (export billing), E13 (support chat), E14 (staff roster), E17 (indicator list), E20 (saved public records), plus case working-hour and payment-schedule facts. Examples displayed include the HelpDeskr search/read (`evt-43137d98e2`, `evt-20d941e9bc`), Rohan Menon’s post-termination sign-in (`sso-bb8ab61e08`), A. Kapoor’s three failed attempts (`sso-74805f5dd1`, `sso-5e1305b0b4`, `sso-562f41d2b5`), and the LedgerOne bank-field change (`req-5f61b0de8`, `chg-8b9888c39b`). These are selected excerpts, not a complete ingestion of the evidence bundle.

Important interpretation limits preserved in the UI: E02 is tenant-local time; E05's clock is unsynchronized and some source addresses are absent; E17's listed indicators do not all match observed LedgerOne fields; the case does not identify the operator of the bank-field change or establish a completed payment. Case records remain historical context, not newly generated SIEM alerts.

## Functional checks performed

The scenario endpoint handler was exercised directly without opening a network listener. All 11 supported scenarios returned generated events, including 12 events for `full-sequence`. Each run preserved the seeded case rows. Reset cleared simulation events and restored the masked bank field. An unsupported scenario was rejected with HTTP-equivalent status 400. Python compilation and JavaScript syntax checks completed successfully.

The local HTTP/browser round trip and two-device LAN flow were not independently exercised in this check environment because local socket access was blocked. The supplied UI's polling path requests `/api/state` every 2.5 seconds; the live browser sync behavior should therefore be demonstrated on the team's Windows setup. The team reports the prototype opens and runs locally.

## Errors, false alarms, and missed detections

- **Current correction:** the SIEM previously mixed pre-seeded high/critical case rows with scenario-generated rows, making it look as if attacks had already been run. The queue now filters to generated simulation rows only; historical evidence remains under All Logs. Counts and priorities are computed from those generated rows.
- **Expected false positives:** the scenarios use fixed demonstration severities and simplified rules. A high or critical label indicates a teaching/triage priority, not a validated malicious verdict. Legitimate sync activity, repeated failed sign-ins, or an approved vendor update could resemble suspicious behavior.
- **Potential missed detections:** the SIEM uses curated sample rows and hard-coded demonstration rules; it does not ingest all 109,428 case events, correlate every clock or identity variant, or model production network controls. It cannot determine which person used an IP, whether a secret was copied, whether access was authorized, or whether money moved.
- **Simulation coverage:** authorization probes are denied; injection strings are detection-only; the rate-limit scenario emits a mock 429 without load; SSRF-like input is rejected without an outbound request. These are pattern demonstrations, not executable penetration tests.

## Known limitations

The prototype is an in-memory mock and loses generated state on reset or server restart. Department views contain a small synthetic sample. It is not a production SIEM, detection engine, vulnerability scanner, or forensic acquisition tool. The full sequence is a hypothesis replay assembled from separate evidence patterns; it does not prove a single actor, credential path, or incident chain. No real payment, file transfer, authentication, or exploit is performed.
