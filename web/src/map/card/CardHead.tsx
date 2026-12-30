// The top of an info card.

export function CardHead({ name, state }: { name: string; state: string }) {
  return (
    <div className="map-card__head">
      <strong>{name}</strong>
      <span className="muted">{state}</span>
    </div>
  )
}
