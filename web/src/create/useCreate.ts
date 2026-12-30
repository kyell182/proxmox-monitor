// Everything the form for new machines needs from the server.

import { useCallback, useEffect, useState } from 'react'
import { fetchRecipes, keepRecipe, removeRecipe, type Order, type Recipe } from './createApi'
import { useLocationOptions } from './useLocationOptions'

const message = (failure: unknown) => (failure instanceof Error ? failure.message : 'Onbekende fout')

/** What the form can offer and what is done with it. Read again every time the form opens, so free space is fresh. */
export function useCreate(wanted: string) {
  const [recipes, setRecipes] = useState<Recipe[]>([])
  const [error, setError] = useState('')

  const readRecipes = useCallback(() => fetchRecipes().then(setRecipes), [])

  const places = useLocationOptions(wanted)

  useEffect(() => {
    readRecipes().catch((failure) => setError(message(failure)))
  }, [readRecipes])

  async function attempt(action: () => Promise<unknown>): Promise<boolean> {
    setError('')
    try {
      await action()
      return true
    } catch (failure) {
      setError(message(failure))
      return false
    }
  }

  return {
    ...places,
    recipes,
    error: error || places.error,
    keep: (name: string, order: Order) => attempt(async () => { await keepRecipe(name, order); await readRecipes() }),
    remove: (name: string) => attempt(async () => { await removeRecipe(name); await readRecipes() }),
  }
}
