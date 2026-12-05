'use strict';
// This runs on the user's preparation computer. No mirror and no account data.
const crypto = require('node:crypto');
const fs = require('node:fs/promises');
const {writeFat32File} = require('./fat32-writer.cjs');

const APPS = Object.freeze({claude: 'claude_native', antigravity: 'antigravity'});
const CHUNK = 8 * 1024 ** 2;
const PER_CLIENT_LIMIT = 30 * CHUNK;
const TOTAL_LIMIT = 2 * PER_CLIENT_LIMIT;

function selection(value = []) {
  if (!Array.isArray(value) || value.length > 2 || value.some(x => !Object.hasOwn(APPS, x)) || new Set(value).size !== value.length)
    throw Error('Selección de arnés no válida para la imagen.');
  return value.slice().sort();
}

async function stage(image, providers, lock, onProgress = () => {}, request = fetch) {
  let total = 0;
  for (const name of selection(providers)) {
    const {url, sha512} = lock[APPS[name]];
    const origin = name === 'claude' ? 'https://registry.npmjs.org' : 'https://storage.googleapis.com';
    const source = new URL(url);
    if (source.origin !== origin || source.username || source.password || source.search || source.hash || !/^[0-9a-f]{128}$/.test(sha512)) throw Error('Origen oficial del arnés no válido para esta imagen.');
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10 * 60_000);
    try {
      onProgress(name);
      const response = await request(url, {redirect:'error', credentials:'omit', signal:controller.signal});
      if (!response.ok || !response.body) throw Error('No se pudo descargar el arnés oficial para la imagen.');
      const hash = crypto.createHash('sha512');
      let chunk = Buffer.allocUnsafe(CHUNK), used = 0, index = 0, bytes = 0;
      const write = data => writeFat32File(image, 'AGUJA_CFG', 'aguja-cli-'+name+'-'+String(index++).padStart(2,'0')+'.bin', data);
      for await (const part of response.body) {
        const data = Buffer.from(part);
        bytes += data.length;
        total += data.length;
        if (bytes > PER_CLIENT_LIMIT || total > TOTAL_LIMIT) throw Error('El arnés no cabe en la configuración de esta imagen.');
        hash.update(data);
        for (let offset = 0; offset < data.length;) {
          const copied = data.copy(chunk, used, offset);
          offset += copied;
          used += copied;
          if (used === CHUNK) { write(chunk); used = 0; }
        }
      }
      if (!bytes || hash.digest('hex') !== sha512) throw Error('SHA-512 del arnés oficial no coincide; no se guardará la copia privada.');
      if (used) write(chunk.subarray(0, used));
    } finally {
      clearTimeout(timer);
      controller.abort();
    }
  }
}

async function loadLock(file, expected) {
  const raw = await fs.readFile(file);
  if (crypto.createHash('sha256').update(raw).digest('hex') !== expected)
    throw Error('La imagen y el Imager no coinciden en la versión de los arneses; usa una pareja compatible.');
  return JSON.parse(raw);
}

module.exports = {selection, stage, loadLock};
