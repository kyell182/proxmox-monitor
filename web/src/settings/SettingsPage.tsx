import { AgentsSection } from './agents/AgentsSection'
import { ConnectionsSection } from './connections/ConnectionsSection'
import { ScreensSection } from './screens/ScreensSection'
import './settings.css'

export function SettingsPage({ onBack }: { onBack: () => void }) {
  return (
    <div className="page">
      <button className="quiet small" onClick={onBack}>← Terug naar de locaties</button>
      <h1>Instellingen</h1>
      <ConnectionsSection />
      <AgentsSection />
      <ScreensSection />
    </div>
  )
}
