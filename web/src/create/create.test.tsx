import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { AiPanel } from '../ai-panel/AiPanel'
import { CreatePanel } from '../create/CreatePanel'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const OPTIONS = {
  vms: [{ name: 'debian-13.qcow2', node: 'pve1', memoryMb: null, cores: null }], autoInstall: true, isos: [{ name: 'debian-13-netinst.iso', node: 'pve1', memoryMb: null, cores: null }], containers: [], clones: [],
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
    await user.type(await screen.findByLabelText('Naam'), 'les')
    await user.type(screen.getByLabelText('Pakketten'), 'nginx git')
    expect(screen.getByText('Past: 10 van 23 GB schijf op ai-vm, 2 van 9 GB geheugen')).toBeTruthy()

    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ kind: 'vm', source: 'debian-13.qcow2', name: 'les', packages: ['nginx', 'git'], memoryMb: 2048, keyboard: 'be' })])
    await user.click(screen.getByRole('tab', { name: 'Vragen' }))
    expect(screen.getByLabelText('Vraag')).toBeTruthy()
  })
})

describe('Automatic installation', () => {
  it('sends the keyboard and always starts, only when chosen', async () => {
    const sent: unknown[] = []
    vi.stubGlobal('fetch', async (url: string, init?: RequestInit) => {
      if (url === '/api/create/recipes') return new Response('[]')
      if (init?.method !== 'POST') return new Response(JSON.stringify(OPTIONS))
      return new Response('{}')
    })
    render(<CreatePanel kind="iso" onSubmit={(order) => sent.push(order)} />)
    const user = userEvent.setup()
    await user.type(await screen.findByLabelText('Naam'), 'les')
    await user.click(screen.getByLabelText('Automatisch installeren (alleen Ubuntu Server)'))
    await user.click(screen.getByRole('button', { name: 'Voorstel maken' }))

    expect(sent).toEqual([expect.objectContaining({ kind: 'iso', auto: true, start: true, keyboard: 'be' })])
  })
})
