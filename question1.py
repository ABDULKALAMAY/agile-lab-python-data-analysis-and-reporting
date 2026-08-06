import csv
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List


def calculate_current_stock(product: Dict[str, Any]) -> int:
    return product["opening_stock"] - product["units_sold"] + product["units_returned"]


def calculate_profit(product: Dict[str, Any]) -> float:
    net_units_sold = max(product["units_sold"] - product["units_returned"], 0)
    return round(net_units_sold * (product["selling_price"] - product["unit_cost"]), 2)


def calculate_inventory_turnover(product: Dict[str, Any]) -> float:
    current_stock = max(calculate_current_stock(product), 0)
    average_inventory = (product["opening_stock"] + current_stock) / 2
    turnover = product["units_sold"] / max(average_inventory, 1)
    return round(turnover, 2)


def predict_next_month_demand(product: Dict[str, Any]) -> float:
    history = product.get("demand_history") or [product["units_sold"]]
    if not history:
        history = [product["units_sold"]]
    window = history[-3:]
    return round(sum(window) / len(window), 2)


def requires_reorder(product: Dict[str, Any]) -> bool:
    current_stock = calculate_current_stock(product)
    forecast = predict_next_month_demand(product)
    lead_time_demand = forecast * (product["supplier_lead_time"] / 30)
    return current_stock <= lead_time_demand


def analyze_inventory(products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    enriched_products: List[Dict[str, Any]] = []
    for product in products:
        current_stock = calculate_current_stock(product)
        profit = calculate_profit(product)
        turnover = calculate_inventory_turnover(product)
        next_month_demand = predict_next_month_demand(product)
        reorder = requires_reorder(product)

        enriched_products.append(
            {
                **product,
                "current_stock": current_stock,
                "profit": profit,
                "inventory_turnover_ratio": turnover,
                "next_month_demand": next_month_demand,
                "requires_reorder": reorder,
            }
        )

    enriched_products.sort(key=lambda item: item["profit"], reverse=True)
    return enriched_products


def calculate_category_profit(products: List[Dict[str, Any]]) -> Dict[str, float]:
    category_profit: Dict[str, float] = defaultdict(float)
    for product in products:
        category_profit[product["category"]] += product["profit"]
    return dict(sorted(category_profit.items()))


def export_inventory_report(products: List[Dict[str, Any]], file_path: str = "inventory_report.csv") -> str:
    output_path = Path(file_path)
    fieldnames = [
        "product_id",
        "product_name",
        "category",
        "opening_stock",
        "units_sold",
        "units_returned",
        "supplier_lead_time",
        "unit_cost",
        "selling_price",
        "current_stock",
        "profit",
        "inventory_turnover_ratio",
        "next_month_demand",
        "requires_reorder",
    ]

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for product in products:
            writer.writerow({key: product.get(key, "") for key in fieldnames})

    return str(output_path)


def read_inventory_report(file_path: str = "inventory_report.csv") -> List[Dict[str, Any]]:
    with Path(file_path).open("r", encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def show_top_five_profitable_products(file_path: str = "inventory_report.csv") -> List[Dict[str, Any]]:
    rows = read_inventory_report(file_path)
    rows_sorted = sorted(rows, key=lambda row: float(row["profit"]), reverse=True)
    return rows_sorted[:5]


def main() -> None:
    products = [
        {
            "product_id": "P001",
            "product_name": "Milk",
            "category": "Dairy",
            "opening_stock": 120,
            "units_sold": 90,
            "units_returned": 5,
            "supplier_lead_time": 7,
            "unit_cost": 2.50,
            "selling_price": 3.50,
            "demand_history": [80, 85, 90],
        },
        {
            "product_id": "P002",
            "product_name": "Bread",
            "category": "Bakery",
            "opening_stock": 80,
            "units_sold": 70,
            "units_returned": 2,
            "supplier_lead_time": 5,
            "unit_cost": 1.20,
            "selling_price": 2.00,
            "demand_history": [65, 68, 70],
        },
        {
            "product_id": "P003",
            "product_name": "Shampoo",
            "category": "Personal Care",
            "opening_stock": 60,
            "units_sold": 45,
            "units_returned": 3,
            "supplier_lead_time": 8,
            "unit_cost": 4.00,
            "selling_price": 6.50,
            "demand_history": [40, 44, 45],
        },
        {
            "product_id": "P004",
            "product_name": "Soap",
            "category": "Personal Care",
            "opening_stock": 100,
            "units_sold": 95,
            "units_returned": 4,
            "supplier_lead_time": 4,
            "unit_cost": 1.50,
            "selling_price": 2.20,
            "demand_history": [88, 90, 95],
        },
        {
            "product_id": "P005",
            "product_name": "Orange Juice",
            "category": "Beverages",
            "opening_stock": 50,
            "units_sold": 40,
            "units_returned": 1,
            "supplier_lead_time": 6,
            "unit_cost": 3.00,
            "selling_price": 4.50,
            "demand_history": [35, 38, 40],
        },
    ]

    analyzed_products = analyze_inventory(products)

    print("Inventory Analysis")
    print("-" * 70)
    for product in analyzed_products:
        print(
            f"{product['product_id']} | {product['product_name']} | Current Stock: {product['current_stock']} | "
            f"Profit: {product['profit']:.2f} | Reorder: {product['requires_reorder']}"
        )

    highest_profit_product = max(analyzed_products, key=lambda item: item["profit"])
    print("\nHighest Profit Product:")
    print(highest_profit_product["product_name"], "->", highest_profit_product["profit"])

    print("\nCategory-wise Profit:")
    for category, profit in calculate_category_profit(analyzed_products).items():
        print(f"{category}: {profit:.2f}")

    report_path = export_inventory_report(analyzed_products)
    print(f"\nExported report to: {report_path}")

    top_products = show_top_five_profitable_products(report_path)
    print("\nTop 5 Profitable Products from CSV:")
    for index, product in enumerate(top_products, start=1):
        print(f"{index}. {product['product_name']} - Profit: {product['profit']}")

if __name__ == "__main__":
    main()
