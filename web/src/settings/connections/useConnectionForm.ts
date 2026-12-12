import { useState } from 'react'
import { fieldsFor, toInput, type ConnectionFields } from './formFields'
import { checkConnection, saveConnection, type CheckResult, type Connection } from './connectionsApi'

/** What is typed, and what the server said about it. */
export function useConnectionForm(connection: Connection | null, onSaved: () => void) {
  const [fields, setFields] = useState(() => fieldsFor(connection))
  const [result, setResult] = useState<CheckResult | null>(null)
  const [isBusy, setIsBusy] = useState(false)
  const id = connection?.id ?? null

  const run = async (action: () => Promise<CheckResult | null>) => {
    setIsBusy(true)
    try {
      setResult(await action())
    } catch (failure) {
      setResult({ ok: false, message: (failure as Error).message })
    }
    setIsBusy(false)
  }

  return {
    fields,
    result,
    isBusy,
    change: (changes: Partial<ConnectionFields>) => setFields((current) => ({ ...current, ...changes })),
    test: () => run(() => checkConnection(toInput(fields), id)),
    save: () =>
      run(async () => {
        await saveConnection(toInput(fields), id)
        onSaved()
        return null
      }),
  }
}
