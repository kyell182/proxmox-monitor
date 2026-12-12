import { useState } from 'react'

/** A button for something that cannot be undone: the second click does it. */
export function ConfirmButton({ label, question, onConfirm }: { label: string; question: string; onConfirm: () => void }) {
  const [isAsking, setIsAsking] = useState(false)
  if (!isAsking) return <button type="button" className="small danger" onClick={() => setIsAsking(true)}>{label}</button>
  const confirm = () => {
    setIsAsking(false)
    onConfirm()
  }
  return (
    <span className="confirm">
      {question}
      <button type="button" className="small danger-solid" onClick={confirm}>Ja</button>
      <button type="button" className="small" onClick={() => setIsAsking(false)}>Nee</button>
    </span>
  )
}
