import { useState } from 'react'
import { useValue } from '../useValue'
import { DeviceControls } from './DeviceControls'
import { readPush, switchPush } from './pushApi'

/** Notifications on phone or computer. Off until an admin switches them on. */
export function PushSection() {
  const { value: push, error, reload } = useValue(readPush)
  const [failure, setFailure] = useState<string | null>(null)
  const change = async (isEnabled: boolean) => {
    try {
      await switchPush(isEnabled)
      setFailure(null)
    } catch (refused) {
      setFailure((refused as Error).message)
    }
    await reload()
  }
  return (
    <section className="card">
      <h2>Pushmeldingen</h2>
      <p className="muted">Een melding op telefoon of pc, ook als de monitor niet openstaat. Ze gaat via de pushdienst van de browser (Google, Apple of Mozilla), versleuteld.</p>
      {(error ?? failure) && <p className="alert">{error ?? failure}</p>}
      {push && (
        <label className="inline"><input type="checkbox" checked={push.isEnabled} onChange={(event) => void change(event.target.checked)} />Pushmeldingen aan</label>
      )}
      {push?.isEnabled && (
        <>
          <p className="muted">{push.deviceCount} {push.deviceCount === 1 ? 'toestel' : 'toestellen'} aangemeld. Kies per meldregel "Ook als pushmelding".</p>
          {push.lastError && <p className="alert">{push.lastError}</p>}
          <DeviceControls push={push} onChanged={() => void reload()} />
        </>
      )}
    </section>
  )
}
