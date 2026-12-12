import { TEMPLATES, type RuleTemplate } from './ruleTemplates'

/** Buttons that fill in a new rule; the one whose name is in the form is marked. */
export function TemplatePicker({ name, onPick }: { name: string; onPick: (rule: RuleTemplate['rule']) => void }) {
  const chosen = TEMPLATES.find((template) => template.rule.name === name)
  return (
    <div>
      <p>Begin met een sjabloon (alles blijft aanpasbaar)</p>
      <div className="actions">
        {TEMPLATES.map(({ rule }) => (
          <button key={rule.name} type="button" className={`small ${rule.name === name ? 'outline-accent' : ''}`} aria-pressed={rule.name === name} onClick={() => onPick(rule)}>
            {rule.name}
          </button>
        ))}
      </div>
      {chosen && <p className="muted">{chosen.description}</p>}
    </div>
  )
}
