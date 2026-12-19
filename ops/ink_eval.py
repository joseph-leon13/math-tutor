"""Measure a local, manually labelled crop set through the running /ink route."""

import base64
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "backend/data/ink-eval"


def evaluate() -> None:
    labels = json.loads((ROOT / "labels.json").read_text())
    exact = equivalent = lost = primed = 0
    hosts = set()
    for filename, expected in labels:
        body = {
            "image_base64": base64.b64encode((ROOT / filename).read_bytes()).decode(),
            "problem": {"kind": "differentiate", "expression": "x^2 e^{3x}"},
        }
        request = urllib.request.Request(
            "http://127.0.0.1:8765/api/v1/ink",
            json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=25) as response:
            reading = json.load(response)
        observed = reading["normalized_latex"]
        hosts.add(reading["backend_id"])
        exact += observed == expected
        canonical = observed.replace(r"^{\prime}", "'").replace("′", "'")
        equivalent += canonical == expected
        if re.match(r"^[A-Za-z]'", expected):
            primed += 1
            lost += not re.match(r"^[A-Za-z](?:['′]|\^?\{?\\prime)", re.sub(r"\s", "", observed))
        print(filename, expected, reading)
    print(
        sorted(hosts),
        f"exact {exact}/{len(labels)}, allowing equivalent prime notation "
        f"{equivalent}/{len(labels)}, missing prime {lost}/{primed}",
    )


if __name__ == "__main__":
    evaluate()
