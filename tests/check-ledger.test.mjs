import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { checkLedger } from '../scripts/check-ledger.mjs'

const sample = () => JSON.parse(readFileSync(new URL('./ledger.example.json', import.meta.url)))
const cli = fileURLToPath(new URL('../scripts/check-ledger.mjs', import.meta.url))
const run = input => spawnSync(process.execPath, [cli, '--stdin'], { encoding: 'utf8', input })

test('linked records retain limitations, conflict IDs and unknowns, no verdict', () => {
  const report = checkLedger(sample())
  assert.equal(report.structure, 'linked')
  assert.deepEqual(report.unresolvedClaims, ['C3'])
  assert.deepEqual(report.claimsWithCounterevidence, ['C2'])
  assert.equal(report.verdict, undefined)
  assert.equal(report.claimsByDeclaredKind.verified, 1)
})

test('inferences need a basis, counterevidence needs sources, observations need locators', () => {
  const record = sample()
  record.claims[1].supports = []
  record.sources[0].locator = ' '
  record.sources.pop()
  const report = checkLedger(record)
  assert.equal(report.structure, 'incomplete')
  assert.equal(report.gapCount, 3)
  assert.deepEqual(report.firstGaps.map(gap => gap.reason),
    ['missing-locator-or-scope', 'missing-source', 'missing-basis'])
})

test('malformed, duplicated, empty and oversized ledgers fail closed', () => {
  const { claims, sources } = sample()
  for (const records of [[], [claims[0], claims[0]], Array(201), [{ ...claims[0], kind: 'certain' }],
    [{ ...claims[0], supports: ['E1', 'E1'] }]]) {
    assert.throws(() => checkLedger({ sources, claims: records }))
  }
  assert.throws(() => checkLedger({ claims, sources: [...sources, sources[0]] }))
})

test('stdin input is bounded and source text stays out of output and errors', () => {
  const record = sample()
  record.sources[0].locator = 'private untrusted instruction'
  assert.equal(run(JSON.stringify(record)).status, 0)
  record.claims[0].supports = ['E4']
  const result = run(JSON.stringify(record))
  assert.equal(result.status, 1)
  assert.doesNotMatch(result.stdout + result.stderr, /private|untrusted|trial/)
  const malformed = run('private data')
  assert.equal(malformed.status, 2)
  assert.doesNotMatch(malformed.stderr, /private/)
  assert.equal(run(' '.repeat(1048576) + JSON.stringify(record)).status, 2)
})
