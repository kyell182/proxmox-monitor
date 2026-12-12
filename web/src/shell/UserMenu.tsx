import type { CurrentUser } from './currentUser'

const ROLE_LABELS = { admin: 'beheerder', viewer: 'kijker' }

export function UserMenu({ user, onLogOut }: { user: CurrentUser; onLogOut: () => void }) {
  return (
    <span className="user-menu">
      <span className="muted">{user.name} · {ROLE_LABELS[user.role]}</span>
      <button className="small" onClick={onLogOut}>Uitloggen</button>
    </span>
  )
}
