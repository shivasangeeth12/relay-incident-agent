import unittest,tempfile
from pathlib import Path
from unittest.mock import Mock
import agent as a

class Test(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        a.db=Path(tmp.name)/"test.json"
        a.client=None
        self.row=dict(zip(a.fields,a.samples[0]))

    def test_learning(self):
        self.assertIsNone(a.investigate(self.row)['pick'])
        a.save(self.row)
        self.assertEqual(a.investigate(self.row)['pick']['runbook'],'Pool recovery')
        a.save(dict(self.row,worked=False))
        self.assertIsNone(a.investigate(self.row)['pick'])
        self.assertFalse(a.investigate(dict(self.row,symptoms='disk full'))['cases'])

    def test_hindsight(self):
        a.client=Mock()
        a.client.recall.return_value.results=[Mock(text='connection leak')]
        a.client.reflect.return_value.text='inspect pool'
        a.save(self.row)
        a.client.retain.assert_called_once()
        self.assertEqual(a.investigate(self.row)['advice'],'inspect pool')

    def test_invalid(self):
        with self.assertRaises(ValueError):
            a.save(dict(self.row, cause=''))
