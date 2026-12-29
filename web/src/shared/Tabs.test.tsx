import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { afterEach, describe, expect, it } from 'vitest'
import { Tabs } from './Tabs'

const TABS = [{ id: 'een', label: 'Een' }, { id: 'twee', label: 'Twee' }] as const

function Chooser() {
  const [active, setActive] = useState<'een' | 'twee'>('een')
  return <Tabs tabs={TABS} active={active} onChoose={setActive} />
}

afterEach(cleanup)

describe('Tabs', () => {
  it('walks with the arrows, round the ends, and takes the focus along', async () => {
    render(<Chooser />)
    await userEvent.tab()

    await userEvent.keyboard('{ArrowLeft}')

    const last = screen.getByRole('tab', { name: 'Twee' })
    expect(last.getAttribute('aria-selected')).toBe('true')
    expect(document.activeElement).toBe(last)
  })
})
