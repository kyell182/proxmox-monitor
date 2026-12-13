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

  it('breaks up a list and a story written on one line', () => {
    const wall =
      'De monitor heeft het rustig en gebruikt maar een klein deel van wat hij kreeg, met een lichte belasting. ' +
      'Dat is al weken zo. Concreet advies: - Cores: 2 laten staan (geen winst). - Geheugen: 4 GB is ruim. ' +
      '- Schijf: 20 GB, prima zo. Bij twijfel: laat alles zoals het is. Voor **test-ai-01** geldt hetzelfde, ' +
      'want die gebruikt bijna niets van zijn geheugen en heeft maar een core, dus daar valt niets te winnen. ' +
      'Er is geen probleem. Zal ik iets klaarzetten?'
    const blocks = parseAnswer(wall)
    expect(blocks.map((block) => block.kind)).toEqual(['paragraph', 'list', 'paragraph', 'paragraph', 'paragraph'])
    expect(blocks[1]).toMatchObject({ lines: [{ text: 'Cores: 2 laten staan (geen winst).' }, { text: 'Geheugen: 4 GB is ruim.' }, { text: 'Schijf: 20 GB, prima zo.' }] })
    expect(blocks.at(-1)).toMatchObject({ line: { text: 'Zal ik iets klaarzetten?' } })
  })

  it('gives a verdict or advice halfway a line its own block', () => {
    expect(parseAnswer('Het zit ruim. Advies: naar 2 GB. [let op] Pas dit zelf aan.')).toEqual([
      { kind: 'paragraph', line: { level: null, text: 'Het zit ruim.' } },
      { kind: 'paragraph', line: { level: 'advice', text: 'naar 2 GB.' } },
      { kind: 'paragraph', line: { level: 'warning', text: 'Pas dit zelf aan.' } },
    ])
  })

  it('leaves a range and a short line alone', () => {
    expect(parseAnswer('Tussen 29 - 33 graden. Alles goed.')).toHaveLength(1)
  })

  it('reads single stars as emphasis', () => {
    expect(parseInline('tag *always-on* hier')[1]).toEqual({ style: 'emphasis', text: 'always-on' })
  })

  it('finds bold and code inside a line', () => {
    expect(parseInline('Zie **pool** met `zpool status`').map((piece) => piece.style)).toEqual(['plain', 'strong', 'plain', 'code'])
  })
})
