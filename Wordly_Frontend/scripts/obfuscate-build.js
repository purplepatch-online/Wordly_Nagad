/* eslint-disable no-console */
/**
 * Post-build obfuscation for CRA bundles.
 *
 * Keeps gameplay unchanged but raises the bar for casual tampering.
 * Intentionally conservative to avoid breaking React bundles.
 */
const fs = require("fs");
const path = require("path");
const JavaScriptObfuscator = require("javascript-obfuscator");

const workspaceRoot = path.resolve(__dirname, "..");
const buildPathEnv = process.env.BUILD_PATH || "build";
const buildRoot = path.isAbsolute(buildPathEnv)
  ? buildPathEnv
  : path.join(workspaceRoot, buildPathEnv);
const buildJsDir = path.join(buildRoot, "static", "js");

function listJsFiles(dirPath) {
  if (!fs.existsSync(dirPath)) return [];
  return fs
    .readdirSync(dirPath, { withFileTypes: true })
    .filter((ent) => ent.isFile())
    .map((ent) => ent.name)
    .filter((name) => name.endsWith(".js"))
    .filter((name) => !name.endsWith(".LICENSE.txt"))
    .map((name) => path.join(dirPath, name));
}

function obfuscateFile(filePath) {
  const inputCode = fs.readFileSync(filePath, "utf8");
  // Detect the spelling dictionary in minified output even when source maps
  // are disabled. Encoding its thousands of words adds transfer and decode
  // work; its ordinary dictionary strings do not need base64 wrappers.
  const hasDictionary = ["aardvark", "aardwolves", "aasvogels"].every(
    (word) => inputCode.includes(JSON.stringify(word))
  );

  const result = JavaScriptObfuscator.obfuscate(inputCode, {
    compact: true,
    simplify: true,
    stringArray: !hasDictionary,
    stringArrayEncoding: ["base64"],
    stringArrayThreshold: 0.75,
    rotateStringArray: true,
    controlFlowFlattening: false,
    deadCodeInjection: false,
    debugProtection: false,
    selfDefending: false,
    renameGlobals: false
  });

  fs.writeFileSync(filePath, result.getObfuscatedCode(), "utf8");
  if (hasDictionary) console.log(`Dictionary bundle compacted: ${path.basename(filePath)}`);
}

function main() {
  const jsFiles = listJsFiles(buildJsDir);
  if (jsFiles.length === 0) {
    console.warn(`No JS files found in: ${buildJsDir}`);
    return;
  }

  console.log(`Obfuscating ${jsFiles.length} bundle(s) in ${buildJsDir}`);
  for (const filePath of jsFiles) obfuscateFile(filePath);
  console.log("Obfuscation complete.");
}

main();
