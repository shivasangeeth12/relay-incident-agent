import tempfile, unittest
from unittest.mock import Mock
from fastapi.testclient import TestClient
import agent as a


class Test(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        a.DB = tmp.name + "/db"
        a.TOKEN = "x" * 32
        a.client = None
        a.init()
        self.api = TestClient(a.app, headers={"Authorization": "Bearer " + a.TOKEN})
        self.data = {"service": "billing", "symptoms": "connection pool exhausted"}
        self.fix = {
            "runbook": "rollback",
            "steps": "verify latency",
            "cause": "leak",
            "worked": True,
        }

    def open(self):
        return self.api.post("/incidents", json=self.data).json()["id"]

    def test_auth(self):
        self.assertEqual(TestClient(a.app).get("/incidents").status_code, 401)
        self.assertEqual(self.api.post("/incidents", json={}).status_code, 422)

    def test_learn(self):
        self.open()
        self.api.post("/incidents/1/attempts", json=self.fix)
        self.assertEqual(
            self.api.post("/incidents/1/attempts", json=self.fix).status_code, 409
        )
        a.init()
        self.open()
        a.process()
        self.assertEqual(a.detail(2)["plan"]["pick"]["runbook"], "rollback")
        self.api.post("/incidents/2/attempts", json=dict(self.fix, worked=False))
        a.process()
        self.assertIsNone(a.detail(2)["plan"]["pick"])
        self.assertFalse(a.detail(2)["closed"])

    def test_webhook(self):
        alert = dict(
            status="firing",
            labels={"service": "shop"},
            fingerprint="abc",
            startsAt="2026-01-01T00:00:00Z",
        )
        for _ in range(2):
            self.assertEqual(
                self.api.post("/alertmanager", json={"alerts": [alert]}).json()["ids"],
                [1],
            )
        self.assertEqual(len(a.listing()["items"]), 1)

    def test_recovery(self):
        self.open()
        self.api.post("/incidents/1/attempts", json=self.fix)
        self.open()
        a.client = Mock()
        a.client.retain.side_effect = TimeoutError
        a.client.recall.side_effect = TimeoutError
        a.process()
        self.assertTrue(a.detail(2)["retry"])
        self.assertEqual(a.listing()["waiting"], 1)
        with a.db() as c:
            c.execute("UPDATE attempts SET retry=0")
            c.execute("UPDATE incidents SET retry=0")
        a.client.retain.side_effect = a.client.recall.side_effect = None
        a.client.recall.return_value.results = [Mock(text="leak")]
        a.client.reflect.return_value.text = "Check latency"
        a.process()
        self.assertEqual(a.listing()["waiting"], 0)
        self.assertEqual(a.detail(2)["plan"]["advice"], "Check latency")

class MemoryCheck(unittest.TestCase):
    def test_bank_probe(self):
        from unittest.mock import patch
        with patch.object(a, "client") as sdk:
            sdk.get_bank_config.return_value = {}
            self.assertEqual(a.check_memory(), "connected")
            sdk.get_bank_config.assert_called_once_with(bank_id=a.BANK)
            sdk.get_bank_config.side_effect = TimeoutError("private")
            self.assertEqual(a.check_memory(), "connection failed")
            sdk.retain.assert_not_called()
