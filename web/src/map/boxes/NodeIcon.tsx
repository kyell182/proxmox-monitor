// The icons of the boxes.

export type IconKind = 'server' | 'bridge' | 'vm' | 'container'

const SHAPES: Record<IconKind, string> = {
  server: 'M4 4h16v7H4z M4 13h16v7H4z M7 7.5h.01 M7 16.5h.01',
  bridge: 'M3 8h18v8H3z M7 12h.01 M11 12h.01 M15 12h.01',
  vm: 'M3 5h18v11H3z M9 20h6 M12 16v4',
  container: 'M12 3l8 4.5v9L12 21l-8-4.5v-9z M4 7.5l8 4.5 8-4.5 M12 12v9',
}

export function NodeIcon({ kind }: { kind: IconKind }) {
  return (
    <span className="map-node__icon" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <path d={SHAPES[kind]} />
      </svg>
    </span>
  )
}
