import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { App } from '../App'

describe('the overview', () => {
  it('shows every site and what needs attention', () => {
    render(<App />)
    expect(screen.getByRole('button', { name: 'Open Homelab' })).toBeTruthy()
    expect(screen.getByRole('heading', { name: 'Aandacht nodig' })).toBeTruthy()
    expect(screen.getByText('Geen meting meer ontvangen')).toBeTruthy()
  })

  it('opens a site with its guests and goes back', async () => {
    render(<App />)
    await userEvent.click(screen.getByRole('button', { name: 'Open Homelab' }))
    expect(screen.getByRole('heading', { name: 'Homelab' })).toBeTruthy()
    expect(screen.getByText('jellyfin')).toBeTruthy()
    await userEvent.click(screen.getByRole('button', { name: /Alle locaties/ }))
    expect(screen.getByRole('heading', { name: 'Overzicht' })).toBeTruthy()
  })

  it('filters the guests of a site on running or stopped', async () => {
    render(<App />)
    await userEvent.click(screen.getByRole('button', { name: 'Open Homelab' }))
    await userEvent.click(screen.getByRole('button', { name: 'Uit' }))
    expect(screen.queryByText('jellyfin')).toBeNull()
    expect(screen.getByText('proxy')).toBeTruthy()
  })
})
