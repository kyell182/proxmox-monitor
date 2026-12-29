import { useState } from 'react'
import './create.css'
import type { Kind, Order, Recipe } from './createApi'
import { CreateForm } from './form/CreateForm'
import { chosenSource, emptyOrder, KINDS } from './order'
import { RecipePicker } from './presets/RecipePicker'
import { RecipeSave } from './presets/RecipeSave'
import { useCreate } from './useCreate'

/** Per kind: what has to be in Proxmox before this form can make anything. */
const MISSING: Record<Kind, string> = {
  vm: 'Er staat nog geen cloud-image in Proxmox. Download er een bij de opslag onder Import en open dit venster opnieuw.',
  iso: 'Er staat nog geen ISO in Proxmox. Zet er een bij de opslag onder ISO Images en open dit venster opnieuw.',
  container: 'Er staat nog geen containersjabloon in Proxmox. Download er een bij de opslag onder CT Templates en open dit venster opnieuw.',
  clone: 'Er is nog niets om te kopiëren. Geef in Proxmox een sjabloon de tag ai-template en zet het in de pool van de monitor.',
}

interface Props {
  kind: Kind
  /** A form that was refused, to correct it. */
  initial?: Order
  initialLocation?: string
  onSubmit: (order: Order, location: string) => void
}

/** Making machines by filling in a form, without having to describe it to an AI. */
export function CreatePanel({ kind, initial, initialLocation = '', onSubmit }: Props) {
  const { locations, location, setLocation, options, recipes, error, keep, remove } = useCreate(initialLocation)
  const [order, setOrder] = useState(() => initial ?? emptyOrder(kind))
  // Counted up when a recipe is chosen, so that the form starts over with what is in it.
  const [filled, setFilled] = useState(0)
  const [chosen, setChosen] = useState('')
  const source = options ? chosenSource(options, order) : undefined
  // The layout is set by a script, so it only goes along where one can run.
  const auto = order.kind === 'iso' && !!options?.autoInstall && !!source?.auto && order.auto
  const byAi = order.kind === 'iso' && !auto && !!options?.screenInstall && !source?.auto && !!order.byAi
  const hasKeyboard = auto || (order.kind === 'vm' && !!options?.vmScripts && order.start)
  // What was typed for an automatic installation does not go along once that is off.
  const software = order.kind === 'iso' && !auto ? { fixedAddress: null, ...(byAi ? {} : { packages: [], script: '' }) } : {}
  const exercise = !!options?.exercises && order.script !== '' && order.exercise
  const complete: Order = { ...order, ...software, exercise, source: source?.name ?? '', auto, byAi, start: auto || byAi || order.start, keyboard: hasKeyboard ? order.keyboard : '' }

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
      {locations.length > 1 && (
        <label>
          Locatie
          <select value={location} onChange={(event) => setLocation(event.target.value)}>
            {locations.map((place) => <option key={place.id} value={place.id}>{place.name}</option>)}
          </select>
        </label>
      )}
      {error && <p className="proposal__warning">{error}</p>}
      {!options && !error && <p className="muted">Kijken wat er in Proxmox klaarstaat…</p>}
      {options && <RecipePicker recipes={recipes} chosen={chosen} onChoose={(recipe: Recipe) => { setChosen(recipe.name); start(recipe.order) }} onRemove={remove} />}
      {options && !source && <p className="muted">{MISSING[order.kind]}</p>}
      {options && source && (
        <CreateForm key={`${location}-${order.kind}-${filled}`} order={complete} source={source} options={options}
          onChange={(changes) => setOrder((current) => ({ ...current, ...changes }))}
          onPropose={() => onSubmit(complete, location)} />
      )}
      {options && source && (
        <RecipeSave key={`${chosen}-${filled}`} order={complete} chosen={chosen}
          onKeep={async (name, order) => { if (await keep(name, order)) setChosen(name) }} />
      )}
    </div>
  )
}
