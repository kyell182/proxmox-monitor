import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import type { AttentionItem } from './attention'
import { AttentionList } from './AttentionList'

const items = [1, 2, 3, 4].map((n) => ({ siteId: 'a', siteName: 'A', subjectId: `${n}`, reason: 'memory_high', severity: 'warning', title: `Probleem ${n}`, advice: '' }) as AttentionItem)

describe('AttentionList', () => {
  it('folds a long list and shows the rest after a click', async () => {
    render(<AttentionList items={items} shownAtFirst={2} />)
    expect(screen.queryByText('Probleem 3')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Nog 2 tonen' }))
    expect(screen.getByText('Probleem 4')).toBeTruthy()
  })

  it('shows everything where nobody can click', () => {
    render(<AttentionList items={items} />)
    expect(screen.getByText('Probleem 4')).toBeTruthy()
    expect(screen.queryByRole('button')).toBeNull()
  })
})
