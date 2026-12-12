import { useCallback, useEffect, useState } from 'react'

/** Something from the server, read once and again after every change. */
export function useValue<Value>(load: () => Promise<Value>) {
  const [value, setValue] = useState<Value | undefined>(undefined)
  const [error, setError] = useState<string | null>(null)

  const reload = useCallback(async () => {
    try {
      setValue(await load())
      setError(null)
    } catch (failure) {
      setError((failure as Error).message)
    }
  }, [load])

  useEffect(() => {
    void reload()
  }, [reload])

  return { value, error, reload }
}
