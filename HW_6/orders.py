from pathlib import Path

import yaml
from hw_4.sales import generate

params = yaml.safe_load(Path("params.yaml").read_text())
generate(Path("data/orders.csv"), params["seed"])
