// The server enforces these too.
const MIN_PASSWORD_LENGTH = 8
const USERNAME_PATTERN = '[a-z_][a-z0-9_\\-]{0,31}'

export interface Login {
  username: string
  password: string
  rootPassword: string
}

interface Props {
  login: Login
  allowsUsername: boolean
  requiresUsername?: boolean
  onChange: (login: Login) => void
}

/** The account to log in with on the new machines. */
export function LoginFields({ login, allowsUsername, requiresUsername, onChange }: Props) {
  const who = login.username && login.username !== 'root' ? login.username : 'root'
  return (
    <>
      {allowsUsername && (
        <label>
          Gebruikersnaam voor de nieuwe machines
          <input autoComplete="off" autoCapitalize="none" required={requiresUsername} placeholder={requiresUsername ? '' : 'root'} pattern={USERNAME_PATTERN} value={login.username}
            title="Kleine letters, cijfers, - en _, niet beginnend met een cijfer"
            onChange={(event) => onChange({ ...login, username: event.target.value })} />
        </label>
      )}
      <label>
        Nieuw wachtwoord voor {requiresUsername ? login.username || 'de gebruiker' : who}
        <input type="password" autoComplete="new-password" required minLength={MIN_PASSWORD_LENGTH} value={login.password}
          onChange={(event) => onChange({ ...login, password: event.target.value })} />
      </label>
      {who !== 'root' && !requiresUsername && (
        <label>
          Wachtwoord voor root (mag leeg)
          <input type="password" autoComplete="new-password" minLength={MIN_PASSWORD_LENGTH} value={login.rootPassword}
            onChange={(event) => onChange({ ...login, rootPassword: event.target.value })} />
        </label>
      )}
    </>
  )
}
