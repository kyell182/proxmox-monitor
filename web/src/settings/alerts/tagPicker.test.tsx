import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { TagPicker } from './TagPicker'

afterEach(cleanup)

describe('TagPicker', () => {
  it('adds a tag that machines have, and takes one away', async () => {
    const onChange = vi.fn()
    render(<TagPicker chosen={['klas-3a']} known={['klas-3a', 'klas-3b']} onChange={onChange} />)
    await userEvent.selectOptions(screen.getByRole('combobox'), 'klas-3b')
    expect(onChange).toHaveBeenLastCalledWith(['klas-3a', 'klas-3b'])
    await userEvent.click(screen.getByRole('button', { name: 'Tag klas-3a weghalen' }))
    expect(onChange).toHaveBeenLastCalledWith([])
  })

  it('takes a tag that no machine has yet', async () => {
    const onChange = vi.fn()
    render(<TagPicker chosen={[]} known={[]} onChange={onChange} />)
    await userEvent.selectOptions(screen.getByRole('combobox'), 'Andere tag typen…')
    await userEvent.type(screen.getByRole('textbox', { name: 'Nieuwe tag' }), 'Klas-4{Enter}')
    expect(onChange).toHaveBeenLastCalledWith(['klas-4'])
  })
})
