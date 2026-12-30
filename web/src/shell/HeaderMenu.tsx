// The menu behind the gear.

import type { CurrentUser } from './currentUser'
import { GearIcon } from './GearIcon'
import './shell.css'
import { ThemeToggle } from './ThemeToggle'
import { useDropdown } from './useDropdown'
import { UserMenu } from './UserMenu'

interface Props {
  user: CurrentUser | null
  onLogOut: () => void
  onOpenSettings: () => void
}

/** Everything about the page itself, behind one button. */
export function HeaderMenu({ user, onLogOut, onOpenSettings }: Props) {
  const { isOpen, frame, toggle, close } = useDropdown()
  const openSettings = () => {
    close()
    onOpenSettings()
  }
  return (
    <span className="header-menu" ref={frame}>
      <button className="small header-menu__button" aria-label="Menu" aria-expanded={isOpen} onClick={toggle}><GearIcon /></button>
      {/* Stays on the page while closed: the theme is applied by what is in it. */}
      <div className="header-menu__panel" hidden={!isOpen}>
        {user && <UserMenu user={user} onLogOut={onLogOut} />}
        {user?.role === 'admin' && <button className="small" onClick={openSettings}>Instellingen</button>}
        <ThemeToggle />
      </div>
    </span>
  )
}
