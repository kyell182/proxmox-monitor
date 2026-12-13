import { CROWD } from './crowd'
import { LinePicker, type PickProps } from './LinePicker'
import { byName, GROUPS, Toggle } from './Toggle'

/** A switch per line; a location with many machines gets a list to choose from instead. */
export function LineToggles(props: PickProps) {
  if (props.subjects.length > CROWD) return <LinePicker {...props} />
  return (
    <div className="line-toggles">
      {GROUPS.map(({ group, label }) => {
        const inGroup = props.subjects.filter((subject) => subject.group === group).sort(byName)
        return (
          inGroup.length > 0 && (
            <div key={group} className="actions" role="group" aria-label={label}>
              <span className="muted line-toggles__label">{label}</span>
              {inGroup.map((subject) => <Toggle key={subject.id} subject={subject} slots={props.slots} onToggle={props.onToggle} />)}
            </div>
          )
        )
      })}
    </div>
  )
}
