"""Generate synthetic sales with a fixed random seed."""

import random

from hw_3.common import record_run, write_csv


def main():
    with record_run("generate", ["params.json"], ["data/raw.csv"]) as params:
        seed, n_orders = params["seed"], params["n_orders"]
        if type(seed) is not int or type(n_orders) is not int or n_orders < 1:
            raise ValueError("seed must be an integer; n_orders a positive integer")
        rng = random.Random(seed)
        rows = [
            {
                "order_id": i,
                "quantity": rng.randint(1, 10),
                "unit_price_rub": rng.randint(50, 500),
            }
            for i in range(1, n_orders + 1)
        ]
        write_csv("data/raw.csv", rows)


if __name__ == "__main__":
    main()
