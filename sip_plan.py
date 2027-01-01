#!/usr/bin/env python3
"""sip-plan - what a monthly investment could grow to, and what that number is worth.

You give the monthly amount, the years, an assumed annual return and an assumed
inflation. It compounds month by month, shows what you put in against what the
return would add, restates the total in today's rupees, and prints the same
projection at two other returns so one optimistic number never stands alone.
No dependencies, no network, no clock reads, and no advice.
"""

from __future__ import annotations

import argparse
import sys

LOW_OFFSET = 3.0
HIGH_OFFSET = 3.0


class UserError(Exception):
    """Something the person running the tool can fix."""


def money(paise):
    sign = "-" if paise < 0 else ""
    paise = abs(paise)
    return "%sRs %d.%02d" % (sign, paise // 100, paise % 100)


def rupees(text, what, allow_zero=False):
    value = (text or "").strip()
    if not value.replace(".", "", 1).isdigit():
        raise UserError("error: %s needs an amount like 5000 or 5000.50, got %r" % (what, text))
    whole, _, frac = value.partition(".")
    paise = int(whole) * 100 + int((frac + "00")[:2])
    if paise < 0 or (paise == 0 and not allow_zero):
        raise UserError("error: %s must be more than zero, got %r" % (what, text))
    return paise


def percent(text, what):
    value = (text or "").strip()
    if not value.replace(".", "", 1).isdigit():
        raise UserError("error: %s needs a percentage like 12 or 12.5, got %r" % (what, text))
    whole, _, frac = value.partition(".")
    return int(whole) * 100 + int((frac + "00")[:2])


def project(monthly_paise, years, annual_pct, step_up_pct=0):
    """Compound month by month; contributions at the start of each month."""
    monthly_rate = annual_pct / 10000.0 / 12.0
    corpus = 0.0
    invested = 0.0
    amount = float(monthly_paise)
    for month in range(1, years * 12 + 1):
        if month > 1 and (month - 1) % 12 == 0 and step_up_pct:
            amount = amount * (1 + step_up_pct / 10000.0)
        corpus = (corpus + amount) * (1 + monthly_rate)
        invested += amount
    return int(round(corpus)), int(round(invested))


def today_money(paise, years, inflation_pct):
    factor = (1 + inflation_pct / 10000.0) ** years
    return int(round(paise / factor))


def pct_text(hundredths):
    return "%d.%02d%%" % (hundredths // 100, hundredths % 100)


def cmd_project(args):
    monthly = rupees(args.monthly, "--monthly")
    if args.years < 1 or args.years > 40:
        raise UserError("error: --years must be between 1 and 40, got %d" % args.years)
    rate = percent(args.return_, "--return")
    if rate > 3000:
        raise UserError("error: --return above 30.00%% is not a projection, it is a hope")
    inflation = percent(args.inflation, "--inflation")
    step_up = percent(args.step_up, "--step-up") if args.step_up is not None else 0
    if step_up > 5000:
        raise UserError("error: --step-up above 50.00%% a year is not a plan")
    corpus, invested = project(monthly, args.years, rate, step_up)
    lines = [
        "sip-plan: %s a month for %d years at %s a year%s"
        % (money(monthly), args.years, pct_text(rate), ", rising %s a year" % pct_text(step_up) if step_up else ""),
        "  invested %s" % money(invested),
        "  corpus %s, of which %s is return" % (money(corpus), money(corpus - invested)),
        "  in today's rupees at %s inflation: %s"
        % (pct_text(inflation), money(today_money(corpus, args.years, inflation))),
    ]
    low_rate = int(max(0, rate - int(LOW_OFFSET * 100)))
    high_rate = int(rate + int(HIGH_OFFSET * 100))
    low_corpus, _ = project(monthly, args.years, low_rate, step_up)
    high_corpus, _ = project(monthly, args.years, high_rate, step_up)
    lines.append(
        "  the same plan at %s gives %s, at %s gives %s"
        % (pct_text(low_rate), money(low_corpus), pct_text(high_rate), money(high_corpus))
    )
    lines.append(
        "  the return is an assumption you chose, not a promise: the range above is the same arithmetic at %s either side"
        % pct_text(int(LOW_OFFSET * 100))
    )
    return lines


def build_parser():
    parser = argparse.ArgumentParser(
        prog="sip-plan",
        description="What a monthly investment could grow to, and what that number is worth.",
    )
    sub = parser.add_subparsers(dest="command")
    project_cmd = sub.add_parser("project", help="compound a monthly amount over the years")
    project_cmd.add_argument("--monthly", required=True)
    project_cmd.add_argument("--years", type=int, required=True)
    project_cmd.add_argument("--return", dest="return_", required=True, help="assumed annual return, percent")
    project_cmd.add_argument("--inflation", default="6", help="assumed inflation, percent (default 6)")
    project_cmd.add_argument("--step-up", dest="step_up", help="yearly rise in the monthly amount, percent")
    project_cmd.set_defaults(func=cmd_project)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help(sys.stderr)
        return 2
    try:
        for line in args.func(args):
            print(line)
    except UserError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
