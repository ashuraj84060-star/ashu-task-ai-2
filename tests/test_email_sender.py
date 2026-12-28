import unittest
from automation.gmail_client import GmailClient
from automation.email_sender import send_email

class EmailSafetyTests(unittest.TestCase):
    def test_send_requires_approval(self):
        client = GmailClient(credentials={"configured": True})
        with self.assertRaises(PermissionError):
            send_email(client, "person@example.com", "Hello", "Body", approved=False)

if __name__ == "__main__":
    unittest.main()
