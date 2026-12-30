// Shows the link of a screen.

import { useEffect, useState } from 'react'

export function ScreenLinkNotice({ name, link, onDone }: { name: string; link: string; onDone: () => void }) {
  const [isCopied, setIsCopied] = useState(false)
  // Browsers only allow the clipboard over https or on localhost; else the text can be selected by hand.
  const copy = () => navigator.clipboard?.writeText(link).then(() => setIsCopied(true), () => setIsCopied(false))
  // Copied right away; where the browser refuses that, the button below does it.
  useEffect(() => {
    navigator.clipboard?.writeText(link).then(() => setIsCopied(true), () => undefined)
  }, [link])
  return (
    <div className="note settings__token">
      <p>
        <strong>Link voor {name}.</strong> Open hem op dat scherm en druk op F11. Wie de link heeft, kan de gegevens
        van de gekozen locaties bekijken, zonder in te loggen.
      </p>
      <pre className="mono">{link}</pre>
      <div className="actions">
        <button type="button" className="primary small" onClick={copy}>{isCopied ? 'Gekopieerd' : 'Kopiëren'}</button>
        <a href={link} target="_blank" rel="noreferrer">Openen</a>
        <button type="button" className="small" onClick={onDone}>Klaar</button>
      </div>
    </div>
  )
}
