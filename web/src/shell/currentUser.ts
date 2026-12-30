// Who is logged in, asked of the server.

export type Role = 'admin' | 'viewer'

export interface CurrentUser {
  username: string
  name: string
  role: Role
}

export type UserLoader = () => Promise<CurrentUser | null>

/** Null means nobody is logged in yet. */
export const fetchCurrentUser: UserLoader = async () => {
  const response = await fetch('/auth/me')
  if (response.status === 401) return null
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return response.json()
}

export async function logOut(): Promise<void> {
  await fetch('/auth/logout', { method: 'POST' })
  window.location.assign('/')
}

export function goToLogin(): void {
  window.location.assign('/auth/login')
}
