const FACTS: [string, string][] = [
  ['Verversen', 'Verbruik en verkeer om de paar seconden. Schijven, pools, back-ups en taken om de tien minuten.'],
  ['Stil', 'Een locatie met een agent die een minuut niets stuurt, toont de laatste cijfers en krijgt een probleem.'],
  ['Kleuren', 'Groen is in orde, oranje vraagt aandacht, rood moet nu bekeken worden.'],
  ['Vol', 'Geheugen en opslag geven standaard vanaf 90% een probleem. Een beheerder past dat aan onder Instellingen.'],
  ['Schijf van een VM', 'Zonder guest agent weet Proxmox niet hoe vol die is. Daarom wordt de opslag bewaakt.'],
  ['Back-ups', 'Een mislukte back-up die later wel lukte, staat zo aangeduid op het tabblad Hardware.'],
  ['AI', 'De AI leest en doet voorstellen. Uitvoeren gebeurt alleen als een beheerder op de knop drukt.'],
]

export function GoodToKnow() {
  return (
    <section className="card">
      <h2>Goed om te weten</h2>
      <dl className="info-facts">
        {FACTS.map(([term, meaning]) => (
          <div key={term}>
            <dt>{term}</dt>
            <dd>{meaning}</dd>
          </div>
        ))}
      </dl>
    </section>
  )
}
