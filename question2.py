import csv
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class TrainRecord:
    train_number: str
    route: str
    total_seats: int
    booked_seats: int
    waiting_list_count: int
    ticket_fare: float
    cancellation_count: int
    distance: float

    def occupancy_ratio(self) -> float:
        if self.total_seats <= 0:
            return 0.0
        return round((self.booked_seats / self.total_seats) * 100, 2)

    def actual_revenue(self) -> float:
        confirmed_passengers = max(self.booked_seats - self.cancellation_count, 0)
        return round(confirmed_passengers * self.ticket_fare, 2)

    def revenue_per_kilometer(self) -> float:
        if self.distance <= 0:
            return 0.0
        return round(self.actual_revenue() / self.distance, 2)

    def is_overbooked(self) -> bool:
        return self.booked_seats > self.total_seats

    def is_high_demand(self) -> bool:
        return self.waiting_list_count > 0 or self.occupancy_ratio() >= 90


def create_sample_trains() -> List[TrainRecord]:
    return [
        TrainRecord("TR001", "CityA - CityB", 300, 320, 15, 1200.0, 12, 600.0),
        TrainRecord("TR002", "CityC - CityD", 250, 190, 5, 950.0, 8, 450.0),
        TrainRecord("TR003", "CityE - CityF", 220, 105, 0, 780.0, 3, 300.0),
        TrainRecord("TR004", "CityG - CityH", 180, 180, 22, 1500.0, 11, 700.0),
        TrainRecord("TR005", "CityI - CityJ", 320, 160, 0, 650.0, 5, 520.0),
        TrainRecord("TR006", "CityA - CityB", 280, 275, 18, 1150.0, 9, 620.0),
    ]


def identify_high_demand_trains(trains: List[TrainRecord]) -> List[TrainRecord]:
    return [train for train in trains if train.is_overbooked() or train.is_high_demand()]


def find_route_with_max_revenue(trains: List[TrainRecord]) -> Tuple[str, float]:
    route_revenue: Dict[str, float] = {}
    for train in trains:
        route_revenue[train.route] = route_revenue.get(train.route, 0.0) + train.actual_revenue()
    if not route_revenue:
        return "", 0.0
    best_route = max(route_revenue, key=route_revenue.get)
    return best_route, round(route_revenue[best_route], 2)


def filter_low_occupancy_trains(trains: List[TrainRecord], threshold: float = 50.0) -> List[TrainRecord]:
    return [train for train in trains if train.occupancy_ratio() < threshold]


def sort_trains_by_revenue(trains: List[TrainRecord], descending: bool = True) -> List[TrainRecord]:
    return sorted(trains, key=lambda train: train.actual_revenue(), reverse=descending)


def generate_analytics_report(trains: List[TrainRecord]) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for train in trains:
        rows.append(
            {
                "Train Number": train.train_number,
                "Route": train.route,
                "Total Seats": str(train.total_seats),
                "Booked Seats": str(train.booked_seats),
                "Waiting List": str(train.waiting_list_count),
                "Ticket Fare": f"{train.ticket_fare:.2f}",
                "Cancellation Count": str(train.cancellation_count),
                "Distance": f"{train.distance:.2f}",
                "Occupancy Ratio (%)": f"{train.occupancy_ratio():.2f}",
                "Actual Revenue": f"{train.actual_revenue():.2f}",
                "Revenue per Km": f"{train.revenue_per_kilometer():.2f}",
                "Overbooked": str(train.is_overbooked()),
                "High Demand": str(train.is_high_demand()),
            }
        )
    return rows


def save_report_to_csv(report_rows: List[Dict[str, str]], file_path: str) -> Path:
    path = Path(file_path)
    if not report_rows:
        path.write_text("")
        return path
    fieldnames = list(report_rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report_rows)
    return path


def read_report_from_csv(file_path: str) -> List[Dict[str, str]]:
    path = Path(file_path)
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        return [row for row in csv.DictReader(csv_file)]


def display_top_revenue_trains(trains: List[TrainRecord], top_n: int = 3) -> List[TrainRecord]:
    return sort_trains_by_revenue(trains)[:top_n]


def print_report_summary(trains: List[TrainRecord]) -> None:
    print("Smart Railway Reservation and Revenue Optimization Report")
    print("=" * 72)
    print(f"Total trains analyzed: {len(trains)}")

    best_route, route_revenue = find_route_with_max_revenue(trains)
    print(f"Route with maximum revenue: {best_route} ({route_revenue:.2f})")

    low_occupancy = filter_low_occupancy_trains(trains)
    print(f"Trains with occupancy below 50%: {len(low_occupancy)}")
    for train in low_occupancy:
        print(f"  - {train.train_number} | {train.route} | Occupancy: {train.occupancy_ratio():.2f}%")

    overbooked = identify_high_demand_trains(trains)
    print(f"Overbooked or high-demand trains: {len(overbooked)}")
    for train in overbooked:
        print(f"  - {train.train_number} | {train.route} | Overbooked: {train.is_overbooked()} | Waiting: {train.waiting_list_count}")

    print("\nTop 3 revenue-generating trains:")
    for index, train in enumerate(display_top_revenue_trains(trains), start=1):
        print(
            f"  {index}. {train.train_number} | {train.route} | Revenue: {train.actual_revenue():.2f} | Revenue/Km: {train.revenue_per_kilometer():.2f}"
        )

    print("\nAll trains sorted by revenue:")
    for train in sort_trains_by_revenue(trains):
        print(
            f"  {train.train_number} | {train.route} | Revenue: {train.actual_revenue():.2f} | Occupancy: {train.occupancy_ratio():.2f}%"
        )


def main() -> None:
    trains = create_sample_trains()
    report_rows = generate_analytics_report(trains)
    csv_path = save_report_to_csv(report_rows, "railway_report.csv")

    print_report_summary(trains)
    print(f"\nReservation analytics report saved to: {csv_path.resolve()}")

    print("\nReading back the saved report from CSV file...")
    saved_rows = read_report_from_csv(str(csv_path))
    print(f"Rows loaded from CSV: {len(saved_rows)}")
    if saved_rows:
        print(f"First row from saved report: {saved_rows[0]}")


if __name__ == "__main__":
    main()
