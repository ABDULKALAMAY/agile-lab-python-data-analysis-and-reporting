# Inventory, railway and portfolio reports

Three Python programs that turn sample inventory, train reservations and stock holdings into CSV and JSON reports.

| Program | Calculation | Files written |
|---|---|---|
| [Inventory](question1.py) | Stock after returns, profit, turnover and reorder demand | `inventory_report.csv` |
| [Railway](question2.py) | Occupancy, revenue after cancellations and overbooking | `railway_report.csv` |
| [Portfolio](question3.py) | Investment value, dividends and percentage return | `portfolio_report.csv`, `portfolio_report.json` |

The programs use sample records in the scripts. Running them again replaces reports of the same name. The portfolio example adds 165 in dividends to the difference between 34,050 and 25,750.

## Run locally

Use Python 3.11 or later from the repository root. The scripts use the standard library.

```sh
python -X utf8 question1.py
python -X utf8 question2.py
python -X utf8 question3.py
```

## Sample output

```text
P003 | Shampoo | Current Stock: 18 | Profit: 105.00 | Reorder: False
Total trains analyzed: 6
Route with maximum revenue: CityA - CityB (675500.00)
  total_return: 8465.0
  percentage_return: 32.87
```

## Python launcher

Run commands in the extracted project folder. The examples use `python` for Python 3.11 or later. If needed, substitute `python3` on Linux or macOS, or `py -3` on Windows. Use `-X utf8` when redirecting Unicode output to a file.
