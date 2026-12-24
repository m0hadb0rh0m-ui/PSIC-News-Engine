import unittest
from unittest.mock import patch
import monitor

class MonitorTests(unittest.TestCase):
    @patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN":"test","TELEGRAM_REVIEW_CHAT_ID":"123","RELIEFWEB_APPNAME":""}, clear=True)
    @patch("monitor.request")
    def test_missing_source(self, request):
        monitor.main()
        self.assertEqual(request.call_count, 1)
        self.assertEqual(request.call_args.args[1]["chat_id"], "123")

    @patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN":"test","TELEGRAM_REVIEW_CHAT_ID":"@public"}, clear=True)
    @patch("monitor.request")
    def test_public_destination_rejected(self, request):
        with self.assertRaises(ValueError):
            monitor.main()
        request.assert_not_called()

if __name__ == "__main__":
    unittest.main()
