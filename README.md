# Relay | Incident response agent

Relay accepts live alerts and operator reports, investigates them in the background, and records how responders restored service. Each incident has a persistent timeline. The dashboard shows Hindsight's assessment, recalled evidence, earlier failures and runbook results. Relay never runs commands against your infrastructure.

## Run the service

Use Python 3.12 and a local persistent disk. Start from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export RELAY_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export RELAY_WEBHOOK_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
# Set HINDSIGHT_URL, HINDSIGHT_BANK and HINDSIGHT_API_KEY before starting for AI analysis.
python agent.py
```

Visitors open http://127.0.0.1:8080 directly. Guest incidents live in browser storage shared by that browser profile. Clear them before leaving a shared device. For server incidents and Hindsight open http://127.0.0.1:8080/?operator and use the value of RELAY_TOKEN to unlock the workspace. Store tokens in a secret manager for restarts. The service starts empty. No records are loaded from the previous JSON prototype.

## Configure Hindsight

Create a dedicated [Hindsight](https://hindsight.vectorize.io/) bank for this database. Set HINDSIGHT_URL to the API base URL for your instance, HINDSIGHT_BANK to the bank ID and HINDSIGHT_API_KEY to the server-side credential when required. Restart after changing settings. Never place secrets in the repository.

- Recall retrieves related incident evidence. Reflect uses it with current symptoms and action history to suggest diagnostic checks, recovery options, verification and escalation.
- Retain writes each outcome with a stable document ID. Failed requests retry after 60 seconds. Queued work persists across restarts. Verify the unsynced count reaches zero and inspect retained outcomes in your bank. Indexing may lag. Click Reassess to refresh open cases.
- Without a URL, Relay ranks local records and queues them for later synchronization. **Enabling Hindsight sends previously queued records and new incident data to that instance.** Sanitize all reports and alert annotations first. Use a separate database for data that must remain local.

## Workflow

Open an incident. Review the evidence with the service owner before making changes. Record each attempted runbook, its outcome, cause and verification details. A failed action keeps the incident open and triggers another investigation. Verified recovery closes it. Automated recovery notifications alone do not confirm the cause.

Local ranking uses the 20 closest same-service attempts with overlapping symptom tokens, ordered by Jaccard similarity. A runbook needs more successes than failures. Relay ranks eligible runbooks by (wins + 1) / (attempts + 2) and excludes actions already failed on this incident. These counts are historical evidence. Independently verify all AI suggestions.

## Connect Prometheus Alertmanager

Add this receiver to your Alertmanager configuration and route the relevant alerts to relay. Use an internal HTTPS reverse proxy reachable by Alertmanager. Store the RELAY_WEBHOOK_TOKEN value in the credentials file on the Alertmanager host. If unset, the webhook requires the full operator token.

```yaml
receivers:
  - name: relay
    webhook_configs:
      - url: https://relay.example.org/alertmanager
        send_resolved: false
        max_alerts: 100
        http_config:
          authorization:
            type: Bearer
            credentials_file: /etc/alertmanager/relay-token
```

Firing alerts are deduplicated by fingerprint and startsAt. Supply service (or job), severity and alertname labels plus summary and description annotations. Keep groups within 100 alerts to prevent truncation.

## Operator API

All endpoints below require Authorization with Bearer RELAY_TOKEN. Use application/json for POST requests.

```sh
curl -fsS http://127.0.0.1:8080/incidents \
  -H "Authorization: Bearer $RELAY_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"service":"payments","symptoms":"Connection pool exhausted","severity":"critical"}'
```

| Method | Path | Purpose |
|---|---|---|
| GET | /incidents | Latest 50 records, paginate with ?before=ID |
| GET | /incidents/{id} | Plan, status and timeline |
| POST | /incidents/{id}/reassess | Queue another investigation |
| POST | /incidents/{id}/attempts | Submit runbook, steps, cause (strings) and worked (boolean) |

## Operations and testing

Run one process per database. RELAY_DB defaults to relay.sqlite3. Back up with SQLite's backup API. The worker polls every second and processes jobs serially. PORT defaults to 8080 and RELAY_HOST to loopback. Use a supervised process, restrictive filesystem permissions, encrypted storage and a private TLS proxy with request size and rate limits. This is a shared-token, single-team service without per-user audit attribution or high availability.

Run `python -m unittest` against temporary databases. Tests simulate Hindsight outages and recovery. Check real provider access separately before relying on AI results.

## Render deployment

[Open the Render Blueprint](https://render.com/deploy?repo=https://github.com/shivasangeeth12/relay-incident-agent). The default free service uses temporary storage. Restarts, spin-downs and redeployments can erase incidents and queued outcomes. For persistent storage choose render-persistent.yaml instead, which incurs charges. Set HINDSIGHT_URL and HINDSIGHT_API_KEY in Render’s Environment settings to enable AI memory. Use a dedicated relay-incidents bank. Retrieve the generated RELAY_TOKEN from the service's environment to unlock the dashboard. Keep it private. The /health endpoint checks database access only. Confirm Hindsight separately by recording a sanitized recovery, waiting for synchronization and investigating a related case.

[See the incident walkthrough and pitch](docs/README.md)
