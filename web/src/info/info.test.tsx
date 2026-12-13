import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it } from 'vitest'
import type { Guest } from '../sites/site'
import { TagMachines } from './TagMachines'

afterEach(cleanup)

const guests = Array.from({ length: 9 }, (_, index) => ({ id: `lxc/${index}`, name: `oefen-${index}` }) as Guest)

describe('machines of a tag', () => {
  it('folds a long list away and opens it on request', async () => {
    render(<TagMachines guests={guests} />)
    expect(screen.queryByText('oefen-8')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: '+ 3 meer' }))
    expect(screen.getByText('oefen-8')).toBeTruthy()
  })
})
