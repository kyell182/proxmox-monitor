/** A short table of label and value; rows without a value are left out. */
export function FactList({ rows }: { rows: [label: string, value: string | null][] }) {
  return (
    <dl className="map-card__facts">
      {rows.map(([label, value]) => value !== null && (
        <div key={label}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  )
}
