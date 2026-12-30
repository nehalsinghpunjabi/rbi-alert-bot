import os
import unittest
from unittest.mock import patch

os.environ.setdefault("ALERT_EMAIL", "test@example.com")
os.environ.setdefault("GMAIL_APP_PASSWORD", "unused")

import rbi_email_bot as bot


def page(*ids: int) -> str:
    """The parts of RBI's page that matter: a menu link, then the index table."""
    rows = "".join(
        f'<tr><td><a class="link2" href="BS_CircularIndexDisplay.aspx?Id={i}">RBI/2026-27/{i}<br/>DOR.No.{i}</a></td>'
        f'<td align="center">29.12.2026</td><td>Department of Regulation</td><td>Circular {i}</td><td> </td></tr>'
        for i in ids
    )
    return f'<a href="#">Organisation &amp; Functions</a><table><tr><th>Number</th></tr>{rows}</table>'


class BotTest(unittest.TestCase):
    def setUp(self):
        bot.last_id = None

    def check(self, html: str, **mail):
        with patch.object(bot.requests, "get") as get, patch.object(bot, "send_email", **mail) as send:
            get.return_value.text = html
            bot.check_rbi()
        return send

    def test_reads_circulars_and_ignores_menu_links(self):
        newest = bot.parse_circulars(page(8, 9))[0]
        self.assertEqual((newest.id, newest.title, newest.date), (9, "Circular 9", "29.12.2026"))
        self.assertEqual(newest.link, "https://www.rbi.org.in/Scripts/BS_CircularIndexDisplay.aspx?Id=9")

    def test_first_check_and_unchanged_page_send_nothing(self):
        self.check(page(9, 8)).assert_not_called()
        self.check(page(9, 8)).assert_not_called()

    def test_reports_every_new_circular_once(self):
        self.check(page(9))
        subject, message = self.check(page(11, 10, 9)).call_args.args
        self.assertIn("2 new", subject)
        self.assertIn("Circular 11", message)
        self.assertIn("Circular 10", message)
        self.assertNotIn("Circular 9", message)
        self.check(page(11, 10, 9)).assert_not_called()

    def test_empty_page_keeps_the_baseline(self):
        self.check(page(9))
        self.check(page()).assert_not_called()
        self.check(page(10, 9)).assert_called_once()

    def test_failed_email_is_tried_again(self):
        self.check(page(9))
        with self.assertRaises(OSError):
            self.check(page(10, 9), side_effect=OSError("offline"))
        self.check(page(10, 9)).assert_called_once()


if __name__ == "__main__":
    unittest.main()
