// Choosing the account for new machines.

import { LoginFields, type Login } from './LoginFields'

export interface Choice extends Login {
  perMachine: boolean
  /** One name per line; empty gives gebruiker01, gebruiker02, ... */
  names: string
}

interface Props {
  choice: Choice
  machines: number
  allowsUsername: boolean
  requiresUsername?: boolean
  onChange: (choice: Choice) => void
}

/** One account for all new machines, or one each with a password the monitor makes. */
export function AccountChoice({ choice, machines, allowsUsername, requiresUsername, onChange }: Props) {
  const several = machines > 1 && allowsUsername
  return (
    <>
      {several && (
        <fieldset className="accounts__choice">
          <label className="inline"><input type="radio" checked={!choice.perMachine} onChange={() => onChange({ ...choice, perMachine: false })} />Eén account voor alle machines</label>
          <label className="inline"><input type="radio" checked={choice.perMachine} onChange={() => onChange({ ...choice, perMachine: true })} />Een account per machine</label>
        </fieldset>
      )}
      {!choice.perMachine && (
        <LoginFields login={choice} allowsUsername={allowsUsername} requiresUsername={requiresUsername} onChange={(login) => onChange({ ...choice, ...login })} />
      )}
      {choice.perMachine && (
        <label>
          Namen, één per regel ({machines} in totaal; leeg: gebruiker01, gebruiker02, …)
          <textarea rows={Math.min(machines, 8)} value={choice.names} onChange={(event) => onChange({ ...choice, names: event.target.value })} />
        </label>
      )}
    </>
  )
}
