import { expect, test } from 'vitest'
import { containsIdentifier } from '../src/data/publicBook'

test.each([
  'plate # ABC-1234',
  'ｄｒｉｖｅｒ＠ｅｘａｍｐｌｅ．ｔｅｓｔ',
  'https://www.carfax.com/service/garage/fictional',
  'registration no. A32B9',
  'License plate ABCDEF',
  'License plate light ABC 1234',
  'VINJF2SKEXAMPLE12',
  'Jan 2024 ABC 1234',
  'FOR-2024',
  'ABC 1234 MI',
])('flags private information before sharing %s', (text) => {
  expect(containsIdentifier(text)).toBe(true)
})

test.each([
  '225/60R17 tires',
  'Rotated at 42,103 miles',
  'Replaced cabin filter',
  'What was done in Jan 2024?',
  'How much did I pay for 2024?',
  'Good for 5000 miles',
  'Good for 5000 mi',
  'License plate light replaced',
  "Vincent's Auto",
])(
  'keeps routine service details shareable (%s)',
  (text) => {
    expect(containsIdentifier(text)).toBe(false)
  },
)
