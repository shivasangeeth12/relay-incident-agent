# What happens when yesterday's incident fix fails today?

A payment service slows down after a database migration. Someone on call remembers a similar outage. Was the fix a rollback, a new index, or a change to the connection pool? Finding the right post-mortem takes time, and a familiar symptom can have a different cause.

Relay gives the responder a way to check that memory. A report can come from an operator or Prometheus Alertmanager. Each attempted fix gets an outcome, and the incident stays open until a responder verifies recovery.

In a synthetic test, the first responder restored a missing lookup index and confirmed that latency returned to baseline. When the same symptoms came back, Relay surfaced that runbook and linked to the first case. The result showed one success in one attempt. That small sample matters. The second responder found the index already present. Recording the failure changed the count to one success in two attempts. Relay withdrew the local recommendation and kept the case open.

The next challenge is vocabulary. One report might mention database latency while another says card transactions stalled. Relay integrates Hindsight to retain outcomes, recall related evidence and generate a proposed investigation. The dashboard separates that assessment from local runbook counts. If Hindsight is unavailable, the service keeps a local record and retries synchronization.

The walkthrough demonstrates the browser feedback loop. Relay’s deployed operator service successfully accessed the Hindsight bank. Testing storage, retrieval and reflection together against that bank remains an open step. A useful next test is to give responders paraphrased alerts and measure how long it takes them to identify a relevant diagnostic check. The team should also count how often responders repeat a failed action.

Source and walkthrough: https://github.com/shivasangeeth12/relay-incident-agent

