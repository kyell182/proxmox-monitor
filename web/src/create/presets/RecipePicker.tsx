// Choosing and removing a preset.

import type { Recipe } from '../createApi'

interface Props {
  recipes: Recipe[]
  chosen: string
  onChoose: (recipe: Recipe) => void
  onRemove: (name: string) => void
}

/** Fill the form with a kept one. */
export function RecipePicker({ recipes, chosen, onChoose, onRemove }: Props) {
  if (recipes.length === 0) return null
  const isKept = recipes.some((recipe) => recipe.name === chosen)

  function choose(wanted: string) {
    const recipe = recipes.find((one) => one.name === wanted)
    if (recipe) onChoose(recipe)
  }

  return (
    <div className="create__recipes">
      <select aria-label="Voorinstelling" value={isKept ? chosen : ''} onChange={(event) => choose(event.target.value)}>
        <option value="">Kies een voorinstelling…</option>
        {recipes.map((recipe) => <option key={recipe.name}>{recipe.name}</option>)}
      </select>
      {isKept && <button type="button" className="small quiet" onClick={() => onRemove(chosen)}>Verwijder voorinstelling</button>}
    </div>
  )
}
