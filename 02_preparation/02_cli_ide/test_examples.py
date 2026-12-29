import unittest
from unittest.mock import patch

from fixed_game import module
from guess_number import hint


class ExampleTests(unittest.TestCase):
    def test_comparison(self):
        for guess, expected in [(1, 'больше'), (42, 'Угадали'), (100, 'меньше')]:
            self.assertIn(expected, hint(42, guess))

    @patch('builtins.print')
    def test_sum(self, _):
        with patch('builtins.input', return_value='mid'), patch.object(module, 'get_mid_attack', return_value=20):
            self.assertEqual(module.get_user_attack(), 100)

    def test_boundary(self):
        self.assertTrue(module.compare_valumes(100, 110))
        self.assertFalse(module.compare_valumes(100, 89))

    @patch('builtins.print')
    def test_replay(self, _):
        for answer, expected in [('y', True), ('n', False), ('N', False)]:
            with patch('builtins.input', side_effect=['mid'] * 5 + [answer]):
                self.assertIs(module.run_game(), expected)


if __name__ == '__main__':
    unittest.main()
