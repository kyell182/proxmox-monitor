/** What the assistant is doing, in words, instead of the name of the tool it uses. */
const LABELS: Record<string, string> = {
  locaties: 'Bekijkt de locaties',
  problemen: 'Bekijkt de problemen',
  gasten: 'Bekijkt de machines',
  hardware: 'Bekijkt de hardware',
  verloop: 'Bekijkt het verloop',
  ranglijst: 'Vergelijkt de machines',
  verkeer_tussen_machines: 'Bekijkt het verkeer',
  klok: 'Kijkt hoe laat het is',
  sjablonen: 'Kijkt wat er klaarstaat',
  beheerbare_machines: 'Kijkt wat er mag',
  momentopnames: 'Bekijkt de momentopnames',
  meldregels: 'Bekijkt de meldregels',
  voorstel_status: 'Kijkt naar de voorstellen',
}

export const toolLabel = (tool: string): string => `${LABELS[tool] ?? (tool.startsWith('stel_') ? 'Zet een voorstel klaar' : 'Zoekt iets op')}…`
