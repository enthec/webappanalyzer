export function matchMetadata(tags, rules) {
  const matches = new Map()
  for (const [key, value] of tags) {
    if (!Object.hasOwn(rules, key)) continue
    for (const [technology, taggedPattern] of rules[key]) {
      const [pattern] = taggedPattern.split('\\;')
      if (!new RegExp(pattern, 'i').test(value)) continue
      if (!matches.has(technology)) matches.set(technology, new Set())
      matches.get(technology).add(key)
    }
  }
  return [...matches].sort(([a], [b]) => a.localeCompare(b))
}
