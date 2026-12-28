import { describe, expect, it } from 'vitest'
import type { Options } from './createApi'
import { chosenSource, emptyOrder, fitOf, splitPackages } from './order'

const source = { name: 'debian-13.qcow2', node: 'pve1', memoryMb: null, cores: null }
const options = { vms: [source], rooms: [{ node: 'pve1', memoryMb: 9216, diskGb: 23 }], storage: 'ai-vm' } as unknown as Options

describe('order', () => {
  it('says what a series takes of what is free', () => {
    expect(fitOf(options, { ...emptyOrder('vm'), count: 3, diskGb: 7 }, source))
      .toEqual({ fits: true, text: 'Past: 21 van 23 GB schijf op ai-vm, 6 van 9 GB geheugen' })
    expect(fitOf(options, { ...emptyOrder('vm'), count: 3, diskGb: 8 }, source)?.fits).toBe(false)
  })

  it('takes the first source when the one of a recipe is gone', () => {
    expect(chosenSource(options, { ...emptyOrder('vm'), source: 'weg.qcow2' })).toBe(source)
  })

  it('reads packages separated by spaces or commas', () => {
    expect(splitPackages('Nginx, git  htop')).toEqual(['nginx', 'git', 'htop'])
  })
})
