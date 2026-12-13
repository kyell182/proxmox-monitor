import { AgentsSection } from './agents/AgentsSection'
import { MailSection } from './alerts/MailSection'
import { RulesSection } from './alerts/RulesSection'
import { ThresholdsSection } from './alerts/ThresholdsSection'
import { ConnectionsSection } from './connections/ConnectionsSection'
import { ScreensSection } from './screens/ScreensSection'
import { ScriptKeySection } from './scripts/ScriptKeySection'
import { WebhookSection } from './webhook/WebhookSection'
import './settings.css'

export function SettingsPage({ onBack }: { onBack: () => void }) {
  return (
    <div className="page">
      <button className="quiet small" onClick={onBack}>← Terug naar de locaties</button>
      <h1>Instellingen</h1>
      <ConnectionsSection />
      <AgentsSection />
      <ScreensSection />
      <MailSection />
      <WebhookSection />
      <RulesSection />
      <ThresholdsSection />
      <ScriptKeySection />
    </div>
  )
}
