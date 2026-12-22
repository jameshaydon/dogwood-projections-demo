import type {ComparisonModel} from '@githubnext/projections-sdk/kit'

type Row = ComparisonModel['entities'][number]
type Step = {event: string; gap: string; ago: string}
type Verdict = 'allow' | 'deny'
type Decision = {request: string; before?: Verdict | undefined; after?: Verdict | undefined}
type Data = {steps: Step[]; decisions: {request: string; verdict: Verdict}[]}

export type History = {row: Row; steps: Step[]; decisions: Decision[]}
/** The shortest history that shows something, and the longer ones that only repeat it. */
export type Family = {shortest: History; longer: History[]}

const dataOf = (entity: Row['before']) => entity?.data as Data | undefined

export function historyOf(row: Row): History {
  const before = dataOf(row.before)
  const after = dataOf(row.after)
  const verdict = (data: Data | undefined, request: string) => data?.decisions.find(d => d.request === request)?.verdict
  const requests = new Set([...(before?.decisions ?? []), ...(after?.decisions ?? [])].map(d => d.request))
  return {
    row,
    steps: (after ?? before)?.steps ?? [],
    decisions: [...requests].map(request => ({request, before: verdict(before, request), after: verdict(after, request)})),
  }
}

export const changesTo = (history: History, verdict: Verdict) =>
  history.decisions.some(d => d.before !== undefined && d.after === verdict && d.before !== verdict)

const isChange = (d: Decision) => d.before !== d.after
const same = (a: Decision, b: Decision) => a.request === b.request && a.before === b.before && a.after === b.after

/** Whether `long` shows nothing that `short` doesn't: the same changes, or for an unchanged history the same decisions. */
function adds(long: History, short: History) {
  const changes = long.decisions.filter(isChange)
  if (!changes.length) return !long.decisions.every(d => short.decisions.some(s => same(d, s)))
  return !changes.every(d => short.decisions.some(s => same(d, s)))
}

/** Whether `long` has the events of `short`, in order and as long before the request. */
function contains(long: History, short: History) {
  let next = 0
  for (const step of long.steps) {
    const wanted = short.steps[next]
    if (wanted && step.event === wanted.event && step.ago === wanted.ago) next++
  }
  return next === short.steps.length
}

export function families(histories: History[]): Family[] {
  const found: Family[] = []
  for (const history of [...histories].sort((a, b) => a.steps.length - b.steps.length)) {
    const family = found.find(f => contains(history, f.shortest) && !adds(history, f.shortest))
    if (family) family.longer.push(history)
    else found.push({shortest: history, longer: []})
  }
  return found
}
