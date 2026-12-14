import os
import tempfile
import unittest

from generator import GenerationConfig, generate_input, validate_config
from runner import execute_solution


class TestCoreSystem(unittest.TestCase):
    def test_generate_input_array_and_string(self):
        cfg = GenerationConfig(
            array_enabled=True,
            arr_len=4,
            arr_min=10,
            arr_max=20,
            string_enabled=True,
            str_min=3,
            str_max=6,
        )
        data = generate_input(cfg)
        parts = data.splitlines()
        self.assertEqual(len(parts), 3)
        self.assertEqual(parts[0], "4")
        arr = list(map(int, parts[1].split()))
        self.assertEqual(len(arr), 4)
        self.assertTrue(all(10 <= x <= 20 for x in arr))
        self.assertTrue(3 <= len(parts[2]) <= 6)

    def test_invalid_bounds_raise_error(self):
        cfg = GenerationConfig(array_enabled=True, arr_len=3, arr_min=50, arr_max=10)
        with self.assertRaises(ValueError):
            validate_config(cfg)

    def test_execute_python_solution_with_reference(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sol = os.path.join(tmpdir, "sol.py")
            ref = os.path.join(tmpdir, "ref.py")
            with open(sol, "w", encoding="utf-8") as f:
                f.write("import sys\nprint(len(sys.stdin.read().splitlines()))\n")
            with open(ref, "w", encoding="utf-8") as f:
                f.write("import sys\nprint(len(sys.stdin.read().splitlines()))\n")

            user_res, ref_res = execute_solution("Python", sol, "a\nb\n", ref_path=ref)
            self.assertEqual(user_res.stdout.strip(), "2")
            self.assertIsNotNone(ref_res)
            self.assertEqual(user_res.stdout.strip(), ref_res.stdout.strip())


if __name__ == "__main__":
    unittest.main()