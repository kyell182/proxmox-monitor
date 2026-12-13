/** A choice the browser remembers, shared by everything in the window that shows or changes it. */
export function createPreference<Value extends string>(key: string, isValid: (value: string | null) => value is Value, fallback: () => Value) {
  let current = stored() ?? fallback()
  const listeners = new Set<() => void>()

  function stored(): Value | null {
    try {
      const value = localStorage.getItem(key)
      return isValid(value) ? value : null
    } catch {
      // Storage can be unavailable (private mode, blocked data): then the fallback applies.
      return null
    }
  }

  return {
    get: () => current,
    set(value: Value): void {
      current = value
      try {
        localStorage.setItem(key, value)
      } catch {
        // Not remembered, still applied.
      }
      listeners.forEach((listener) => listener())
    },
    subscribe(listener: () => void): () => void {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
  }
}
