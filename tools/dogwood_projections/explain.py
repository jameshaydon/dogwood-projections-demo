"""Read `dogwood explain --format json`: rules, and the conditions under them."""

import re
from dataclasses import dataclass, field

RULE = re.compile(r'(?:@id\("(?P<id>[^"]*)"\)\n)?(?P<head>(?P<effect>PERMIT|FORBID) .*)', re.S)
SLOT = re.compile(r"\{\{|\}\}|\{(\d+)\}")


@dataclass
class Condition:
    text: str
    clause: str  # "when" or "unless"
    line: int | None


@dataclass
class Rule:
    id: str
    effect: str
    head: str
    conditions: list[Condition] = field(default_factory=list)


def text(phrase):
    """A phrase on one line, its children in their slots."""

    def slot(match):
        if match[0] in ("{{", "}}"):
            return match[0][0]
        return text(phrase["children"][int(match[1])])

    return SLOT.sub(slot, phrase["template"])


def rules(document, source):
    out = []
    for index, phrase in enumerate(document["informalization"]["rules"]):
        bare = {**phrase, "children": [{"template": "", "children": []}] * len(phrase["children"])}
        match = RULE.fullmatch(text(bare).strip())
        rule = Rule(match["id"] or f"rule {index + 1}", match["effect"].lower(), match["head"].strip())
        for clause in phrase["children"]:
            word = clause["template"].split(":")[0]
            for child in clause["children"]:
                rule.conditions += _conjuncts(child, word, source)
        out.append(rule)
    return out


def _conjuncts(phrase, clause, source):
    # An `unless` negates its whole body, so only a `when` splits at its "and".
    if clause == "when" and phrase["template"] == "{0} and {1}":
        return [c for child in phrase["children"] for c in _conjuncts(child, clause, source)]
    span = phrase.get("span")
    line = source.encode()[: span[0]].count(b"\n") + 1 if span else None
    return [Condition(text(phrase), clause, line)]
