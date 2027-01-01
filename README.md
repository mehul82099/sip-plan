# sip-plan

What a monthly investment could grow to, and what that number is worth in today's rupees. One Python file, no dependencies, no network, no advice.

## Why this exists

The Fix My Itch board from Razorpay carries a FinTech entry, checked live on 1 January 2027: **"Why does investing feel intimidating to ordinary people?"**, itch score **81.5**. The board is AI-curated from what people said in surveys, so it is a stated problem, not measured demand for a tool.

A calculator does not fix intimidation. It can only remove one small excuse for it: a number that shows its assumption next to every line, and shows the same plan at a worse return so a single optimistic figure never stands alone.

## Quick start

Python 3.9 or newer. Nothing to install.

```bash
$ python3 sip_plan.py project --monthly 5000 --years 10 --return 12 --inflation 6
sip-plan: Rs 5000.00 a month for 10 years at 12.00% a year
  invested Rs 600000.00
  corpus Rs 1161695.38, of which Rs 561695.38 is return
  in today's rupees at 6.00% inflation: Rs 648684.63
  the same plan at 9.00% gives Rs 974828.17, at 15.00% gives Rs 1393286.36
  the return is an assumption you chose, not a promise: the range above is the same arithmetic at 3.00% either side
$ python3 sip_plan.py project --monthly 5000 --years 20 --return 12 --inflation 6 --step-up 10
sip-plan: Rs 5000.00 a month for 20 years at 12.00% a year, rising 10.00% a year
  invested Rs 3436499.97
  corpus Rs 9944357.74, of which Rs 6507857.77 is return
  in today's rupees at 6.00% inflation: Rs 3100697.75
  the same plan at 9.00% gives Rs 7308284.70, at 15.00% gives Rs 13918155.91
  the return is an assumption you chose, not a promise: the range above is the same arithmetic at 3.00% either side
```

## Run the tests

```bash
$ python3 -m unittest -v
...
Ran 14 tests

OK
```

## What it actually computes

- Compounds month by month. The monthly amount is added at the start of the month, then that month's return is applied to the balance.
- `--return` is a nominal annual percentage. The monthly rate is that number divided by 12, not the effective annual rate.
- `--inflation` (default 6) restates the final corpus in today's rupees: corpus divided by `(1 + inflation) ^ years`.
- `--step-up` raises the monthly amount once a year, on the anniversary of the first payment.
- A fixed band is always printed: the same arithmetic at the chosen return minus 3 points and plus 3 points, floored at zero.
- Money is carried in paise and printed to two decimals. `--years` is capped at 40, a return above 30 percent a year is refused, and a step-up above 50 percent a year is refused.

## What it does not do

- The return is your assumption, not a forecast. Nothing here knows what markets will do next year, let alone in year 20.
- No fund names, no product comparison, no recommendation, no advice.
- No tax: no LTCG or STCG treatment, no 80C, no TDS.
- No expense ratio, no exit load, no stamp duty, no tracking difference.
- No history and no backtest. It is one arithmetic path, not a range of what has happened.
- No XIRR and no cash-flow file. It answers one question about one repeating amount.
- Rupees only. No currency conversion.
- It assumes every month gets paid. Real people pause, skip and stop, and the corpus drops accordingly.
- Paise rounding means the last rupee or two can differ from a spreadsheet.

## Landscape, checked 1 January 2027

Free SIP and step-up SIP calculators are not scarce. A search for step-up SIP calculators returned pages from HDFC Mutual Fund, Zerodha, Axis Direct, Nippon India Mutual Fund, SBI Securities, Strike, PolicyBazaar and FinLens, among others. I did not test any of them, so nothing here claims to be better, faster or more accurate than they are. This one exists in the terminal, prints the assumption on every run, and always shows the band.

## License

MIT. Copyright (c) 2026 Mehul Jhabak. See [LICENSE](LICENSE).
