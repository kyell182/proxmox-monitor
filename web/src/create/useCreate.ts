import { useCallback, useEffect, useState } from 'react'
import { fetchOptions, fetchRecipes, keepRecipe, proposeOrder, removeRecipe, type Options, type Order, type Recipe } from './createApi'

const message = (failure: unknown) => (failure instanceof Error ? failure.message : 'Onbekende fout')

/** What the form can offer and what is done with it. Read again every time the form opens, so free space is fresh. */
export function useCreate() {
  const [options, setOptions] = useState<Options | null>(null)
  const [recipes, setRecipes] = useState<Recipe[]>([])
  const [error, setError] = useState('')
  const [isBusy, setIsBusy] = useState(false)

  const readRecipes = useCallback(() => fetchRecipes().then(setRecipes), [])

  useEffect(() => {
    fetchOptions().then(setOptions).catch((failure) => setError(message(failure)))
    readRecipes().catch((failure) => setError(message(failure)))
  }, [readRecipes])

  async function attempt(action: () => Promise<unknown>): Promise<boolean> {
    setError('')
    setIsBusy(true)
    try {
      await action()
      return true
    } catch (failure) {
      setError(message(failure))
      return false
    } finally {
      setIsBusy(false)
    }
  }

  return {
    options,
    recipes,
    error,
    isBusy,
    propose: (order: Order) => attempt(() => proposeOrder(order)),
    keep: (name: string, order: Order) => attempt(async () => { await keepRecipe(name, order); await readRecipes() }),
    remove: (name: string) => attempt(async () => { await removeRecipe(name); await readRecipes() }),
  }
}
