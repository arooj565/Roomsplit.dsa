import unittest
from datetime import date
from dates import parse_date, fmt_date


class TestDates(unittest.TestCase):
    def test_one_or_two_digit_day_and_month(self):
        self.assertEqual(parse_date('8-12-2026'), date(2026, 12, 8))
        self.assertEqual(parse_date('08-12-2026'), date(2026, 12, 8))
        self.assertEqual(parse_date('8-1-2026'), date(2026, 1, 8))
        self.assertEqual(parse_date('08-01-2026'), date(2026, 1, 8))

    def test_other_separators_and_spaces(self):
        self.assertEqual(parse_date('8/12/2026'), date(2026, 12, 8))
        self.assertEqual(parse_date('8.12.2026'), date(2026, 12, 8))
        self.assertEqual(parse_date('  8-12-2026  '), date(2026, 12, 8))

    def test_two_digit_year(self):
        self.assertEqual(parse_date('8-12-26'), date(2026, 12, 8))

    def test_invalid_dates_raise_valueerror(self):
        for bad in ['', 'hello', '8-12', '32-1-2026', '29-2-2027', '0-1-2026', '8-13-2026',
                    '2026-12-08', '8-12-2026-1']:
            with self.assertRaises(ValueError, msg=bad):
                parse_date(bad)

    def test_leap_day(self):
        self.assertEqual(parse_date('29-2-2028'), date(2028, 2, 29))

    def test_format(self):
        self.assertEqual(fmt_date(date(2026, 12, 8)), '08-12-2026')
        self.assertEqual(fmt_date(date(2026, 1, 5)), '05-01-2026')


if __name__ == '__main__':
    unittest.main()
