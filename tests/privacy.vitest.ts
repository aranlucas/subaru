import { expect, test } from 'vitest'
import { containsIdentifier } from '../src/data/publicBook'

test.each([
  'plate # ABC-1234',
  'ｄｒｉｖｅｒ＠ｅｘａｍｐｌｅ．ｔｅｓｔ',
  'https://www.carfax.com/service/garage/fictional',
  'registration no. A32B9',
])('flags private information before sharing %s', (text) => {
  expect(containsIdentifier(text)).toBe(true)
})

test.each(['225/60R17 tires', 'Rotated at 42,103 miles', 'Replaced cabin filter'])(
  'keeps routine service details shareable (%s)',
  (text) => {
    expect(containsIdentifier(text)).toBe(false)
  },
)
