"""The batched trace gives each request the verdict it gets in a trace of its own."""

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from dogwood_projections.probe import decide, histories, trace


def replay(log):
    with tempfile.NamedTemporaryFile("w", suffix=".log") as file:
        file.write(log)
        file.flush()
        command = ["dogwood", "replay", str(ROOT / "policy/refunds.dw"), "--format", "json"]
        command += ["--policy-schema", str(ROOT / "policy/schema.cedarschema"), "--trace", file.name]
        return json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)["verdicts"]


probes = json.loads((ROOT / "policy/probes.json").read_text())
batched = dict(decide(probes, replay))
assert len(batched) == len(list(histories(probes)))
for history, decisions in batched.items():
    for request, verdict in decisions.items():
        [alone] = replay(trace(probes, [(history, request)]))
        assert alone["verdict"] == verdict, (history, request, verdict, alone)
print(f"{len(batched)} histories, {sum(map(len, batched.values()))} decisions agree")
