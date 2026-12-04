import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from src.overlap import INDIA, open_for_meeting


class OfficeHoursTests(unittest.TestCase):
    def check_slot(self, day, hour, minute, city):
        from datetime import timedelta
        start = datetime(2025, *day, hour, minute, tzinfo=INDIA)
        zone = ZoneInfo(city)
        return open_for_meeting(start.astimezone(zone),
                                (start + timedelta(minutes=30)).astimezone(zone))

    def test_london_season_changes_result(self):
        self.assertFalse(self.check_slot((1, 6), 14, 0, "Europe/London"))
        self.assertTrue(self.check_slot((7, 7), 14, 0, "Europe/London"))

    def test_end_at_closing_time(self):
        self.assertTrue(self.check_slot((1, 6), 14, 30, "Asia/Singapore"))
        self.assertFalse(self.check_slot((1, 6), 14, 45, "Asia/Singapore"))

    def test_weekend(self):
        self.assertFalse(self.check_slot((1, 5), 14, 30, "Asia/Singapore"))
