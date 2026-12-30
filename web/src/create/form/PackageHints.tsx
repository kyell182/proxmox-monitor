// Points at package names that look like a typo.

import { meantPackage } from './packageHint'

interface Props {
  packages: string[]
  onFix: (wrong: string, right: string) => void
}

/** A question, not a correction: a package that looks like a typo may still be meant. */
export function PackageHints({ packages, onFix }: Props) {
  return packages.map((name) => {
    const meant = meantPackage(name)
    if (!meant) return null
    return (
      <p key={name} className="proposal__warning">
        <code>{name}</code>: bedoel je <code>{meant}</code>?{' '}
        <button type="button" className="small" onClick={() => onFix(name, meant)}>Gebruik {meant}</button>
      </p>
    )
  })
}
