import {useMemo} from 'react'
import {isChanged} from '@githubnext/projections-sdk/kit'
import {CardGrid, ContentView, EmptyDomain, EntityCard, Field, Fields, Group, ValueChange} from '@githubnext/projections-sdk/kit/react'
import type {RendererProps, ViewOptions} from '@githubnext/projections-sdk/kit/react'
import {changesTo, families, historyOf} from './families.js'
import type {Family, History} from './families.js'

export const options: ViewOptions = {
  scope: {layout: 'subset'},
  nouns: {history: {singular: 'history', plural: 'histories'}},
}

/** What the policy decides after each short history. One card stands for every history that shows the same thing. */
export function View(props: RendererProps) {
  const {model, comparing} = props
  const groups = useMemo(() => {
    const histories = model.entities.map(historyOf)
    const changed = histories.filter(h => isChanged(h.row))
    const loosened = changed.filter(h => changesTo(h, 'allow'))
    const tightened = changed.filter(h => !changesTo(h, 'allow') && changesTo(h, 'deny'))
    const rest = histories.filter(h => !loosened.includes(h) && !tightened.includes(h))
    const allows = (h: History) => h.decisions.some(d => (d.after ?? d.before) === 'allow')
    return [
      {title: 'Newly allowed', families: families(loosened)},
      {title: 'Newly denied', families: families(tightened)},
      {title: comparing ? 'Unchanged: some requests allowed' : 'Some requests allowed', families: families(rest.filter(allows))},
      {title: comparing ? 'Unchanged: every request denied' : 'Every request denied', families: families(rest.filter(h => !allows(h)))},
    ].filter(group => group.families.length)
  }, [model, comparing])

  if (!groups.length) return <EmptyDomain>No histories to show.</EmptyDomain>
  return (
    <ContentView>
      {groups.map(group => (
        <Group key={group.title} title={group.title}>
          <CardGrid>
            {group.families.map(family => (
              <FamilyCard key={family.shortest.row.id} family={family} {...props} />
            ))}
          </CardGrid>
        </Group>
      ))}
    </ContentView>
  )
}

function FamilyCard({family, ...props}: RendererProps & {family: Family}) {
  const {row, steps, decisions} = family.shortest
  const changed = isChanged(row)
  const n = family.longer.length
  return (
    <EntityCard
      id={row.id}
      aliases={family.longer.map(h => h.row.id)}
      label={steps.length ? steps.map(s => `${s.event} → ${s.gap}`).join(' → ') : 'no history'}
      subtitle={n ? `and ${n} longer ${n === 1 ? 'history' : 'histories'} with the same ${changed ? 'change' : 'result'}` : 'only this history'}
      selected={props.selectedId === row.id}
      onSelect={props.onSelect}
      change={row}
      emphasis={changed ? props.emphasis(row) : 0}
      {...(props.diff && changed ? {mark: row} : {})}
    >
      <Fields>
        {decisions.map(d => (
          <Field key={d.request} name={d.request} font="text">
            {d.before === d.after ? d.after : <ValueChange variant="text" before={d.before} after={d.after} />}
          </Field>
        ))}
      </Fields>
    </EntityCard>
  )
}
