import csv
import random

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


def generate(path, seed=42, n_orders=100):
    rng = random.Random(seed)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["order_id", "quantity", "unit_price_rub", "revenue_rub"])
        for order in range(1, n_orders + 1):
            count = rng.randint(1, 10)
            price = rng.randint(50, 500)
            writer.writerow([order, count, price, count * price])


def load(path, seed, batch_size=16):
    with path.open() as stream:
        rows = list(csv.reader(stream))[1:]
    data = torch.tensor([[float(v) for v in row[1:]] for row in rows])
    rng = torch.Generator().manual_seed(seed)
    data = data[torch.randperm(len(rows), generator=rng)]
    train, valid = data.split([len(rows) * 4 // 5, len(rows) - len(rows) * 4 // 5])
    dataset = TensorDataset(train[:, :2], train[:, 2:])
    loader = DataLoader(dataset, batch_size, shuffle=True, generator=rng)
    return loader, valid[:, :2], valid[:, 2:]


class SalesNet(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.register_buffer("scale", torch.tensor([10.0, 500.0]))
        self.net = nn.Sequential(nn.Linear(2, width), nn.ReLU(), nn.Linear(width, 1))

    def forward(self, x):
        return self.net(x / self.scale) * 1000


def metrics(pred, target):
    error = pred - target
    mse = error.square().mean().item()
    return {"mse": mse, "rmse": mse**0.5, "mae": error.abs().mean().item()}


def train(path, seed=42, width=24, lr=0.02, epochs=100, batch_size=16):
    torch.manual_seed(seed)
    loader, x_val, y_val = load(path, seed, batch_size)
    model = SalesNet(width)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    history = []
    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.0
        for x, y in loader:
            optimizer.zero_grad()
            loss = ((model(x) - y) / 1000).square().mean()
            loss.backward()
            optimizer.step()
            total += loss.item() * len(y)
        model.eval()
        with torch.no_grad():
            scores = metrics(model(x_val), y_val)
        history.append(
            {"epoch": epoch, "train_loss": total / len(loader.dataset), **scores}
        )
    return model, history
