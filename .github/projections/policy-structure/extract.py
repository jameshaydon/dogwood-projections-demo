"""The policy as a graph: each rule, and the conditions it needs."""

import pathlib
import re
import sys
from collections import Counter

from projections import request, result

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tools"))
from dogwood_projections.cli import Policy
from dogwood_projections.explain import rules

# A condition keeps its identity when only a number, a string or a window in it
# changes, so a wider window shows as one modified card.
LITERAL = re.compile(r'"[^"]*"|\b\d+(?:\.\d+)?(?: (?:second|minute|hour|day)s?)?')

policy = Policy(request)
if not request.subject_exists(policy.path):
    result()
else:
    entities, relationships = [], []
    for rule in rules(policy.ask("explain", purpose="Explaining the policy"), policy.source):
        rule_id = f"rule:{rule.id}"
        entities.append(
            {
                "id": rule_id,
                "kind": rule.effect,
                "label": rule.id,
                "data": {"says": rule.head, "icon": "shield" if rule.effect == "forbid" else "key-round"},
                "evidence": [{"kind": "file", "source": policy.path}],
            }
        )
        seen = Counter()
        for condition in rule.conditions:
            shape = LITERAL.sub("#", condition.text)
            seen[shape] += 1
            condition_id = f"{rule_id}/{condition.clause} {shape}" + (f" ({seen[shape]})" if seen[shape] > 1 else "")
            history = "occurred" in condition.text or "has occurred" in condition.text
            evidence = {"kind": "file", "source": policy.path}
            if condition.line:
                evidence["location"] = {"line": condition.line}
            entities.append(
                {
                    "id": condition_id,
                    "kind": "history" if history else "request",
                    "label": condition.text,
                    "data": {"icon": "event" if history else "scan"},
                    "evidence": [evidence],
                }
            )
            relationships.append(
                {"id": f"{condition.clause}:{condition_id}", "kind": condition.clause, "from": rule_id, "to": condition_id}
            )
    result(entities=entities, relationships=relationships)
