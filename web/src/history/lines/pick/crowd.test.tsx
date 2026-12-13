import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Guest, Site } from '../../../sites/site'
import { busiestFirst, matching } from './crowd'
import { LineToggles } from './LineToggles'
import { DEFAULT_SLOTS } from './selection'
import type { Subject } from '../subjects'

const subjects: Subject[] = Array.from({ length: 40 }, (_, index) => ({ id: `lxc/${index}`, label: `vm-${index}`, group: 'guest' }))

const guest = (id: string, cpu: number, status: Guest['status'] = 'running') => ({ id, cpu, status }) as Guest

describe('a location with many machines', () => {
  it('puts the busiest first and what is off last', () => {
    const site = { nodes: [], storage: [], guests: [guest('lxc/0', 0.1), guest('lxc/1', 0.9, 'stopped'), guest('lxc/2', 0.5)] } as unknown as Site
    expect(busiestFirst(subjects.slice(0, 3), site, 'cpu').map((subject) => subject.id)).toEqual(['lxc/2', 'lxc/0', 'lxc/1'])
  })

  it('keeps the switches in place when the busiest changes', () => {
    const named = (label: string): Subject => ({ id: label, label, group: 'guest' })
    render(<LineToggles subjects={[named('web'), named('db')]} slots={DEFAULT_SLOTS} onToggle={vi.fn()} onSetMany={vi.fn()} />)
    expect(screen.getAllByRole('button').map((button) => button.textContent)).toEqual(['db', 'web'])
  })

  it('searches by name without caring about capitals', () => {
    expect(matching(subjects, ' VM-3').map((subject) => subject.label)).toContain('vm-31')
    expect(matching(subjects, '')).toHaveLength(40)
  })

  it('offers a list to tick instead of forty switches', async () => {
    const onToggle = vi.fn()
    const onSetMany = vi.fn()
    render(<LineToggles subjects={subjects} slots={DEFAULT_SLOTS} onToggle={onToggle} onSetMany={onSetMany} />)
    await userEvent.click(screen.getByText('Lijnen kiezen (0 van 40 aan)'))
    expect(screen.getAllByRole('checkbox')).toHaveLength(40)
    await userEvent.type(screen.getByRole('searchbox'), 'vm-39')
    await userEvent.click(screen.getByRole('checkbox', { name: 'vm-39' }))
    expect(onToggle).toHaveBeenCalledWith('lxc/39')
    await userEvent.click(screen.getByRole('button', { name: 'alles aan' }))
    expect(onSetMany).toHaveBeenCalledWith(['lxc/39'], true)
  })
})
