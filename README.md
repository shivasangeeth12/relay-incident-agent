# Relay — incident response agent

Use Python 3.10+ in this directory. Run `python agent.py --demo` and open http://127.0.0.1:8080. No dependencies are needed for the offline demo. Omit --demo for a blank log. Demo records are added only when the database file is absent.

## One-minute walkthrough

1. Investigate Checkout with “503 database pool exhausted”. Expand matching records. Pool recovery succeeded twice. Scaling increased database pressure.
2. Investigate Search with “index lag”. Observe the lack of evidence.
3. Expand Record a post-mortem. Enter “stalled consumer”, “Consumer recovery”, and “Inspect consumer offsets, request owner restart, verify lag drains”. Save as resolved. Relay immediately reassesses the same symptoms.
4. Repeat with a failed outcome for the same runbook. A tie removes the local recommendation. Restart to verify persistence.

## Enable Hindsight AI

Create a dedicated bank in Hindsight. With a fresh database, run the following in a POSIX shell, replacing the URL and bank with your instance values. Supply HINDSIGHT_API_KEY via your environment for hosted use.

```sh
python -m pip install -r requirements.txt
export HINDSIGHT_URL=http://localhost:8888
export HINDSIGHT_BANK=relay-demo
export RELAY_DB=connected.json
python agent.py --demo
```

Connected mode sends incident details to the configured service. Use sanitized data. Each post-mortem is retained under a unique document ID. Recall retrieves semantic evidence, including cases with different wording. Reflect uses this evidence to generate a hypothesis, checks, cautions and verification guidance. Review the assessment alongside the recalled facts. Indexing may take time. Offline records are not automatically backfilled. Keep each bank paired with its own local file.

Local ranking uses symptom token overlap (Jaccard) plus 0.35 for matching services. The ten closest overlapping records vote by exact runbook name. A strict majority of successes is required, then (successes + 1)/(attempts + 2) ranks candidates. These are historical counts, not predictions. Cross-service matches require extra review.

## Verification and scope

Run `python -m unittest`. Hindsight calls are mocked in tests. For a live check, confirm the Hindsight indicator, inspect the bank for retained cases and check the assessment and evidence after a query.

Local single-user prototype. No authentication, encrypted storage or automated remediation. Keep it on loopback. Treat all generated and recorded advice as untrusted. Confirm diagnosis, permissions and rollback plans before acting. A remote write and local save are not transactional. Check both stores before retrying interrupted saves. Keep incident files and credentials out of version control.
