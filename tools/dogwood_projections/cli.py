"""Run the `dogwood` CLI on the policy the definition's inputs name."""

import json
import pathlib


class Policy:
    def __init__(self, request):
        self.request = request
        self.path = request.inputs["policy"]
        self.root = pathlib.Path(request.root)

    @property
    def source(self):
        return (self.root / self.path).read_text()

    def ask(self, command, *arguments, purpose):
        schema = str(self.root / self.request.inputs["schema"])
        run = self.request.run(
            "dogwood",
            [command, str(self.root / self.path), "--policy-schema", schema, "--format", "json", *arguments],
            purpose=purpose,
        )
        return json.loads(run.stdout)
