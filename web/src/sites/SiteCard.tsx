// The card of one location on the first page.

import { useId } from 'react'
import { worstSeverity } from '../attention/collectAttention'
import type { AttentionItem } from '../attention/attention'
import { Meter } from '../guests/Meter'
import { Sparkline } from '../history/Sparkline'
import { formatAge, formatRate } from '../shared/formatFigures'
import type { Site } from './site'
import { summarizeSite } from './summarizeSite'

interface SiteCardProps {
  site: Site
  attention: AttentionItem[]
  onOpen: () => void
}

function toneOf(site: Site, attention: AttentionItem[]): 'ok' | 'warning' | 'error' {
  if (!site.agentOnline) return 'error'
  return worstSeverity(attention) ?? 'ok'
}

function AttentionCount({ count }: { count: number }) {
  if (count === 0) return <span className="chip">In orde</span>
  return <span className="chip chip--warn">{count} {count === 1 ? 'melding' : 'meldingen'}</span>
}

function LabeledMeter({ caption, label, fraction }: { caption: string; label: string; fraction: number }) {
  return (
    <span className="site-card__row">
      <span className="muted">{caption}</span>
      <Meter label={label} fraction={fraction} />
    </span>
  )
}

/** The card is one button: its name says what it does, its description what is on it. */
export function SiteCard({ site, attention, onOpen }: SiteCardProps) {
  const summary = summarizeSite(site)
  const contentId = useId()
  return (
    <button className={`site-card site-card--${toneOf(site, attention)}`} onClick={onOpen} aria-label={`Open ${site.name}`}
      aria-describedby={`${contentId}-state ${contentId}-counts ${contentId}-body`}>
      <span className="site-card__head">
        <strong>{site.name}</strong>
        <span id={`${contentId}-state`}><AttentionCount count={attention.length} /></span>
      </span>
      <span id={`${contentId}-counts`} className="site-card__counts">{site.nodes.length} {site.nodes.length === 1 ? 'server' : 'servers'} · {summary.running} aan · {summary.stopped} uit</span>
      {site.agentOnline ? (
        <span id={`${contentId}-body`} className="site-card__body">
          <LabeledMeter caption="Processor" label={`Processor van ${site.name}`} fraction={summary.cpu} />
          <LabeledMeter caption="Geheugen" label={`Geheugen van ${site.name}`} fraction={summary.memory} />
          <LabeledMeter caption="Opslag" label={`Opslag van ${site.name}`} fraction={summary.storage} />
          <Sparkline siteId={site.id} />
          <span className="muted mono">↓ {formatRate(summary.downloadBitsPerSecond)} ↑ {formatRate(summary.uploadBitsPerSecond)}</span>
        </span>
      ) : (
        <span id={`${contentId}-body`} className="muted">Laatste meting {formatAge(site.secondsSinceReport)}</span>
      )}
    </button>
  )
}
