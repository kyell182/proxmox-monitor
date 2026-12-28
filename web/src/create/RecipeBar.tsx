import { useState } from 'react'
import type { Order, Recipe } from './createApi'

interface Props {
  recipes: Recipe[]
  order: Order
  onChoose: (recipe: Recipe) => void
  onKeep: (name: string, order: Order) => void
  onRemove: (name: string) => void
}

/** Choose a kept form, or keep this one under a name. The same name replaces it. */
export function RecipeBar({ recipes, order, onChoose, onKeep, onRemove }: Props) {
  const [chosen, setChosen] = useState('')
  const [name, setName] = useState('')
  const isKept = recipes.some((recipe) => recipe.name === chosen)

  function choose(wanted: string) {
    setChosen(wanted)
    setName(wanted)
    const recipe = recipes.find((one) => one.name === wanted)
    if (recipe) onChoose(recipe)
  }

  return (
    <div className="create__recipes">
      {recipes.length > 0 && (
        <select aria-label="Recept" value={isKept ? chosen : ''} onChange={(event) => choose(event.target.value)}>
          <option value="">Kies een recept…</option>
          {recipes.map((recipe) => <option key={recipe.name}>{recipe.name}</option>)}
        </select>
      )}
      <input aria-label="Naam van het recept" placeholder="Naam van het recept" value={name} maxLength={60} onChange={(event) => setName(event.target.value)} />
      <button type="button" className="small" disabled={!name.trim() || !order.name} onClick={() => { setChosen(name.trim()); onKeep(name.trim(), order) }}>
        Bewaar als recept
      </button>
      {isKept && <button type="button" className="small quiet" onClick={() => onRemove(chosen)}>Verwijder recept</button>}
    </div>
  )
}
