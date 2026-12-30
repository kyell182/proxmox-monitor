// Copies a text.

import { useState } from 'react'

export function CopyButton({ text }: { text: string }) {
  const [label, setLabel] = useState('Kopiëren')
  // The browser only allows copying over https or on localhost.
  const copy = () => navigator.clipboard?.writeText(text).then(
    () => setLabel('Gekopieerd'),
    () => setLabel('Selecteer en kopieer zelf'),
  ) ?? setLabel('Selecteer en kopieer zelf')
  return <button type="button" className="small" onClick={() => void copy()}>{label}</button>
}
