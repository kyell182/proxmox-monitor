import type { FormEvent } from 'react'
import { AddressFields } from './AddressFields'
import type { Options, Order, Source } from '../createApi'
import { KeyboardField } from './KeyboardField'
import { NestingField } from './NestingField'
import { NumberField } from './NumberField'
import { IsoInstall } from './IsoInstall'
import { fitOf, KINDS, sourcesOf } from '../order'
import { SizeFields } from './SizeFields'
import { SoftwareFields } from './SoftwareFields'
import { TagsField } from './TagsField'

// A machine name is a host name: a space or underscore becomes a hyphen while typing.
const NAME_RULE = 'Alleen kleine letters, cijfers en koppeltekens, en geen koppelteken vooraan of achteraan.'

const hostName = (typed: string) => typed.toLowerCase().replace(/[\s_]+/g, '-')

interface Props {
  order: Order
  source: Source
  options: Options
  onChange: (changes: Partial<Order>) => void
  onPropose: () => void
}

export function CreateForm({ order, source, options, onChange, onPropose }: Props) {
  const fit = fitOf(options, order, source)
  // An ISO only takes software when it installs by itself or an AI installs it.
  const takesSoftware = order.kind === 'vm' || order.kind === 'container' || order.auto || order.byAi
  const scripts = order.byAi ? !!options.screenScripts : order.kind === 'vm' ? options.vmScripts : options.containerScripts
  const canInstall = takesSoftware && scripts

  function submit(event: FormEvent) {
    event.preventDefault()
    onPropose()
  }

  return (
    <form className="create__form" onSubmit={submit}>
      <label>
        {KINDS.find((one) => one.kind === order.kind)?.source}
        <select value={source.name} onChange={(event) => onChange({ source: event.target.value })}>
          {sourcesOf(options, order.kind).map((one) => <option key={one.name}>{one.name}</option>)}
        </select>
      </label>
      <div className="create__grid">
        <label>
          Aantal
          <input type="number" min={1} max={options.limits.machines} required value={order.count || ''} onChange={(event) => onChange({ count: Number(event.target.value) })} />
        </label>
        <label>
          Naam
          <input required value={order.name} maxLength={32} pattern="[a-z0-9]([a-z0-9\-]*[a-z0-9])?" title="" placeholder="bv. web" autoComplete="off"
            onInvalid={(event) => event.currentTarget.validity.patternMismatch && event.currentTarget.setCustomValidity(NAME_RULE)}
            onChange={(event) => { event.target.setCustomValidity(''); onChange({ name: hostName(event.target.value) }) }} />
        </label>
      </div>
      <SizeFields order={order} source={source} options={options} onChange={onChange} />
      <NumberField kind={order.kind} count={order.count} firstId={order.firstId} onChange={(firstId) => onChange({ firstId })} />
      {(order.kind !== 'iso' || order.auto) && <AddressFields fixed={order.fixedAddress} count={order.count} isCopy={order.kind === 'clone'} onChange={(fixedAddress) => onChange({ fixedAddress })} />}
      {order.kind === 'vm' && canInstall && order.start && <KeyboardField value={order.keyboard} onChange={(keyboard) => onChange({ keyboard })} />}
      {order.kind === 'container' && <NestingField isOn={order.nesting} onChange={(nesting) => onChange({ nesting })} />}
      {order.kind === 'iso' && <IsoInstall order={order} canAuto={options.autoInstall && !!source.auto} canByAi={!!options.screenInstall && !source.auto} onChange={onChange} />}
      {canInstall && order.start && <SoftwareFields order={order} canExercise={options.exercises} onChange={onChange} />}
      {takesSoftware && !canInstall && <p className="muted">Pakketten en scripts staan uit op deze monitor.</p>}
      {!order.auto && !order.byAi && <label className="create__check">
        <input type="checkbox" checked={order.start} onChange={(event) => onChange({ start: event.target.checked, ...(event.target.checked ? {} : { packages: [], script: '' }) })} />
        Meteen starten
      </label>}
      <TagsField kind={order.kind} tags={order.tags} onChange={(tags) => onChange({ tags })} />
      {fit && <p className={fit.fits ? 'muted' : 'proposal__warning'}>{fit.text}</p>}
      <button className="primary" disabled={fit?.fits === false}>Voorstel maken</button>
    </form>
  )
}
