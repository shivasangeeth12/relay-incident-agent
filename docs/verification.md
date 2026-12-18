# Verify memory before the live presentation

Use a disposable Hindsight bank with a separate ID. This test writes one synthetic payment incident per run and uses provider credits. It does not access visitor records.

1. Install requirements from the repository root. Set HINDSIGHT_URL and HINDSIGHT_API_KEY through your local secret manager. Set HINDSIGHT_TEST_BANK to the ID of your disposable bank.
2. Run `python verify_memory.py`. The test waits for recall to include a unique marker, then checks that reflection mentions the missing index. Check the returned facts in the Hindsight dashboard as well.
3. For the deployed service set HINDSIGHT_URL and HINDSIGHT_API_KEY under Render Environment. Keep HINDSIGHT_BANK set to the dedicated relay-incidents bank. Saving may redeploy the free service and erase local history.
4. Open [operator sign-in](https://relay-incident-agent-jkuv.onrender.com/?operator) privately with RELAY_TOKEN. Use synthetic reports. Record a verified recovery and wait until the unsynced count reaches zero. Check the bank and open a related incident to inspect the recalled facts.
5. For a recording, start after sign-in. Show the previous incident, a paraphrased alert, the matching Hindsight evidence and a failed attempt. Avoid showing credentials, private data or any live user reports.

The [public dashboard](https://relay-incident-agent-jkuv.onrender.com/) uses profile-local browser storage. It cannot verify server-side Hindsight access.
