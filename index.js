const { readdirSync } = require('node:fs')
const { join } = require('node:path')

const directory = join(__dirname, 'src', 'technologies')
const technologies = Object.create(null)
for (const file of readdirSync(directory).sort()) {
  if (file.endsWith('.json')) Object.assign(technologies, require(join(directory, file)))
}

exports.technologies = technologies
exports.categories = require('./src/categories.json')
exports.groups = require('./src/groups.json')
exports.schema = require('./schema.json')
