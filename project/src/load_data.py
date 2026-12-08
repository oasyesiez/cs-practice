import csv


def load_coffee_data(filepath):
    records = []
    with open(filepath, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            row["hour_of_day"] = int(row["hour_of_day"])
            row["money"] = float(row["money"])
            row["Weekdaysort"] = int(row["Weekdaysort"])
            row["Monthsort"] = int(row["Monthsort"])
            records.append(row)
    return records
