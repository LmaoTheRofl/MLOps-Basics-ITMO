"""Calculate revenue for each order; all amounts are integer rubles."""

from hw_3.common import read_csv, record_run, write_csv


def main():
    with record_run("calculate", ["data/raw.csv"], ["data/processed.csv"]):
        rows = read_csv("data/raw.csv")
        for row in rows:
            row["revenue_rub"] = int(row["quantity"]) * int(row["unit_price_rub"])
        write_csv("data/processed.csv", rows)


if __name__ == "__main__":
    main()
