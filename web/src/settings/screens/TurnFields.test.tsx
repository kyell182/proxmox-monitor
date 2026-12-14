import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { ScreenSettings } from '../../screens/screen'
import { TurnFields } from './TurnFields'

afterEach(cleanup)

const fields = { rotateSeconds: 20 } as ScreenSettings

describe('TurnFields', () => {
  it('passes on the typed seconds once they can be used', async () => {
    const changed = vi.fn()
    render(<TurnFields fields={fields} isArranged onChange={changed} />)
    const input = screen.getByRole('spinbutton')
    await userEvent.clear(input)
    await userEvent.type(input, '45')
    expect(changed.mock.calls).toEqual([[{ rotateSeconds: 45 }]])
  })

  it('asks for no time while everything is shown at once', () => {
    render(<TurnFields fields={{ ...fields, rotateSeconds: 0 }} isArranged={false} onChange={() => undefined} />)
    expect(screen.queryByRole('spinbutton')).toBeNull()
  })
})
