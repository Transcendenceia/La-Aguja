'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const skills = require('../portable-skills.cjs');
const provisioning = require('../provisioning.cjs');

test('only the explicitly selected UTF-8 SKILL.md enters the profile', async t => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'aguja-skill-'));
  t.after(() => fs.rm(dir, {recursive: true, force: true}));
  const folder = path.join(dir,'sample');
  await fs.mkdir(folder);
  const content = Buffer.from('---\nname: sample\ndescription: Test.\n---\nDocumentación\n');
  const file = path.join(folder, 'SKILL.md');
  await fs.writeFile(file, content);
  await fs.writeFile(path.join(folder, 'private.txt'), 'do not copy');
  await assert.rejects(skills.select([path.join(folder,'private.txt')]));
  assert.deepEqual(await skills.select([file]), {sample: content.toString('base64url')});
  assert.throws(() => provisioning.seal({skills: {codex: {sample: content.toString('base64url')}}}), /cifrado/);
  if (process.platform !== 'win32') {
    const linked = path.join(dir,'linked');
    await fs.symlink(folder, linked, 'dir');
    await assert.rejects(skills.select([path.join(linked, 'SKILL.md')]));
  }
});

test('aggregate budget crosses provider boundaries', () => {
  const names = Object.fromEntries(Array.from({length: 9}, (_, i) => ['s'+i, 'YQ']));
  assert.throws(() => skills.checkBudget({codex:names, claude:names}), /16 skills/);
});
