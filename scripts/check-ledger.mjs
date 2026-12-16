import { pathToFileURL } from 'node:url'

const kinds = ['verified', 'user', 'inference', 'assumption', 'unknown']
const locator = value => typeof value === 'string' && value.trim().length > 0 && value.length <= 2048
function requireData(ok) {
  if (!ok) throw Error('Invalid evidence ledger')
}

function index(records, pattern) {
  requireData(Array.isArray(records) && records.length <= 200)
  const map = new Map()
  for (const record of records) {
    requireData(typeof record?.id === 'string' && pattern.test(record.id) && !map.has(record.id))
    map.set(record.id, record)
  }
  return map
}

// No network access. This checks links between records, never the truth of a claim.
export function checkLedger(data) {
  const sources = index(data?.sources, /^E[1-9][0-9]{0,5}$/)
  const claims = index(data?.claims, /^C[1-9][0-9]{0,5}$/)
  requireData(claims.size > 0)
  const used = new Set()
  const byKind = Object.fromEntries(kinds.map(kind => [kind, 0]))
  const gaps = []
  const conflicts = []
  for (const claim of claims.values()) {
    const { id, kind, supports, counters = [] } = claim
    requireData(kinds.includes(kind) && locator(claim.statement))
    byKind[kind]++
    for (const refs of [supports, counters]) {
      requireData(Array.isArray(refs) && refs.length <= 20 && new Set(refs).size === refs.length)
      for (const ref of refs) {
        requireData(typeof ref === 'string' && /^E[1-9][0-9]{0,5}$/.test(ref))
        used.add(ref)
        const source = sources.get(ref)
        if (!source) gaps.push({ claim: id, ref, reason: 'missing-source' })
        else if (!locator(source.locator) || !locator(source.scope)) {
          gaps.push({ claim: id, ref, reason: 'missing-locator-or-scope' })
        }
      }
    }
    if (['verified', 'user', 'inference'].includes(kind) && !supports.length) {
      gaps.push({ claim: id, reason: 'missing-basis' })
    }
    if (counters.length) conflicts.push(id)
  }
  return {
    structure: gaps.length ? 'incomplete' : 'linked',
    claimsByDeclaredKind: byKind,
    sources: sources.size,
    unusedSources: [...sources.keys()].filter(id => !used.has(id)),
    claimsWithCounterevidence: conflicts,
    unresolvedClaims: [...claims.values()].filter(c => ['unknown', 'assumption'].includes(c.kind)).map(c => c.id),
    gapCount: gaps.length,
    firstGaps: gaps.slice(0, 20)
  }
}

async function fromStdin() {
  const chunks = []
  let size = 0
  for await (const chunk of process.stdin) {
    size += chunk.length
    requireData(size <= 1024 * 1024)
    chunks.push(chunk)
  }
  return JSON.parse(Buffer.concat(chunks).toString())
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  try {
    requireData(process.argv.length === 3 && process.argv[2] === '--stdin' && !process.stdin.isTTY)
    const result = checkLedger(await fromStdin())
    console.log(JSON.stringify(result))
    if (result.gapCount) process.exitCode = 1
  } catch {
    console.error('Invalid input. Use node scripts/check-ledger.mjs --stdin < tests/ledger.example.json')
    process.exitCode = 2
  }
}
