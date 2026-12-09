import { matchMetadata } from './match.js'

function readMetadata() {
  const tags = []
  for (const element of document.querySelectorAll('meta[content]')) {
    for (const attribute of ['name', 'property', 'http-equiv']) {
      const name = element.getAttribute(attribute)
      if (!name) continue
      const key = attribute === 'http-equiv' ? 'http-equiv.' + name : name
      tags.push([key.toLowerCase(), element.content])
    }
  }
  return tags
}

const status = document.querySelector('#status')
try {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
  const [{ result: tags }] = await chrome.scripting.executeScript({
    target: { tabId: tab.id }, func: readMetadata
  })
  const rules = await (await fetch('rules.json')).json()
  const matches = matchMetadata(tags, rules)
  status.textContent = matches.length ? '' : 'No catalog metadata matched this page.'
  for (const [name, keys] of matches) {
    const item = document.createElement('li')
    item.textContent = name + ' — ' + [...keys].join(', ')
    document.querySelector('#matches').append(item)
  }
} catch {
  status.textContent = 'Could not inspect this tab. Open a regular web page and try again.'
}
