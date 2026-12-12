import { useCallback, useEffect, useState } from 'react'

/** A list from the server, read once and again after every change. */
export function useLoaded<Item>(load: () => Promise<Item[]>) {
  const [items, setItems] = useState<Item[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  const reload = useCallback(async () => {
    try {
      setItems(await load())
      setError(null)
    } catch (failure) {
      setError((failure as Error).message)
    }
  }, [load])

  useEffect(() => {
    void reload()
  }, [reload])

  return { items, error, reload }
}
