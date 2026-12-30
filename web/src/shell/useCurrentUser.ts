// Loading, logged in or asked to log in.

import { useEffect, useState } from 'react'
import type { CurrentUser, UserLoader } from './currentUser'

export type UserState =
  | { status: 'loading' }
  | { status: 'login-required' }
  | { status: 'ready'; user: CurrentUser }
  | { status: 'error'; message: string }

export function useCurrentUser(loadUser: UserLoader, onLoginRequired: () => void): UserState {
  const [state, setState] = useState<UserState>({ status: 'loading' })

  useEffect(() => {
    let isCancelled = false
    loadUser()
      .then((user) => {
        if (isCancelled) return
        if (user) return setState({ status: 'ready', user })
        setState({ status: 'login-required' })
        onLoginRequired()
      })
      .catch((error) => {
        if (!isCancelled) setState({ status: 'error', message: error instanceof Error ? error.message : 'Onbekende fout' })
      })
    return () => {
      isCancelled = true
    }
  }, [loadUser, onLoginRequired])

  return state
}
