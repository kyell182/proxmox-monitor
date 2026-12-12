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
    case 'disk_failing':
      return { title: `Schijf ${item.subjectName}: ${item.detail}`, advice: 'Zorg voor een back-up en vervang deze schijf. Kijk op het tabblad Hardware voor het serienummer.' }
    case 'disk_watch':
      return { title: `Schijf ${item.subjectName}: ${item.detail}`, advice: 'Houd deze schijf in de gaten en controleer de koeling.' }
    case 'pool_degraded':
      return { title: `Pool ${item.subjectName} is ${item.detail}`, advice: 'Een schijf van de pool doet niet mee. Kijk met zpool status op de server.' }
    case 'pool_errors':
      return { title: `Pool ${item.subjectName}: ${item.value} datafouten`, advice: 'Er zijn beschadigde bestanden. Zet ze terug uit een back-up; zpool status -v toont welke.' }
    case 'backup_job_off':
      return { title: `Back-upjob naar ${item.subjectName} staat uit`, advice: 'Zet hem in Proxmox aan onder Datacenter, Backup, als dat niet bewust is.' }
    case 'guest_not_backed_up':
      return { title: `Zonder back-up: ${item.subjectName}`, advice: 'Voeg ze toe aan een back-upjob in Proxmox.' }
    case 'certificate_expiring':
      return { title: `Certificaat van ${item.subjectName} verloopt over ${item.value} dagen`, advice: 'Vernieuw het certificaat van de Proxmox-server.' }
  }
}
