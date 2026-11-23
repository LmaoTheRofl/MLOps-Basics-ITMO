import json
import subprocess
import sys

import pytest
import torch

from hw_4.__main__ import main
from hw_4.sales import SalesNet, generate, load, metrics, train


@pytest.fixture
def orders(tmp_path):
    path = tmp_path / "orders.csv"
    generate(path)
    return path


@pytest.mark.unit
def test_hw3_totals(orders):
    rows = orders.read_text().splitlines()[1:]
    assert len(rows) == 100
    assert sum(int(row.split(",")[-1]) for row in rows) == 133817


@pytest.mark.unit
def test_seed(orders):
    original = orders.read_bytes()
    generate(orders)
    assert original == orders.read_bytes()
    generate(orders, seed=1)
    assert original != orders.read_bytes()


@pytest.mark.unit
def test_loader(orders):
    loader, x, y = load(orders, 42)
    assert len(loader.dataset) == 80
    assert x.shape == (20, 2)
    assert torch.equal(x.prod(1, keepdim=True), y)
    assert torch.equal(x, load(orders, 42)[1])


@pytest.mark.unit
@pytest.mark.parametrize("size", [1, 7])
def test_batch(size):
    model = SalesNet(8)
    assert model(torch.ones(size, 2)).shape == (size, 1)


@pytest.mark.unit
def test_metrics():
    result = metrics(torch.tensor([1.0, 5.0]), torch.tensor([1.0, 1.0]))
    assert result == {"mse": 8, "mae": 2, "rmse": 8**0.5}


@pytest.mark.integration
def test_learning(orders):
    model, history = train(orders, epochs=20)
    assert history[-1]["rmse"] < history[0]["rmse"]
    assert not model.training


@pytest.mark.integration
def test_pipeline(tmp_path):
    main(tmp_path)
    result = json.loads((tmp_path / "reports/metrics.json").read_text())
    assert result["mae"] < 150
    model = SalesNet(24)
    model.load_state_dict(torch.load(tmp_path / "reports/model.pt", weights_only=True))
    _, x, y = load(tmp_path / "data/orders.csv", 42)
    assert metrics(model(x).detach(), y)["mae"] == result["mae"]


@pytest.mark.e2e
@pytest.mark.slow
def test_cli(tmp_path):
    cmd = [sys.executable, "-m", "hw_4", "--output", tmp_path]
    output = subprocess.check_output(cmd, text=True)
    assert json.loads(output)["epoch"] == 100
    assert (tmp_path / "reports/model.pt").stat().st_size > 0
