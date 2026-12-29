import { useState } from 'react'
import { AddressFields } from './form/AddressFields'
import type { FixedAddress } from './createApi'
import { cleanup, render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { AiPanel } from '../ai-panel/AiPanel'
import { CreatePanel } from './CreatePanel'
import { Blocked } from './createApi'
import { emptyOrder } from './order'
import { SendingCard } from './sending/SendingCard'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const OPTIONS = {
  vms: [{ name: 'debian-13.qcow2', node: 'pve1', memoryMb: null, cores: null }], autoInstall: true, isos: [{ name: 'debian-13-netinst.iso', node: 'pve1', memoryMb: null, cores: null, auto: true }, { name: 'mint-22.iso', node: 'pve1', memoryMb: null, cores: null, auto: false }], containers: [], clones: [],
  rooms: [{ node: 'pve1', memoryMb: 9216, diskGb: 23 }], storage: 'ai-vm', vlans: [],
  limits: { machines: 20, memoryGb: 16, cores: 8, diskGb: 100 }, containerScripts: true, vmScripts: true,
}
const WAITING = {
  id: 'abc', names: ['les'], changes: [['Actie', "VM's aanmaken"]], warnings: [], needsPassword: true, allowsUsername: true,
  script: '', confirmName: null, askedBy: 'formulier', createdAt: 1, state: 'waiting', approvedBy: null, results: [],
}

describe('Form', () => {
  it('proposes what was filled in and shows the card in the conversation', async () => {
    const sent: unknown[] = []
    const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
    vi.stubGlobal('fetch', async (url: string, init?: RequestInit) => {
      if (url === '/api/assistant') return reply({ model: 'qwen', models: ['qwen'] })
      if (url === '/api/proposals') return reply(sent.length ? [WAITING] : [])
      if (url === '/api/create/recipes') return reply([])
      if (init?.method !== 'POST') return reply(OPTIONS)
      sent.push(JSON.parse(String(init.body)))
      return reply({ id: 'abc' }, 201)
    })
    render(<AiPanel />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Assistent' }))
    await user.click(await screen.findByRole('button', { name: '+ Linux-VM' }))
    const name = await screen.findByLabelText<HTMLInputElement>('Naam')
    await user.type(name, 'Debian test')
    expect(name.value).toBe('debian-test')
    await user.clear(name)
    await user.type(name, 'les')
    await user.type(screen.getByLabelText('Pakketten'), 'nginx git')
    expect(screen.getByText('Past: 10 van 23 GB schijf op ai-vm, 2 van 9 GB geheugen')).toBeTruthy()

    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ kind: 'vm', source: 'debian-13.qcow2', name: 'les', packages: ['nginx', 'git'], memoryMb: 2048, keyboard: 'be' })])
    await user.click(screen.getByRole('tab', { name: 'Vragen' }))
    expect(screen.getByLabelText('Vraag')).toBeTruthy()
  })
})

describe('Automatic installation', () => {
  it('is on for an ISO the monitor knows, and gone for another one', async () => {
    const sent: unknown[] = []
    vi.stubGlobal('fetch', async (url: string, init?: RequestInit) => {
      if (url === '/api/create/recipes') return new Response('[]')
      if (init?.method !== 'POST') return new Response(JSON.stringify(OPTIONS))
      return new Response('{}')
    })
    render(<CreatePanel kind="iso" onSubmit={(order) => sent.push(order)} />)
    const user = userEvent.setup()
    await user.type(await screen.findByLabelText('Naam'), 'les')
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))
    await user.selectOptions(screen.getByLabelText('ISO'), 'mint-22.iso')
    expect(screen.queryByLabelText('Automatisch installeren (Ubuntu, Debian, Fedora, Rocky of Alma)')).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ kind: 'iso', auto: true, start: true, keyboard: 'be' }),
      expect.objectContaining({ kind: 'iso', source: 'mint-22.iso', auto: false, keyboard: '' })])
  })
})

describe('Script from a file', () => {
  const show = async (exercises: boolean) => {
    const sent: unknown[] = []
    vi.stubGlobal('fetch', async (url: string) => new Response(JSON.stringify(url === '/api/create/recipes' ? [] : { ...OPTIONS, exercises })))
    render(<CreatePanel kind="vm" onSubmit={(order) => sent.push(order)} />)
    const user = userEvent.setup()
    await user.type(await screen.findByLabelText('Naam'), 'les')
    await user.upload(screen.getByLabelText('Script uit bestand'), new File(['echo een\r\necho twee\r\n'], 'les.sh', { type: 'text/plain' }))
    await screen.findByLabelText('Eigen script')
    return { sent, user }
  }
  const EXERCISE = 'Oefening met bewuste fouten (de controle-AI keurt die niet af)'

  it('fills the script with the line endings of Linux, without an exercise box unless a school turned it on', async () => {
    const { sent, user } = await show(false)
    expect(screen.queryByLabelText(EXERCISE)).toBeNull()

    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ script: 'echo een\necho twee\n', exercise: false })])
  })

  it('marks an exercise when the school functions are on', async () => {
    const { sent, user } = await show(true)

    await user.click(screen.getByLabelText(EXERCISE))
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ exercise: true })])
  })
})

describe('Location', () => {
  it('asks for one when there are more, and sends it along with what it offers', async () => {
    const asked: string[] = []
    const sent: unknown[] = []
    const PLACES = [{ id: '', name: 'Thuis' }, { id: 'school', name: 'School' }]
    vi.stubGlobal('fetch', async (url: string) => {
      asked.push(url)
      if (url === '/api/create/recipes') return new Response('[]')
      return new Response(JSON.stringify(url === '/api/create/locations' ? PLACES : OPTIONS))
    })
    render(<CreatePanel kind="vm" onSubmit={(_, location) => sent.push(location)} />)
    const user = userEvent.setup()

    await user.selectOptions(await screen.findByLabelText('Locatie'), 'school')
    await user.type(await screen.findByLabelText('Naam'), 'les')
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(asked).toContain('/api/create?location=school')
    expect(sent).toEqual(['school'])
  })
})

describe('Memory', () => {
  it('keeps what is typed in GB and sends it in MB', async () => {
    const sent: unknown[] = []
    vi.stubGlobal('fetch', async (url: string) => new Response(url === '/api/create/recipes' ? '[]' : JSON.stringify(OPTIONS)))
    render(<CreatePanel kind="vm" onSubmit={(order) => sent.push(order)} />)
    const user = userEvent.setup()
    await user.type(await screen.findByLabelText('Naam'), 'les')
    const field = screen.getByLabelText<HTMLInputElement>('Geheugen (GB)')
    await user.clear(field)
    await user.type(field, '0.2')
    expect(field.value).toBe('0.2')
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ memoryMb: 205 })])
  })
})

describe('A refusal by the second AI', () => {
  it('shows each rejected point, without the sentence meant for an AI', () => {
    const rejected = [{ criterion: 'Script: gevaarlijke opdrachten', verdict: 'afgekeurd' as const, reason: 'Wist alle logboeken.' }]
    render(<SendingCard sending={{ order: emptyOrder('container'), location: '', error: new Blocked(rejected).message, rejected }}
      onRetry={() => {}} onClose={() => {}} />)

    expect(screen.getByText('Afgekeurd door de controle, er is niets klaargezet.')).toBeTruthy()
    expect(screen.getByText('Wist alle logboeken.')).toBeTruthy()
    expect(screen.queryByText(/Verbeter alleen/)).toBeNull()
  })
})

it('offers a fixed address with a warning about the DHCP range', async () => {
  const user = userEvent.setup()
  render(<AddressHarness />)

  await user.selectOptions(screen.getByLabelText('Adres'), 'fixed')
  await user.type(screen.getByLabelText('IP-adres'), '192.168.0.50/24')

  expect(screen.getByText(/buiten het DHCP-bereik/)).toBeTruthy()
  expect(screen.getByLabelText<HTMLInputElement>('IP-adres').value).toBe('192.168.0.50/24')
})

function AddressHarness() {
  const [fixed, setFixed] = useState<FixedAddress | null>(null)
  return <AddressFields fixed={fixed} count={1} onChange={setFixed} />
}

describe('Tags', () => {
  it('sends the chosen and the typed tags', async () => {
    const sent: unknown[] = []
    vi.stubGlobal('fetch', async (url: string) => new Response(JSON.stringify(url === '/api/create/recipes' ? [] : OPTIONS)))
    render(<CreatePanel kind="vm" onSubmit={(order) => sent.push(order)} />)
    const user = userEvent.setup()
    await user.type(await screen.findByLabelText('Naam'), 'les')
    await user.click(screen.getByText('Tags'))
    await user.click(screen.getByRole('button', { name: 'ai-no-delete' }))
    await user.type(screen.getByLabelText('Van wie'), 'Jan Peeters')
    fireEvent.change(screen.getByLabelText('Mag weg na'), { target: { value: '2027-06-30' } })
    await user.type(screen.getByLabelText('Eigen tags'), 'klas-3a')
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ tags: ['ai-no-delete', 'owner-jan-peeters', 'until-2027-06-30', 'klas-3a'] })])
  })
})
