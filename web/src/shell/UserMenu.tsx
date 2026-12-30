// Who is logged in, and logging out.

import type { CurrentUser } from './currentUser'

const ROLE_LABELS = { admin: 'beheerder', viewer: 'kijker' }

export function UserMenu({ user, onLogOut }: { user: CurrentUser; onLogOut: () => void }) {
  return (
    <div className="user-menu">
      <span><strong>{user.name}</strong><span className="muted">{ROLE_LABELS[user.role]}</span></span>
      <button className="quiet small" onClick={onLogOut}>Uitloggen</button>
    </div>
  )
}
