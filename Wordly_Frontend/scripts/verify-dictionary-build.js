/* Verify that postbuild packaging preserves every accepted spelling word. */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const zlib = require('zlib');
const parser = require('@babel/parser');

const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'src/pages/QuizPage/QuestionBodySpelling/SpellingGamePlay/wordBank.js'), 'utf8');
const original = vm.runInNewContext(source.replace('export const checkingWords', 'const checkingWords') + ';checkingWords');
const configuredBuild = process.env.BUILD_PATH || 'build';
const directory = path.join(path.isAbsolute(configuredBuild) ? configuredBuild : path.join(root, configuredBuild), 'static/js');
let verified = 0;
for (const name of fs.readdirSync(directory).filter(file => file.endsWith('.js'))) {
  const body = fs.readFileSync(path.join(directory, name), 'utf8');
  if (!['aardvark', 'aardwolves', 'aasvogels'].every(word => body.includes(word))) continue;
  const stack = [parser.parse(body)];
  let dictionary;
  while (stack.length) {
    const node = stack.pop();
    if (!node || typeof node !== 'object') continue;
    if (node.type === 'ArrayExpression' && node.elements.length === original.length && node.elements.every(item => item?.type === 'StringLiteral')) {
      dictionary = node.elements.map(item => item.value);
      break;
    }
    for (const value of Object.values(node)) {
      if (Array.isArray(value)) {
        for (const entry of value) if (entry && typeof entry === 'object') stack.push(entry);
      } else if (value && typeof value === 'object') stack.push(value);
    }
  }
  if (JSON.stringify(dictionary) !== JSON.stringify(original)) throw new Error('Built dictionary differs from source');
  verified++;
  console.log(`Verified ${dictionary.length} words; ${name}; gzip ${zlib.gzipSync(body).length} bytes`);
}
if (verified !== 1) throw new Error('Expected exactly one verified dictionary bundle');
