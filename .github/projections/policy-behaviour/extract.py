"""The decision on each request after every short history in probes.json."""

import json
import pathlib
import sys
import tempfile

from projections import request, result

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tools"))
from dogwood_projections.cli import Policy
from dogwood_projections.probe import decide, steps

policy = Policy(request)
if not request.subject_exists(policy.path):
    result()
else:
    probes = json.loads((policy.root / request.inputs["probes"]).read_text())

    def replay(trace):
        with tempfile.NamedTemporaryFile("w", suffix=".log") as file:
            file.write(trace)
            file.flush()
            return policy.ask("replay", "--trace", file.name, purpose="Replaying the histories")["verdicts"]

    result(
        entities=[
            {
                "id": "history:" + "/".join(f"{event}+{gap}" for event, gap in history),
                "kind": "history",
                "label": " → ".join(f"{event} → {gap}" for event, gap in history) or "no history",
                "data": {"steps": steps(probes, history), "decisions": [{"request": r, "verdict": v} for r, v in decisions.items()]},
            }
            for history, decisions in decide(probes, replay)
        ],
    )
