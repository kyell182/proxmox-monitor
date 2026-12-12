import { describe, expect, it } from 'vitest'
import { parseAnswer, parseInline } from './parseAnswer'

describe('parseAnswer', () => {
  it('groups list items and reads their marks', () => {
    const blocks = parseAnswer('## Homelab\n- [fout] Jellyfin staat uit\n- **[let op]** Back-up uit\n\nKlaar.')
    expect(blocks).toEqual([
      { kind: 'title', text: 'Homelab' },
      { kind: 'list', lines: [{ level: 'error', text: 'Jellyfin staat uit' }, { level: 'warning', text: 'Back-up uit' }] },
      { kind: 'paragraph', line: { level: null, text: 'Klaar.' } },
    ])
  })

  it('marks a paragraph too', () => {
    expect(parseAnswer('[goed] Alles werkt')).toEqual([{ kind: 'paragraph', line: { level: 'ok', text: 'Alles werkt' } }])
  })

  it('reads single stars as emphasis', () => {
    expect(parseInline('tag *always-on* hier')[1]).toEqual({ style: 'emphasis', text: 'always-on' })
  })

  it('finds bold and code inside a line', () => {
    expect(parseInline('Zie **pool** met `zpool status`').map((piece) => piece.style)).toEqual(['plain', 'strong', 'plain', 'code'])
  })
})
