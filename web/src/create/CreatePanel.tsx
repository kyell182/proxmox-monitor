import { useState } from 'react'
import './create.css'
import type { Kind, Order, Recipe } from './createApi'
import { CreateForm } from './CreateForm'
import { chosenSource, emptyOrder, KINDS } from './order'
import { RecipePicker } from './RecipePicker'
import { RecipeSave } from './RecipeSave'
import { useCreate } from './useCreate'

interface Props {
  kind: Kind
  /** A proposal now waits for approval. */
  onProposed: () => void
}

/** Making machines by filling in a form, without having to describe it to an AI. */
export function CreatePanel({ kind, onProposed }: Props) {
  const { options, recipes, error, isBusy, propose, keep, remove } = useCreate()
  const [order, setOrder] = useState(() => emptyOrder(kind))
  // Counted up when a recipe is chosen, so that the form starts over with what is in it.
  const [filled, setFilled] = useState(0)
  const [chosen, setChosen] = useState('')
  const source = options ? chosenSource(options, order) : undefined
  const complete: Order = { ...order, source: source?.name ?? '' }

  function start(next: Order) {
    setOrder(next)
    setFilled((count) => count + 1)
  }

  return (
    <div className="create">
      <div className="actions">
        {KINDS.map((one) => (
          <button key={one.kind} type="button" className={`small ${one.kind === order.kind ? 'outline-accent' : ''}`} aria-pressed={one.kind === order.kind}
            onClick={() => { setChosen(''); start(emptyOrder(one.kind)) }}>{one.label}</button>
        ))}
      </div>
      {error && <p className="proposal__warning">{error}</p>}
      {options && <RecipePicker recipes={recipes} chosen={chosen} onChoose={(recipe: Recipe) => { setChosen(recipe.name); start(recipe.order) }} onRemove={remove} />}
      {options && !source && <p className="muted">Hiervoor staat niets klaar in Proxmox.</p>}
      {options && source && (
        <CreateForm key={`${order.kind}-${filled}`} order={complete} source={source} options={options} isBusy={isBusy}
          onChange={(changes) => setOrder((current) => ({ ...current, ...changes }))}
          onPropose={async () => { if (await propose(complete)) onProposed() }} />
      )}
      {options && source && (
        <RecipeSave key={`${chosen}-${filled}`} order={complete} chosen={chosen}
          onKeep={async (name, order) => { if (await keep(name, order)) setChosen(name) }} />
      )}
    </div>
  )
}
