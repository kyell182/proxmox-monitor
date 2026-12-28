import { describe, expect, it } from 'vitest'
import { meantPackage } from './packageHint'

describe('meantPackage', () => {
  it('catches swapped, missing, extra and wrong letters', () => {
    expect(['ngnix', 'ngin', 'nginxx', 'nginz'].map(meantPackage)).toEqual(['nginx', 'nginx', 'nginx', 'nginx'])
  })

  it('says nothing about a known or an unrelated name', () => {
    expect(['nginx', 'git', 'zabbix-agent'].map(meantPackage)).toEqual([null, null, null])
  })
})
