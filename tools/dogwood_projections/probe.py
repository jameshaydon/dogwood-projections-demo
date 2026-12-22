"""Ask the reference interpreter for a decision after every short history.

Every (history, request) pair gets its own principal and order, so one trace
holds them all: a policy's temporal conditions see only the events of the
principal making the request. tests/ checks this against one trace per pair.
"""

import json
from itertools import product


def histories(probes):
    """Every sequence of up to maxEvents (event, gap until the next step)."""
    steps = list(product(probes["events"], probes["gaps"]))
    for length in range(probes["maxEvents"] + 1):
        yield from product(steps, repeat=length)


def decide(probes, replay):
    """Each history with the verdict on each request after it."""
    pairs = [(h, r) for h in histories(probes) for r in probes["requests"]]
    size = min(probes["gaps"].values())
    verdicts = []
    for start in range(0, len(pairs), size):
        batch = pairs[start : start + size]
        got = replay(trace(probes, batch))
        order = _lanes_by_request_time(probes, batch)
        assert len(got) == len(order), "one verdict per request"
        by_lane = {lane: v["verdict"] for lane, v in zip(order, got)}
        verdicts += [by_lane[lane] for lane in range(len(batch))]
    out = {}
    for (history, request), verdict in zip(pairs, verdicts):
        out.setdefault(history, {})[request] = verdict
    return list(out.items())


def steps(probes, history):
    """The history's events; `ago` is how long before the request each was,
    rounded down to one of the gaps, so histories of different lengths compare."""
    out, elapsed = [], 0
    for event, gap in reversed(history):
        elapsed += probes["gaps"][gap]
        ago = max((g for g in probes["gaps"] if probes["gaps"][g] <= elapsed), key=probes["gaps"].get)
        out.append({"event": event, "gap": gap, "ago": ago})
    return out[::-1]


def trace(probes, pairs):
    # Lanes start one second apart. With fewer lanes than seconds in the shortest
    # gap, and every gap a multiple of it, no two events share a timestamp.
    shortest = min(probes["gaps"].values())
    assert len(pairs) <= shortest and all(gap % shortest == 0 for gap in probes["gaps"].values())
    lines = []
    for lane, (history, request) in enumerate(pairs):
        at = lane
        for position, (event, gap) in enumerate(history):
            lines.append((at, _event(probes, lane, position, probes["events"][event], at)))
            at += probes["gaps"][gap]
        lines.append((at, _event(probes, lane, "r", probes["requests"][request], at)))
    return "\n".join(line for _, line in sorted(lines)) + "\n"


def _lanes_by_request_time(probes, pairs):
    ends = [(lane + sum(probes["gaps"][gap] for _, gap in h), lane) for lane, (h, _) in enumerate(pairs)]
    return [lane for _, lane in sorted(ends)]


def _record(fields):
    return "{ " + ", ".join(f"{k}: {json.dumps(v)}" for k, v in fields.items()) + " }" if fields else "{}"


def _event(probes, lane, position, spec, at):
    ns = probes["namespace"]
    who = f'{ns}::Agent::"agent-{lane}"'
    gateway = f'{ns}::Gateway::"gateway"'
    given = _record({"order": f"order-{lane}", **spec["input"]})
    past = "output" in spec
    return (
        f"@{at} scope(principal: {who}, resource: {gateway}) "
        + ("" if past else f"request_context(input: {given}) ")
        + f'{ns}::Action::"{spec["action"]}"::{"response" if past else "request"}(input: {given}, '
        + (f"output: {_record(spec['output'])}, " if past else "")
        + f'callerPrincipal: {who}, callerResource: {gateway}, requestId: "{lane}-{position}")'
    )
