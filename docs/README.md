# Relay | Hackathon presentation kit

[Open Relay](https://relay-incident-agent-jkuv.onrender.com/) · [Captioned video](relay.mp4) · [Pitch slides](pitch.pdf) · [Article](article.md) · [LinkedIn draft](linkedin.md) · [Cloud verification](verification.md)

## One-minute walkthrough

Use a fresh browser profile. Select **Try an example** and **Investigate incident**. Explain the checks Relay offers when there is no previous fix.

Enter **Restore the checkout index** as the action, choose verified recovery, and explain that a migration removed the index. Record how you verified checkout times returned to normal. Save the outcome.

Choose **Investigate a similar issue** and submit it again. Point to incident #1 and the one successful attempt. Record the same action as unsuccessful this time because the index is already present. Show that Relay withdraws the suggestion while keeping case #2 open.

## Questions from judges

**Why store failures?** A record of successful fixes alone hides repeated failures. Relay shows the denominator and excludes a fix that failed on the current case.

**How does it rank a fix?** It compares symptoms within the same service using the fraction of words shared across both reports. It considers up to 20 matching attempts. A strict majority must succeed. Adding one success and one failure to the ranking calculation reduces the advantage of tiny samples.

**Where is the AI?** The operator workflow uses Hindsight to retain outcomes, recall related evidence and reflect on possible causes and checks. The public visitor walkthrough uses local rules. The deployed startup check confirmed bank access. A live write, retrieval and reflection test is still outstanding.

**Can Relay change production?** No. Responders verify the diagnosis, get approval for changes and confirm recovery.

**What protects data?** Visitor data stays in the browser profile and is visible to others using that profile. Operator endpoints require a token. Use sanitized incident records. The free host can lose SQLite history and pending jobs during restarts.

**How would you measure impact?** Compare time to the first relevant check, repeated failed actions and verified recovery time across similar incidents with and without memory. We have no measured production improvement yet.

**How did you use Band?** We created an Express team room and submitted a repository review request. A runtime startup error blocked the review. No findings are attributed to Band.
