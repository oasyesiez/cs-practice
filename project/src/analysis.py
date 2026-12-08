# Какие напитки и в какие месяцы приносят наибольшую выручку кофейному автомату, и как различаются продажи в утреннее и вечернее время?


import os
import numpy as np
import matplotlib.pyplot as plt
from load_data import load_coffee_data


def calc_total_revenue(records):
    return sum(r["money"] for r in records)


def group_revenue_by_key(records, key):
    totals = {}
    for r in records:
        k = r[key]
        totals[k] = totals.get(k, 0.0) + r["money"]
    return totals


def group_revenue_by_month(records):
    monthly = {}
    for r in records:
        k = (r["Monthsort"], r["Month_name"])
        monthly[k] = monthly.get(k, 0.0) + r["money"]
    return dict(sorted(monthly.items()))


def calc_group_stats(records, key, value):
    filtered = [r["money"] for r in records if r[key] == value]
    count = len(filtered)
    total = sum(filtered)
    avg = total / count if count else 0.0
    return count, total, avg


def calc_avg_hourly_revenue(records):
    unique_hours = set((r["Date"], r["hour_of_day"]) for r in records)
    total_rev = calc_total_revenue(records)
    return total_rev / len(unique_hours) if unique_hours else 0.0


def run_numpy_analysis(records):
    values = np.array([r["money"] for r in records])
    hours = np.array([r["hour_of_day"] for r in records])

    print("\n--- Блок NumPy ---")
    print("Форма массива values:", values.shape)
    print(f"Средний чек: {values.mean():.2f}, Макс. чек: {values.max():.2f}")

    above_average = values[values > values.mean()]
    print("Покупок дороже среднего чека:", len(above_average))

    table = np.column_stack((hours, values))
    print("Форма таблицы (час, сумма):", table.shape)
    print("Первые 3 строки таблицы:\n", table[:3, :2])


def build_charts(records, by_coffee, by_month):
    os.makedirs("charts", exist_ok=True)

    months_labels = [m[1] for m in by_month.keys()]
    months_vals = list(by_month.values())
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(months_labels, months_vals, marker="o", linewidth=2)
    ax.set_title("Динамика выручки по месяцам")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка, у.е.")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.savefig("charts/1_monthly_revenue.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    sorted_coffee = dict(sorted(by_coffee.items(), key=lambda x: x[1], reverse=True))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(list(sorted_coffee.keys()), list(sorted_coffee.values()), color="#4C72B0")
    ax.set_title("Выручка по видам напитков")
    ax.set_xlabel("Напиток")
    ax.set_ylabel("Выручка, у.е.")
    ax.set_ylim(bottom=0)
    plt.xticks(rotation=30, ha="right")
    fig.savefig("charts/2_by_coffee.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    prices = [r["money"] for r in records]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(prices, bins=12, color="#55A868", edgecolor="black")
    ax.set_title("Распределение стоимости покупок")
    ax.set_xlabel("Сумма чека, у.е.")
    ax.set_ylabel("Количество покупок")
    fig.savefig("charts/3_price_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    hours = [r["hour_of_day"] for r in records]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(hours, prices, alpha=0.15, color="#C44E52")
    ax.set_title("Зависимость суммы покупки от часа дня")
    ax.set_xlabel("Час дня")
    ax.set_ylabel("Сумма чека, у.е.")
    fig.savefig("charts/4_hour_vs_money.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    records = load_coffee_data("data/source.csv")

    total_rows = len(records)
    total_rev = calc_total_revenue(records)
    by_coffee = group_revenue_by_key(records, "coffee_name")
    top_coffee = max(by_coffee, key=by_coffee.get)

    by_month = group_revenue_by_month(records)
    best_month_key = max(by_month, key=by_month.get)

    morn_cnt, morn_rev, _ = calc_group_stats(records, "Time_of_Day", "Morning")
    night_cnt, night_rev, _ = calc_group_stats(records, "Time_of_Day", "Night")
    avg_hourly = calc_avg_hourly_revenue(records)

    lines = [
        f"1. Строк прочитано из файла: {total_rows}",
        f"2. Общая выручка: {total_rev:.2f}",
        f"3. Самый доходный напиток: {top_coffee} ({by_coffee[top_coffee]:.2f})",
        f"4. Самый доходный месяц: {best_month_key[1]} ({by_month[best_month_key]:.2f})",
        f"5. Сравнение времени суток: Утро (Morning) — {morn_cnt} продаж на сумму {morn_rev:.2f}; Вечер/Ночь (Night) — {night_cnt} продаж на сумму {night_rev:.2f}",
        f"6. Средняя выручка за один активный час работы автомата: {avg_hourly:.2f}",
    ]

    output = "\n".join(lines)
    print(output)

    os.makedirs("results", exist_ok=True)
    with open("results/answers.txt", "w", encoding="utf-8") as f:
        f.write(output + "\n")

    run_numpy_analysis(records)
    build_charts(records, by_coffee, by_month)


if __name__ == "__main__":
    main()
