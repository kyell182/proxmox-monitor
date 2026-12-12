import { useValue } from './useValue'

/** A list from the server, read once and again after every change. */
export function useLoaded<Item>(load: () => Promise<Item[]>) {
  const { value, error, reload } = useValue(load)
  return { items: value ?? null, error, reload }
}
