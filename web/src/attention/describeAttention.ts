import type { AttentionItem } from './attention'
import { formatPercent } from '../shared/formatFigures'

export function describeAttention(item: AttentionItem): { title: string; advice: string } {
  switch (item.reason) {
    case 'agent_offline':
      return { title: 'Geen meting meer ontvangen', advice: 'Controleer of de Proxmox-server bereikbaar is, of dat de agent in dat netwerk nog draait.' }
    case 'node_offline':
      return { title: `Server ${item.subjectName} is niet bereikbaar`, advice: 'Controleer stroom en netwerk van de server. Gasten op deze server draaien niet.' }
    case 'always_on_stopped':
      return { title: `${item.subjectName} staat uit`, advice: 'Dit moet altijd aan staan. Start het, of haal de tag \'always-on\' in Proxmox weg als dat niet meer zo is.' }
    case 'memory_high':
      return { title: `${item.subjectName}: geheugen ${formatPercent(item.value)} vol`, advice: 'Geef meer geheugen of kijk welk programma er veel gebruikt.' }
    case 'storage_high':
      return { title: `Opslag ${item.subjectName} ${formatPercent(item.value)} vol`, advice: 'Ruim bestanden of back-ups op, of voeg opslag toe voordat hij vol is.' }
  }
}
