import json
import os
import time
from collections import Counter
from urllib.request import urlopen

url = os.getenv("API_URL", "http://sales")
versions = Counter()
for _ in range(150):
    with urlopen(url + "/health", timeout=2) as response:
        versions[json.load(response)["version"]] += 1
    time.sleep(0.2)
print(versions)
