import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import type { Guest, Site } from '../../sites/site'
import { busiestFirst, matching } from './crowd'
import { LineToggles } from './LineToggles'
import { DEFAULT_SLOTS } from './selection'
import type { Subject } from './subjects'

const subjects: Subject[] = Array.from({ length: 40 }, (_, index) => ({ id: `lxc/${index}`, label: `vm-${index}`, group: 'guest' }))

const guest = (id: string, cpu: number, status: Guest['status'] = 'running') => ({ id, cpu, status }) as Guest

describe('a location with many machines', () => {
  it('puts the busiest first and what is off last', () => {
    const site = { nodes: [], storage: [], guests: [guest('lxc/0', 0.1), guest('lxc/1', 0.9, 'stopped'), guest('lxc/2', 0.5)] } as unknown as Site
    expect(busiestFirst(subjects.slice(0, 3), site, 'cpu').map((subject) => subject.id)).toEqual(['lxc/2', 'lxc/0', 'lxc/1'])
  })

  it('searches by name without caring about capitals', () => {
    expect(matching(subjects, ' VM-3').map((subject) => subject.label)).toContain('vm-31')
    expect(matching(subjects, '')).toHaveLength(40)
  })

  it('shows a handful of switches and finds the rest by searching', async () => {
    render(<LineToggles subjects={subjects} slots={DEFAULT_SLOTS} onToggle={() => undefined} />)
    expect(screen.getAllByRole('button')).toHaveLength(12)
    expect(screen.getByText('en nog 28')).toBeTruthy()
    await userEvent.type(screen.getByRole('searchbox'), 'vm-39')
    expect(screen.getByRole('button', { name: 'vm-39' })).toBeTruthy()
  })
})
