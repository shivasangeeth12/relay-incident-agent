"""Opt-in test. Writes synthetic incidents to a dedicated test bank."""
import os
import secrets
import time
from hindsight_client import Hindsight

def verify(client, bank):
    marker = 'relaycheck' + secrets.token_hex(5)
    client.retain(bank_id=bank, document_id=marker, content=(
        f"For the synthetic {marker} service, a migration removed a database index. "
        "Restoring the missing index resolved payment timeouts. "
        "Increasing replicas did not help."))
    question = f"What fixed slow payments in the {marker} service?"
    for _ in range(12):
        facts = client.recall(bank_id=bank, query=question, max_tokens=1000).results
        if any(marker in f.text.lower() for f in facts):
            break
        time.sleep(5)
    else:
        raise RuntimeError("No matching evidence recalled within the polling window.")
    reply = client.reflect(bank_id=bank, query=question).text.lower()
    if 'index' not in reply:
        raise RuntimeError("Reflection did not mention the known index fix.")
    print("Verified retain, marker-specific recall and reflection mentioning the index.")

if __name__ == '__main__':
    url = os.getenv('HINDSIGHT_URL')
    bank = os.getenv('HINDSIGHT_TEST_BANK')
    if not url or not bank or bank == os.getenv('HINDSIGHT_BANK','relay-incidents'):
        raise SystemExit("Set HINDSIGHT_URL and a separate HINDSIGHT_TEST_BANK.")
    try:
        verify(Hindsight(base_url=url,api_key=os.getenv('HINDSIGHT_API_KEY'),timeout=45),bank)
    except Exception as error:
        raise SystemExit(f"Verification failed ({type(error).__name__}). Check bank, indexing and provider settings.") from None
