from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest


def lesson(number):
    with redirect_stdout(StringIO()):
        return runpy.run_path(str(next(Path(__file__).parent.glob(f'{number}_*.py'))))


class VacationTests(unittest.TestCase):
    def test_distinct(self):
        scope = lesson('02')
        self.assertIsNot(scope['manager'], scope['developer'])

    def test_names(self):
        scope = lesson('03')
        self.assertNotEqual(scope['employee1'].first_name, scope['employee2'].first_name)

    def test_debit(self):
        self.assertEqual(lesson('04')['employee'].remaining_vacation_days, 21)

    def test_override(self):
        scope = lesson('07')
        self.assertEqual(scope['part_time_employee'].remaining_vacation_days, 14)
        self.assertEqual(scope['full_time_employee'].remaining_vacation_days, 28)

    def test_encapsulation(self):
        scope = lesson('09')
        full = scope['full_time_employee']
        part = scope['part_time_employee']
        self.assertEqual(full._FullTimeEmployee__get_vacation_salary(), 40000)
        self.assertEqual(part._employee_id, hash(part.first_name + part.second_name + part.gender))
        self.assertEqual(part.remaining_vacation_days, 11)
        self.assertEqual(full.remaining_vacation_days, 28)


if __name__ == '__main__':
    unittest.main()
