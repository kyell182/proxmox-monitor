// Short facts that explain what the figures mean.

const FACTS: [string, string][] = [
  ['Verversen', 'Verbruik en verkeer om de paar seconden. Schijven, pools, back-ups en taken om de tien minuten.'],
  ['Stil', 'Een locatie met een agent die een minuut niets stuurt, toont de laatste cijfers en krijgt een probleem.'],
  ['Kleuren', 'Groen is in orde, oranje vraagt aandacht, rood moet nu bekeken worden.'],
  ['Vol', 'Geheugen en opslag geven standaard vanaf 90% een probleem. Een beheerder past dat aan onder Instellingen.'],
  ['Schijf van een VM', 'Zonder guest agent weet Proxmox niet hoe vol die is. Daarom wordt de opslag bewaakt.'],
  ['Back-ups', 'Een mislukte back-up die later wel lukte, staat zo aangeduid op het tabblad Hardware.'],
  ['AI', 'De AI leest en doet voorstellen. Uitvoeren gebeurt alleen als een beheerder op de knop drukt.'],
]

const LINE_FACTS: [string, string][] = [
  ['Richting', 'Download (naar de machine) en upload (van de machine) bewegen apart, standaard blauw en oranje. Een VLAN-lijn houdt haar VLAN-kleur.'],
  ['Drukte', 'Vergeleken met de drukste machine op de kaart, en minstens met 1 Mbps. Hoe drukker, hoe dikker, sneller en voller de lijn.'],
  ['Pingen', 'Aan te vinken. Een ring valt op het vak bij download en vertrekt bij upload, vaker naarmate het drukker is.'],
  ['Blijft branden', 'Vanaf de gekozen snelheid blijft de ring staan. Zakt het verkeer, dan pingt het weer.'],
  ['Instellen', 'Bij Lijnen in de werkbalk van de kaart. Voor een tv per scherm, onder Instellingen → Schermen.'],
]

function Facts({ title, facts }: { title: string; facts: [string, string][] }) {
  return (
    <section className="card">
      <h2>{title}</h2>
      <dl className="info-facts">
        {facts.map(([term, meaning]) => (
          <div key={term}>
            <dt>{term}</dt>
            <dd>{meaning}</dd>
          </div>
        ))}
      </dl>
    </section>
  )
}

export function GoodToKnow() {
  return (
    <>
      <Facts title="De lijnen op de kaart" facts={LINE_FACTS} />
      <Facts title="Goed om te weten" facts={FACTS} />
    </>
  )
}
