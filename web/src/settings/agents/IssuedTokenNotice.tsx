// Shows a new token once, as the lines for agent.env.

import { useState } from 'react'
import { agentEnv } from './agentEnv'
import type { IssuedToken } from './agentsApi'

export function IssuedTokenNotice({ issued, onDone }: { issued: IssuedToken; onDone: () => void }) {
  const [isCopied, setIsCopied] = useState(false)
  const text = agentEnv(issued, window.location.origin)
  // Browsers only allow the clipboard over https or on localhost; else the text can be selected by hand.
  const copy = () => navigator.clipboard?.writeText(text).then(() => setIsCopied(true))
  return (
    <div className="note settings__token">
      <p><strong>Token voor {issued.siteId}.</strong> Je ziet het maar één keer. Zet deze regels in <code>agent.env</code> op die locatie.</p>
      <pre className="mono">{text}</pre>
      <div className="actions">
        <button type="button" className="primary small" onClick={copy}>{isCopied ? 'Gekopieerd' : 'Kopiëren'}</button>
        <button type="button" className="small" onClick={onDone}>Klaar</button>
      </div>
    </div>
  )
}
