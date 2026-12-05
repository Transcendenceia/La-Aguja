'use strict';

const fs = require('node:fs/promises');
const {constants} = require('node:fs');
const path = require('node:path');

const roots = Object.freeze({
  codex: '.agents/skills',
  claude: '.claude/skills',
  antigravity: '.gemini/antigravity-cli/skills',
  opencode: '.config/opencode/skills',
});
const maxFiles = 16;
const maxFile = 64 * 1024;
const maxTotal = 512 * 1024;

async function select(files) {
  if (!Array.isArray(files) || !files.length || files.length > maxFiles)
    throw Error('Selecciona de 1 a 16 archivos SKILL.md.');
  const result = {};
  let total = 0;
  for (const file of files) {
    const name = path.basename(path.dirname(file));
    if (!path.isAbsolute(file) || path.basename(file) !== 'SKILL.md' ||
        !/^[a-z0-9][a-z0-9-]{0,62}$/.test(name) || Object.hasOwn(result, name))
      throw Error('Elige archivos SKILL.md en carpetas con nombres únicos (minúsculas, números y guiones).');
    const {root} = path.parse(file);
    let parent = root;
    for (const part of file.slice(root.length).split(path.sep).slice(0, -1)) {
      parent = path.join(parent, part);
      if (!(await fs.lstat(parent)).isDirectory()) throw Error('No se admiten enlaces en la ruta de una skill.');
    }
    const before = await fs.lstat(file);
    if (!before.isFile() || !before.size || before.size > maxFile ||
        (process.getuid && before.uid !== process.getuid()))
      throw Error('Cada skill debe ser un archivo propio, de hasta 64 KiB, sin enlaces.');
    const fd = await fs.open(file, constants.O_RDONLY | (constants.O_NOFOLLOW || 0) | (constants.O_NONBLOCK || 0));
    try {
      const current = await fd.stat();
      if (!current.isFile() || current.ino !== before.ino || current.dev !== before.dev ||
          current.size !== before.size) throw Error('La skill cambió mientras se leía.');
      const buffer = Buffer.alloc(before.size + 1);
      const {bytesRead} = await fd.read(buffer, 0, buffer.length, 0);
      if (bytesRead !== before.size) throw Error('La skill cambió mientras se leía.');
      const raw = buffer.subarray(0, bytesRead);
      const decoded = new TextDecoder('utf-8', {fatal: true}).decode(raw);
      if (decoded.includes('\0') || !/^---\r?\n/.test(decoded))
        throw Error('La skill debe ser texto UTF-8 con cabecera YAML.');
      total += raw.length;
      if (total > maxTotal) throw Error('Las skills seleccionadas superan 512 KiB.');
      result[name] = raw.toString('base64url');
    } finally {
      await fd.close();
    }
  }
  return result;
}

function checkBudget(byProvider) {
  const values = Object.values(byProvider).flatMap(Object.values);
  if (values.length > maxFiles || values.reduce((n, value) => n + Buffer.from(value, 'base64url').length, 0) > maxTotal)
    throw Error('El perfil admite hasta 16 skills y 512 KiB en total.');
}

module.exports = {roots, select, checkBudget};
