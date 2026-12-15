const assert = require('node:assert/strict');
const score = require('../space/score.js');
const cases = require('./cases.json');
for (const [reference,hypothesis,expected] of cases) {
  const result = score({reference,hypothesis,normalize:true,normalize_numbers:true});
  assert.deepEqual(result.critical_errors.map(f=>f.kind),expected,reference+' / '+hypothesis);
}
console.log(cases.length+' browser checks passed');
