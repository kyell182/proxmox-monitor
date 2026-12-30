// Gives a waiting tv this screen.

import { useState, type FormEvent } from 'react'
import { pairTv } from './screensApi'

const CODE_LENGTH = 6

/** Takes the code a tv shows and gives that tv this screen. */
export function PairTv({ screenId }: { screenId: string }) {
  const [code, setCode] = useState('')
  const [isPaired, setIsPaired] = useState(false)
  const [refusal, setRefusal] = useState<string | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    try {
      await pairTv(screenId, code)
      setIsPaired(true)
    } catch (refused) {
      setRefusal((refused as Error).message)
    }
  }
  if (isPaired) return <p className="note settings__pair">Gekoppeld. De tv toont het scherm binnen enkele seconden.</p>
  return (
    <form className="form settings__pair" onSubmit={(event) => void submit(event)}>
      <label>
        Code op de tv
        <input inputMode="numeric" autoComplete="off" placeholder="123456" maxLength={CODE_LENGTH} value={code} onChange={(event) => setCode(event.target.value.replace(/\D/g, ''))} />
      </label>
      {refusal && <p className="alert">{refusal}</p>}
      <div className="actions">
        <button type="submit" className="primary small" disabled={code.length !== CODE_LENGTH}>Koppelen</button>
      </div>
    </form>
  )
}
