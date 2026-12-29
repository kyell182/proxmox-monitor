import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { TagPicker } from './TagPicker'

afterEach(cleanup)

describe('TagPicker', () => {
  it('adds a tag that machines have, and takes one away', async () => {
    const onChange = vi.fn()
    render(<TagPicker chosen={['project-x']} known={['project-x', 'project-y']} onChange={onChange} />)
    await userEvent.selectOptions(screen.getByRole('combobox'), 'project-y')
    expect(onChange).toHaveBeenLastCalledWith(['project-x', 'project-y'])
    await userEvent.click(screen.getByRole('button', { name: 'Tag project-x weghalen' }))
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
