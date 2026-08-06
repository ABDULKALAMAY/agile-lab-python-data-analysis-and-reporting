from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Tuple
import json
import csv


@dataclass
class StockHolding:
    investor_id: str
    symbol: str
    quantity: float
    buy_price: float
    current_price: float
    sector: str
    dividend_received: float = 0.0

    def investment_value(self) -> float:
        return self.quantity * self.buy_price

    def current_value(self) -> float:
        return self.quantity * self.current_price

    def total_return(self) -> float:
        # includes dividends in total return
        return (self.current_value() + self.dividend_received) - self.investment_value()

    def pct_return(self) -> float:
        inv = self.investment_value()
        if inv == 0:
            return 0.0
        return (self.total_return() / inv) * 100.0


class PortfolioAnalytics:
    def __init__(self, holdings: List[StockHolding]):
        self.holdings = holdings

    def investment_value(self) -> float:
        return sum(h.investment_value() for h in self.holdings)

    def current_value(self) -> float:
        return sum(h.current_value() for h in self.holdings)

    def total_dividends(self) -> float:
        return sum(h.dividend_received for h in self.holdings)

    def total_return(self) -> float:
        return sum(h.total_return() for h in self.holdings)

    def pct_return(self) -> float:
        inv = self.investment_value()
        if inv == 0:
            return 0.0
        return (self.total_return() / inv) * 100.0

    def best_performing(self) -> StockHolding:
        return max(self.holdings, key=lambda h: h.pct_return()) if self.holdings else None

    def worst_performing(self) -> StockHolding:
        return min(self.holdings, key=lambda h: h.pct_return()) if self.holdings else None

    def sector_exposure(self) -> Dict[str, float]:
        # returns sector -> percentage of current portfolio value
        sector_vals: Dict[str, float] = {}
        total_curr = self.current_value()
        for h in self.holdings:
            sector_vals.setdefault(h.sector, 0.0)
            sector_vals[h.sector] += h.current_value()
        if total_curr == 0:
            return {s: 0.0 for s in sector_vals}
        return {s: (v / total_curr) * 100.0 for s, v in sector_vals.items()}

    def holdings_by_investor(self) -> Dict[str, List[StockHolding]]:
        d: Dict[str, List[StockHolding]] = {}
        for h in self.holdings:
            d.setdefault(h.investor_id, []).append(h)
        return d

    def rank_investors_by_return(self) -> List[Tuple[str, float]]:
        inv_map = self.holdings_by_investor()
        ranks: List[Tuple[str, float]] = []
        for inv, holdings in inv_map.items():
            pa = PortfolioAnalytics(holdings)
            ranks.append((inv, pa.pct_return()))
        return sorted(ranks, key=lambda x: x[1], reverse=True)

    def generate_report(self) -> Dict[str, Any]:
        report: Dict[str, Any] = {}
        report['summary'] = {
            'total_investment_value': round(self.investment_value(), 2),
            'total_current_value': round(self.current_value(), 2),
            'total_dividends': round(self.total_dividends(), 2),
            'total_return': round(self.total_return(), 2),
            'percentage_return': round(self.pct_return(), 2),
        }

        report['best_stock'] = None
        best = self.best_performing()
        if best:
            report['best_stock'] = {
                'investor_id': best.investor_id,
                'symbol': best.symbol,
                'pct_return': round(best.pct_return(), 2),
            }

        report['worst_stock'] = None
        worst = self.worst_performing()
        if worst:
            report['worst_stock'] = {
                'investor_id': worst.investor_id,
                'symbol': worst.symbol,
                'pct_return': round(worst.pct_return(), 2),
            }

        report['sector_exposure'] = {s: round(p, 2) for s, p in self.sector_exposure().items()}

        report['investor_rankings'] = [{'investor_id': inv, 'pct_return': round(pct, 2)} for inv, pct in self.rank_investors_by_return()]

        # detailed holdings
        report['holdings'] = [
            {
                'investor_id': h.investor_id,
                'symbol': h.symbol,
                'quantity': h.quantity,
                'buy_price': h.buy_price,
                'current_price': h.current_price,
                'sector': h.sector,
                'dividend_received': h.dividend_received,
                'investment_value': round(h.investment_value(), 2),
                'current_value': round(h.current_value(), 2),
                'total_return': round(h.total_return(), 2),
                'pct_return': round(h.pct_return(), 2),
            }
            for h in self.holdings
        ]

        return report


def save_report_json(report: Dict[str, Any], filename: str) -> None:
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)


def load_report_json(filename: str) -> Dict[str, Any]:
    with open(filename, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_report_csv(report: Dict[str, Any], filename: str) -> None:
    # save detailed holdings to CSV
    fields = ['investor_id', 'symbol', 'quantity', 'buy_price', 'current_price', 'sector', 'dividend_received', 'investment_value', 'current_value', 'total_return', 'pct_return']
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in report.get('holdings', []):
            writer.writerow({k: row.get(k, '') for k in fields})


def load_report_csv(filename: str) -> List[Dict[str, Any]]:
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return [dict(r) for r in reader]


if __name__ == '__main__':
    # sample data and demonstration
    sample_holdings = [
        StockHolding('INV001', 'AAPL', 50, 120.0, 175.0, 'Technology', 30.0),
        StockHolding('INV001', 'MSFT', 20, 200.0, 330.0, 'Technology', 20.0),
        StockHolding('INV002', 'XOM', 100, 60.0, 90.0, 'Energy', 80.0),
        StockHolding('INV002', 'BP', 150, 25.0, 26.0, 'Energy', 10.0),
        StockHolding('INV003', 'JNJ', 40, 150.0, 145.0, 'Healthcare', 25.0),
    ]

    pa = PortfolioAnalytics(sample_holdings)
    report = pa.generate_report()

    print('Summary:')
    for k, v in report['summary'].items():
        print(f'  {k}: {v}')

    print('\nTop performer:', report['best_stock'])
    print('Worst performer:', report['worst_stock'])
    print('\nSector exposure:')
    for s, p in report['sector_exposure'].items():
        print(f'  {s}: {p}%')

    save_report_json(report, 'portfolio_report.json')
    save_report_csv(report, 'portfolio_report.csv')
    print('\nSaved portfolio_report.json and portfolio_report.csv')
