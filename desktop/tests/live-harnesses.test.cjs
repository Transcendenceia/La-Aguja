'use strict';
const test=require('node:test'), assert=require('node:assert/strict');
const fs=require('node:fs'), path=require('node:path'), os=require('node:os'), crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const h=require('../live-harnesses.cjs');

test('only the two optional Linux clients can be selected',()=>{
  assert.deepEqual(h.selection(['claude','antigravity']),['antigravity','claude']);
  for(const value of [null, ['codex'], ['claude','claude'], ['__proto__']]) assert.throws(()=>h.selection(value));
});

test('image and Imager must agree on exact harness lock bytes',async()=>{
  const lock=path.resolve(__dirname,'../../config/harnesses.json');
  const hash=crypto.createHash('sha256').update(fs.readFileSync(lock)).digest('hex');
  assert.match((await h.loadLock(lock,hash)).claude_native.sha512,/^[a-f0-9]{128}$/);
  await assert.rejects(h.loadLock(lock,'0'.repeat(64)),/no coinciden/);
});

test('private IMG stages exact chunks read back by mtools and the live runtime',{skip:process.platform==='win32'},async()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'aguja-provider-stage-'));
  try{
    const img=path.join(dir,'private.img'), fat=path.join(dir,'cfg.fat');
    for(const [file,mb] of [[img,96],[fat,64]]){fs.writeFileSync(file,'');fs.truncateSync(file,mb*1024**2);}
    execFileSync('/usr/sbin/sgdisk',['-o','-n','1:2048:+64M','-t','1:0700','-c','1:AGUJA_CFG',img]);
    execFileSync('/usr/sbin/mkfs.vfat',['-F','32','-n','AGUJA_CFG',fat]);
    const fd=fs.openSync(img,'r+');try{fs.writeSync(fd,fs.readFileSync(fat),0,64*1024**2,1048576);}finally{fs.closeSync(fd);}
    const bytes=Buffer.alloc(8*1024**2+3,33);
    const sha512=crypto.createHash('sha512').update(bytes).digest('hex');
    const lock={claude_native:{url:'https://registry.npmjs.org/fixture.tgz',sha512}};
    let requests=0;
    await h.stage(img,['claude'],lock,()=>{},async(url,options)=>{
      requests++;assert.equal(url,lock.claude_native.url);assert.equal(options.redirect,'error');assert.equal(options.credentials,'omit');
      return {ok:true,body:[bytes.subarray(0,13),bytes.subarray(13)]};
    });
    assert.equal(requests,1);
    execFileSync('mcopy',['-i',img+'@@1048576','::/aguja-cli-claude-*.bin',dir]);
    execFileSync('/usr/bin/python3',['-c',
      'import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);import optional_harness as h;root=Path(sys.argv[2]);assert h.copy_prepared("claude",root/"readback.tgz",sys.argv[3],root)',
      path.resolve(__dirname,'../../runtime'),dir,sha512]);
    assert.deepEqual(fs.readFileSync(path.join(dir,'readback.tgz')),bytes);
    await assert.rejects(h.stage(img,['claude'],lock,()=>{},async()=>({ok:true,body:[Buffer.from('wrong')]})),/SHA-512/);
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
