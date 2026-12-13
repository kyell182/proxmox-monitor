import { useCallback, useState } from 'react'
import { useValue } from '../useValue'
import { testPush, type Push } from './pushApi'
import { canReceive, currentSubscription, subscribe, unsubscribe } from './thisDevice'

type Message = { text: string; isError: boolean } | null

const readSubscription = () => (canReceive() ? currentSubscription() : Promise.resolve(null))

/** Signing this browser up or off, and trying it out. */
export function DeviceControls({ push, onChanged }: { push: Push; onChanged: () => void }) {
  const { value: subscription, reload } = useValue(useCallback(readSubscription, []))
  const [message, setMessage] = useState<Message>(null)
  const run = async (action: () => Promise<void>, done: string) => {
    setMessage(null)
    try {
      await action()
      setMessage({ text: done, isError: false })
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
    await reload()
    onChanged()
  }
  if (!canReceive()) {
    return <p className="alert">Deze browser kan hier geen pushmeldingen ontvangen. Open de monitor via https; op een iPhone zet je hem eerst op het beginscherm.</p>
  }
  return (
    <>
      {message && <p className={message.isError ? 'alert' : 'settings__ok'}>{message.text}</p>}
      <div className="actions">
        {subscription ? (
          <button type="button" className="small" onClick={() => void run(() => unsubscribe(subscription), 'Dit toestel krijgt geen meldingen meer.')}>Dit toestel afmelden</button>
        ) : (
          <button type="button" className="primary small" onClick={() => void run(() => subscribe(push.publicKey), 'Dit toestel is aangemeld.')}>Meldingen op dit toestel</button>
        )}
        {push.deviceCount > 0 && <button type="button" className="small" onClick={() => void run(testPush, 'Proefmelding verstuurd.')}>Proefmelding</button>}
      </div>
    </>
  )
}
