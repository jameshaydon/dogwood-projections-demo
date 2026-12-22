"""One output per rule, in the English of `dogwood explain`."""

import pathlib
import sys

from projections import request, result

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tools"))
from dogwood_projections.cli import Policy
from dogwood_projections.explain import rules

policy = Policy(request)
if not request.subject_exists(policy.path):
    result()
else:
    document = policy.ask("explain", purpose="Explaining the policy")
    result(
        entities=[
            {
                "id": f"rule:{rule.id}",
                "kind": "output",
                "label": rule.id,
                "data": {
                    "presentation": "prose",
                    "text": "\n".join([rule.head, *(f"{c.clause} {c.text}" for c in rule.conditions)]) + "\n",
                },
                "evidence": [{"kind": "file", "source": policy.path}],
            }
            for rule in rules(document, policy.source)
        ]
    )
