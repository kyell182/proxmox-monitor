// The /tv address: a code to pair with, and after that the screen.

import { useCallback, useState } from 'react'
import { ScreenView } from '../ScreenView'
import { PairingScreen } from './PairingScreen'

const STORED_KEY = 'proxmox-monitor:tv-screen'
// Added to the address when this tv has to show another screen.
const AGAIN = 'nieuw'

function storedToken(): string | null {
  if (new URLSearchParams(window.location.search).has(AGAIN)) return null
  return localStorage.getItem(STORED_KEY)
}

/** A tv opened on the short address: it shows its screen, or a code when it has none. */
export function TvScreen() {
  const [token, setToken] = useState(storedToken)
  const remember = useCallback((paired: string) => {
    localStorage.setItem(STORED_KEY, paired)
    // Without this a reload would ask for a code again.
    window.history.replaceState(null, '', window.location.pathname)
    setToken(paired)
  }, [])
  const forget = useCallback(() => {
    localStorage.removeItem(STORED_KEY)
    setToken(null)
  }, [])
  return token ? <ScreenView token={token} onRevoked={forget} /> : <PairingScreen onPaired={remember} />
}
