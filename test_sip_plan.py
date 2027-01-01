import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

import sip_plan as sp


class Case(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = sp.main(list(args))
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 2
        return code, out.getvalue(), err.getvalue()

    def project(self, *extra):
        return self.run_cli("project", "--monthly", "5000", "--years", "10", "--return", "12", *extra)


class TestMath(Case):
    def test_one_year_hand_computed(self):
        corpus, invested = sp.project(100000, 1, 1200)
        self.assertEqual(invested, 1200000)
        self.assertEqual(corpus, 1280933)

    def test_no_return_is_just_the_money_in(self):
        corpus, invested = sp.project(100000, 2, 0)
        self.assertEqual(corpus, invested)
        self.assertEqual(invested, 2400000)

    def test_today_money_discounts(self):
        self.assertEqual(sp.today_money(10000000, 10, 600), 5583948)

    def test_step_up_raises_the_amount(self):
        flat, flat_in = sp.project(500000, 2, 1200)
        stepped, stepped_in = sp.project(500000, 2, 1200, 1000)
        self.assertGreater(stepped_in, flat_in)
        self.assertGreater(stepped, flat)


class TestOutput(Case):
    def test_header_and_lines(self):
        code, out, err = self.project()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "sip-plan: Rs 5000.00 a month for 10 years at 12.00% a year")
        self.assertEqual(lines[1], "  invested Rs 600000.00")
        self.assertEqual(lines[2], "  corpus Rs 1161695.38, of which Rs 561695.38 is return")
        self.assertEqual(lines[3], "  in today's rupees at 6.00% inflation: Rs 648684.63")
        self.assertEqual(lines[4], "  the same plan at 9.00% gives Rs 974828.17, at 15.00% gives Rs 1393286.36")
        self.assertIn("not a promise", lines[5])

    def test_step_up_in_header(self):
        _, out, _ = self.run_cli("project", "--monthly", "5000", "--years", "20", "--return", "12", "--step-up", "10")
        self.assertIn("a year, rising 10.00% a year", out.splitlines()[0])

    def test_custom_inflation(self):
        _, out, _ = self.run_cli("project", "--monthly", "5000", "--years", "10", "--return", "12", "--inflation", "0")
        self.assertIn("in today's rupees at 0.00% inflation: Rs 1161695.38", out)


class TestErrors(Case):
    def test_bad_monthly(self):
        code, _, err = self.run_cli("project", "--monthly", "5,000", "--years", "10", "--return", "12")
        self.assertEqual(code, 2)
        self.assertIn("--monthly needs an amount", err)

    def test_zero_monthly(self):
        code, _, err = self.run_cli("project", "--monthly", "0", "--years", "10", "--return", "12")
        self.assertEqual(code, 2)
        self.assertIn("must be more than zero", err)

    def test_years_out_of_range(self):
        code, _, err = self.run_cli("project", "--monthly", "5000", "--years", "0", "--return", "12")
        self.assertEqual(code, 2)
        self.assertIn("--years must be between 1 and 40", err)

    def test_return_too_high(self):
        code, _, err = self.run_cli("project", "--monthly", "5000", "--years", "10", "--return", "45")
        self.assertEqual(code, 2)
        self.assertIn("not a projection, it is a hope", err)

    def test_bad_return(self):
        code, _, err = self.run_cli("project", "--monthly", "5000", "--years", "10", "--return", "twelve")
        self.assertEqual(code, 2)
        self.assertIn("--return needs a percentage", err)

    def test_bad_inflation(self):
        code, _, err = self.run_cli("project", "--monthly", "5000", "--years", "10", "--return", "12", "--inflation", "-1")
        self.assertEqual(code, 2)
        self.assertIn("--inflation needs a percentage", err)

    def test_no_command(self):
        code, _, err = self.run_cli()
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
