// The Settings page.

import './settings.css'
import { SettingsTabs } from './SettingsTabs'

export function SettingsPage({ onBack }: { onBack: () => void }) {
  return (
    <div className="page">
      <button className="quiet small" onClick={onBack}>← Terug naar de locaties</button>
      <h1>Instellingen</h1>
      <SettingsTabs />
    </div>
  )
}
