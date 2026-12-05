'use strict';
// Run with xvfb-run (Linux). On Windows pass --boot-fixture and set
// AGUJA_QA_EXECUTABLE to the packaged Imager. Use pinned upstream archives in
// a private QA directory. No real sessions, provider calls, or physical USB.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const {_electron:electron}=require('playwright');
const {hashFile}=require('../core.cjs');
const {findGptPartition,parseFat32Params,readFat32File}=require('../fat32-writer.cjs');
const project=path.resolve(__dirname,'../..');
const lockFile=path.join(project,'config/harnesses.json');
const lock=JSON.parse(fs.readFileSync(lockFile));
const artifacts=path.resolve(process.argv[2]||'build/qa-official-cli');
const raw=fs.readFileSync(lockFile), sh=crypto.createHash('sha256').update(raw).digest('hex');
const cli=['claude','antigravity'];
const boot=process.argv[3]==='--boot-fixture';
if(boot&&process.argv.length!==6)throw Error('Usage: live-harnesses-e2e.cjs ARTIFACTS --boot-fixture FACTORY.img NEW_QA_DIR');
const windows=process.platform==='win32';
const executablePath=process.env.AGUJA_QA_EXECUTABLE;
if(windows&&(!boot||!executablePath))throw Error('Windows QA requires a real factory IMG and the packaged Imager.');
const fixture=boot?path.resolve(process.argv[5]):null;
// This passphrase protects invented QA values only. Never use a user's profile here.
const qaPassphrase=boot?'b8ed45e0631e4fd7':'FIXTURE-PRIVATE-PASS';

(async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'aguja-provider-e2e-'));
 let app, win;
 try {
  const img=boot?path.resolve(process.argv[4]):path.join(dir,'factory.img');
  const cfg=path.join(dir,'cfg.fat'),output=path.join(fixture||dir,'prepared.img'),home=path.join(dir,'home');
  if(boot){
   fs.mkdirSync(fixture,{mode:0o700});
   execFileSync('ssh-keygen',['-q','-t','ed25519','-N','','-f',path.join(fixture,'test-key')]);
  }else{
  for(const [f,size] of [[img,544],[cfg,512]]){fs.writeFileSync(f,'');fs.truncateSync(f,size*1024**2);}
  execFileSync('/usr/sbin/sgdisk',['-o','-n','1:2048:+512M','-t','1:0700','-c','1:AGUJA_CFG',img],{stdio:'pipe'});
  execFileSync('/usr/sbin/mkfs.vfat',['-F','32','-n','AGUJA_CFG',cfg],{stdio:'pipe'});
  const marker=path.join(dir,'release.json');fs.writeFileSync(marker,JSON.stringify({version:'1.1.3',distribution:'public',harness_lock_sha256:sh,features:['platform-profile-v1','locale-profile-v1','locale-preunlock-v1','antigravity-oauth-file-v1','i18n-catalog-v1','optional-harnesses-v1','portable-skills-v1']}));
  execFileSync('mcopy',['-i',cfg,marker,'::release.json']);
  execFileSync('dd',['if='+cfg,'of='+img,'bs=1M','seek=1','conv=notrunc,sparse','status=none']);
  }
  const fd=fs.openSync(img,'r');
  let offset, useSkills;
  try{
   offset=findGptPartition(fd,'AGUJA_CFG').offset;
   const marker=readFat32File(fd,parseFat32Params(fd,offset),'release.json');
   useSkills=JSON.parse(marker).features.includes('portable-skills-v1');
  }finally{fs.closeSync(fd);}
  fs.mkdirSync(path.join(home,'.claude'),{recursive:true});
  fs.writeFileSync(path.join(home,'.claude/.credentials.json'),JSON.stringify({claudeAiOauth:{accessToken:'FIXTURE-CLAUDE',refreshToken:'FIXTURE-REFRESH'}}));
  fs.writeFileSync(path.join(home,'.claude/settings.json'),JSON.stringify({model:'fixture-model',hooks:{shouldNotCopy:true}}));
  fs.mkdirSync(path.join(home,'.gemini/antigravity-cli'),{recursive:true});
  fs.writeFileSync(path.join(home,'.gemini/antigravity-cli/antigravity-oauth-token'),JSON.stringify({token:{access_token:'FIXTURE-AGY',refresh_token:'FIXTURE-REFRESH',token_type:'Bearer',expiry:'2030-01-01T00:00:00Z'},auth_method:'google',id_token:'FIXTURE-ID'}));
  fs.writeFileSync(path.join(home,'.gemini/antigravity-cli/settings.json'),JSON.stringify({model:'fixture-agy-model'}));
  fs.chmodSync(path.join(home,'.gemini/antigravity-cli/antigravity-oauth-token'),0o600);
  const skill=path.join(home,'.claude','skills','qa-fixture','SKILL.md');
  if(useSkills){
   fs.mkdirSync(path.dirname(skill),{recursive:true});
   fs.writeFileSync(skill,'---\nname: qa-fixture\ndescription: Check portability.\n---\nFIXTURE-SKILL\n');
  }
  const source=(await hashFile(img)).sha256;
  const env={...process.env,HOME:home,USERPROFILE:home,CLAUDE_CONFIG_DIR:path.join(home,'.claude'),CODEX_HOME:path.join(home,'.codex')};
  delete env.ELECTRON_RUN_AS_NODE;
  const args=[...(executablePath?[]:[path.join(project,'desktop'),'--no-sandbox']),'--user-data-dir='+path.join(dir,'state')];
  app=await electron.launch({executablePath,args,env});
  await app.evaluate(({dialog},args)=>{
   const directories=['.claude','.gemini/antigravity-cli'];
   dialog.showOpenDialog=async(_window,options)=>({canceled:false,filePaths:[options.properties.includes('openDirectory')?args.home+'/'+directories.shift():options.properties.includes('multiSelections')?args.skill:args.img]});
   dialog.showSaveDialog=async()=>({canceled:false,filePath:args.output});
   global.fetch=async(value,options)=>{
    if(!Object.hasOwn(args.urls,value)||options.credentials!=='omit'||options.redirect!=='error')throw Error('Provider request outside QA fixture');
    return {ok:true,body:process.getBuiltinModule('node:fs').createReadStream(args.urls[value])};
   };
  },{home,img,output,skill,urls:{[lock.claude_native.url]:path.join(artifacts,'claude_native.tgz'),[lock.antigravity.url]:path.join(artifacts,'antigravity.tgz')}});
  if(fixture)await app.evaluate((_e,log)=>{const m=process.mainModule;const st=m&&m.require('./image-storage.cjs');if(!st)return;const o=st.storageError;st.storageError=e=>{try{process.getBuiltinModule('node:fs').appendFileSync(log,String(e&&e.stack||e)+'\n---\n');}catch{}return o(e);};},path.join(fixture,'main-errors.log'));win=await app.firstWindow();win.setDefaultTimeout(180000);await win.waitForLoadState('domcontentloaded');
  await win.locator('#app-language').selectOption('es');
  await win.locator('#image-import').click();await win.locator('#image-status').waitFor({state:'visible'});
  await win.locator('.step').nth(2).click();await win.locator('#ssh-password').fill(qaPassphrase);
  if(boot)await win.locator('#ssh-key').fill(fs.readFileSync(path.join(fixture,'test-key.pub'),'utf8').trim());
  await win.locator('.step').nth(3).click();
  for(const name of cli){
   await win.locator('#mode-'+name).selectOption('import');
   await win.locator('#import-folder-'+name).click();
   await win.waitForFunction(id=>document.querySelector('#import-state-'+id).textContent.includes('Credenciales nativas seleccionadas'),name);
   await win.locator('#stage-'+name).check();
  }
  if(useSkills){
   await win.locator('#skills-add-claude').click();
   await win.locator('#skills-status-claude').filter({hasText:'qa-fixture'}).waitFor();
   if(boot)await win.locator('#skills-add-claude').locator('../..').screenshot({path:path.join(fixture,'skills-card.png')});
  }
  await win.locator('.step').nth(7).click();
  await win.locator('input[name=protection][value=encrypted]').check();
  await win.locator('#prepare').click();
  await win.waitForFunction(()=>{const p=document.querySelector('#prepared-status');if(p&&p.offsetParent&&p.textContent.includes('prepared.img'))return true;const n=document.querySelector('#notification');if(n&&!n.hidden&&n.className!=='success'&&n.textContent.trim())throw Error('Imager notice: '+n.textContent.trim());return false;},null,{timeout:1200000,polling:1000});
  assert.equal((await hashFile(img)).sha256,source);
  if(windows){
   const imageFd=fs.openSync(output,'r');
   try{
    const params=parseFat32Params(imageFd,offset);
    const read=name=>readFat32File(imageFd,params,name);
    const sealed=read('aguja-profile.json');
    assert(sealed&&!sealed.includes('FIXTURE-CLAUDE')&&!sealed.includes('FIXTURE-AGY'));
    const envelope=JSON.parse(sealed);
    assert.equal(envelope.protection,'encrypted');
    const key=crypto.scryptSync(qaPassphrase,Buffer.from(envelope.salt,'base64url'),32,{N:32768,r:8,p:1,maxmem:64*1024**2});
    const payload=Buffer.from(envelope.data,'base64url');
    const decipher=crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(envelope.iv,'base64url'));
    decipher.setAAD(Buffer.from('aguja-profile:1'));decipher.setAuthTag(payload.subarray(-16));
    let capsule;
    try{capsule=JSON.parse(Buffer.concat([decipher.update(payload.subarray(0,-16)),decipher.final()]));}finally{key.fill(0);}
    const profile=(provider,file)=>JSON.parse(Buffer.from(capsule.providers[provider].files[file],'base64url'));
    assert.equal(profile('claude','.claude/.credentials.json').claudeAiOauth.accessToken,'FIXTURE-CLAUDE');
    const claude=profile('claude','.claude/settings.json');
    assert.equal(claude.model,'fixture-model');assert(!Object.hasOwn(claude,'hooks'));
    assert.equal(profile('antigravity','.gemini/antigravity-cli/antigravity-oauth-token').token.access_token,'FIXTURE-AGY');
    assert.equal(profile('antigravity','.gemini/antigravity-cli/settings.json').model,'fixture-agy-model');
    if(useSkills)assert.deepEqual(Buffer.from(capsule.skills.claude['qa-fixture'],'base64url'),fs.readFileSync(skill));
    for(const name of cli){
     const hash=crypto.createHash('sha512');
     for(let i=0;i<30;i++){
      const part=read('aguja-cli-'+name+'-'+String(i).padStart(2,'0')+'.bin');if(!part)break;
      hash.update(part);
     }
     assert.equal(hash.digest('hex'),lock[name==='claude'?'claude_native':name].sha512);
    }
   }finally{fs.closeSync(imageFd);}
   console.log(JSON.stringify({ok:true,electron:true,platform:process.platform,packaged:true,syntheticSessions:true,officialArchiveDigests:true,profileEncrypted:true,portableSkills:useSkills,originalUnchanged:true,physicalMedia:false}));
   return;
  }
  const sealed=path.join(dir,'profile.json');
  execFileSync('mcopy',['-i',output+'@@'+offset,'::aguja-profile.json',sealed]);
  assert.equal(JSON.parse(fs.readFileSync(sealed)).protection,'encrypted');
  assert(!fs.readFileSync(sealed).includes('FIXTURE-CLAUDE'));
  assert(!fs.readFileSync(sealed).includes('FIXTURE-SKILL'));
  for(const name of cli)execFileSync('mcopy',['-i',output+'@@'+offset,'::aguja-cli-'+name+'-*.bin',dir]);
  execFileSync('/usr/bin/python3',['-c',[
    'import hashlib,sys',
    'from pathlib import Path',
    'sys.path.insert(0,sys.argv[1])',
    'from profile import open_capsule, unb64',
    'from optional_harness import copy_prepared',
    'from portable_skills import install',
    'import json',
    'p=Path(sys.argv[2]);l=json.loads(Path(sys.argv[3]).read_text());c=open_capsule((p/"profile.json").read_bytes(),sys.stdin.read())',
    'assert b"FIXTURE-CLAUDE" in unb64(c["providers"]["claude"]["files"][".claude/.credentials.json"])',
    'assert b"fixture-model" in unb64(c["providers"]["claude"]["files"][".claude/settings.json"])',
    'assert b"hooks" not in unb64(c["providers"]["claude"]["files"][".claude/settings.json"])',
    'assert b"FIXTURE-AGY" in unb64(c["providers"]["antigravity"]["files"][".gemini/antigravity-cli/antigravity-oauth-token"])',
    ...(useSkills?['h=p/"guest";h.mkdir();install(c["skills"],h);assert b"FIXTURE-SKILL" in (h/".claude/skills/qa-fixture/SKILL.md").read_bytes()']:[]),
    'assert copy_prepared("claude",p/"claude.tgz",l["claude_native"]["sha512"],p)',
    'assert copy_prepared("antigravity",p/"antigravity.tgz",l["antigravity"]["sha512"],p)',
  ].join('\n'),path.join(project,'runtime'),dir,lockFile],{input:qaPassphrase});
  console.log(JSON.stringify({ok:true,electron:true,linux:true,syntheticSessions:true,officialArchiveDigests:true,profileEncrypted:true,portableSkills:useSkills,originalUnchanged:true,physicalMedia:false}));
 }catch(e){if(win&&fixture){await win.screenshot({path:path.join(fixture,'failure.png')}).catch(()=>{});const t=await win.evaluate(()=>[...document.querySelectorAll('[id$=status],[id$=error],[role=alert],.error,.warning,#prepare')].map(n=>({id:n.id,visible:!!n.offsetParent,disabled:n.disabled,text:(n.textContent||'').trim().slice(0,400)})).filter(x=>x.text||x.disabled)).catch(err=>String(err));fs.writeFileSync(path.join(fixture,'failure.json'),JSON.stringify(t,null,1));}throw e;
 }finally{if(app)await app.close();fs.rmSync(dir,{recursive:true,force:true});}
})().catch(err=>{console.error(err.message);process.exitCode=1;});
