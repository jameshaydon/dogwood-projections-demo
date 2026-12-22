# Dogwood policy changes, projected

A text diff of a policy shows which lines changed, not which decisions changed.
This experiment uses [GitHub Next Projections](https://github.com/githubnext/projections)
to show, on a pull request, what a change to a
[Dogwood](https://github.com/dogwood-policy/dogwood) policy does.

The policy, [`policy/refunds.dw`](policy/refunds.dw), says when a
customer-support agent may issue a refund. Each pull request that changes it
gets three projections:

| Projection | Shows | Made with |
| --- | --- | --- |
| Policy behaviour | The requests whose decision changes, and the shortest history that shows each change | `dogwood replay` |
| Policy in English | Each rule in English, before and after | `dogwood explain` |
| Policy structure | The rules and their conditions as a graph | `dogwood explain` |

They are in a comment on the pull request. For the interactive version, turn on
**Feature preview → Pull Request Artifacts** in your GitHub profile menu, then
open the pull request's **Artifacts** tab.

## Limits

- **Policy behaviour is a test, not a proof.** It tries every history of up to
  two events from [`policy/probes.json`](policy/probes.json), with the gaps and
  requests listed there. A change that needs a longer history, another gap or
  another amount does not show. Some histories could not happen under the
  policy itself, such as a refund that was never approved.
- **Policy structure is not the parser's syntax tree.** It is built from the
  phrases of `dogwood explain`, which merges some nodes.
- Projections is a prototype, and pull request artifacts are in public preview.

## Run it locally

Install [Projections](https://github.com/githubnext/projections/blob/main/docs/setup/install.md),
Node.js, Python 3 and the Dogwood CLI (`cargo install --locked dogwood-cli@1.2.1`).
Then:

```sh
(cd .github/projections/policy-behaviour/renderer && npm ci)
projections view show -p policy-behaviour --trust --open
```
