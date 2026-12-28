import { useState, type ReactNode } from 'react'
import { Tabs } from '../shared/Tabs'
import { AgentsSection } from './agents/AgentsSection'
import { AiSection } from './ai/AiSection'
import { ReviewSection } from './ai/ReviewSection'
import { EducationSection } from './ai/EducationSection'
import { LimitsSection } from './ai/LimitsSection'
import { VlanSection } from './ai/VlanSection'
import { MailSection } from './alerts/MailSection'
import { RulesSection } from './alerts/RulesSection'
import { ThresholdsSection } from './alerts/ThresholdsSection'
import { ConnectionsSection } from './connections/ConnectionsSection'
import { OverviewSection } from './overview/OverviewSection'
import { ScreensSection } from './screens/ScreensSection'
import { ScriptKeySection } from './scripts/ScriptKeySection'
import { PushSection } from './push/PushSection'
import { WebhookSection } from './webhook/WebhookSection'

type TabId = 'overview' | 'connections' | 'alerts' | 'channels' | 'ai' | 'screens'

const TABS: { id: TabId; label: string; content: ReactNode }[] = [
  { id: 'overview', label: 'Overzicht', content: <OverviewSection /> },
  { id: 'connections', label: 'Verbindingen', content: <><ConnectionsSection /><AgentsSection /><ScriptKeySection /></> },
  { id: 'alerts', label: 'Meldingen', content: <><RulesSection /><ThresholdsSection /></> },
  { id: 'channels', label: 'E-mail en webhook', content: <><MailSection /><WebhookSection /><PushSection /></> },
  { id: 'ai', label: 'AI', content: <><AiSection /><ReviewSection /><LimitsSection /><VlanSection /><EducationSection /></> },
  { id: 'screens', label: 'Schermen', content: <ScreensSection /> },
]

export function SettingsTabs() {
  const [active, setActive] = useState<TabId>('overview')
  return (
    <>
      <Tabs tabs={TABS} active={active} onChoose={setActive} />
      {/* All stay on the page, so that switching never throws away what was typed. The overview only
          reads, and is drawn when asked for so that it shows what was just saved. */}
      {TABS.map(({ id, label, content }) => (
        <div key={id} className="settings__panel" role="tabpanel" aria-label={label} hidden={id !== active}>{(id !== 'overview' || id === active) && content}</div>
      ))}
    </>
  )
}
