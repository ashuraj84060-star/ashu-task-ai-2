import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from automation import lead_store

class LeadStoreTests(unittest.TestCase):
    def test_database_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(lead_store, "DB_PATH", Path(tmp) / "test.db"):
                lead_store.init_db()
                lead_store.add_lead("Example Co", "https://example.com", "", "https://example.com/about", "test")
                self.assertEqual(lead_store.list_leads()[0]["name"], "Example Co")
                lead_store.create_campaign("Launch", "Test campaign")
                self.assertEqual(lead_store.list_campaigns()[0]["title"], "Launch")

if __name__ == "__main__":
    unittest.main()
