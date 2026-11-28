import json
from pathlib import Path
from time import perf_counter

import psutil
import torch
import yaml
from hw_4.log import record
from hw_4.sales import SalesNet, load
from torch.profiler import ProfilerActivity, profile

params = yaml.safe_load(Path("params.yaml").read_text())
data = Path("data/orders.csv")
process = psutil.Process()


def one_epoch():
    torch.manual_seed(params["seed"])
    model = SalesNet(params["width"])
    optimizer = torch.optim.Adam(model.parameters(), lr=params["lr"])
    loader, _, _ = load(data, params["seed"], params["batch_size"])
    memory = []
    norms = []
    start = perf_counter()
    for x, y in loader:
        optimizer.zero_grad()
        loss = ((model(x) - y) / 1000).square().mean()
        loss.backward()
        norms.append(
            torch.nn.utils.get_total_norm([p.grad for p in model.parameters()]).item()
        )
        optimizer.step()
        memory.append(process.memory_info().rss / 2**20)
    return perf_counter() - start, max(memory), norms


Path("results").mkdir(exist_ok=True)
one_epoch()
elapsed, rss, norms = one_epoch()
with profile(
    activities=[ProfilerActivity.CPU], profile_memory=True, record_shapes=True
) as prof:
    measured, _, _ = one_epoch()

summary = {
    "ms": elapsed * 1000,
    "profiled_ms": measured * 1000,
    "rss_mib": rss,
    "min_grad": min(norms),
    "max_grad": max(norms),
}
table = prof.key_averages().table(sort_by="self_cpu_time_total", row_limit=12)
Path("results/profile.json").write_text(json.dumps(summary, indent=2) + "\n")
Path("results/profile.txt").write_text(table)
prof.export_chrome_trace("results/trace.json")
record(
    data,
    {**params, "epochs": 1},
    ["results/profile.json", "results/profile.txt", "results/trace.json"],
    gradients=norms,
)
print(summary)
