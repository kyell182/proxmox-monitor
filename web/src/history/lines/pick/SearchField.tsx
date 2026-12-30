// Searching in a long list of lines.

export function SearchField({ value, onChange, count }: { value: string; onChange: (value: string) => void; count: number }) {
  return (
    <input type="search" className="history-search" aria-label="Zoek op naam" placeholder={`Zoek in ${count} op naam…`} value={value} onChange={(event) => onChange(event.target.value)} />
  )
}
