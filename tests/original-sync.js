async()=>{
 const assert=(value,message)=>{if(!value)throw Error(message)};
 const original=window.fetch, id='founder-test-01',pw='Ficticio-2026-prueba';
 const root='https://firestore.googleapis.com/v1/projects/essenthiam-life/databases/(default)/documents';
 const docs=new Map(),path='vaults/'+id;
 let version=0,commits=0,writesOutsideVault=0;
 const json=(value,status=200)=>Response.json(value,{status});
 window.fetch=async(url,opts={})=>{
  if(url.startsWith('https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?'))
    return json({localId:id,idToken:'test',refreshToken:'test',expiresIn:3600});
  assert(url.startsWith(root),'unexpected endpoint');
  const key=url.slice(root.length+1);
  if(key.startsWith('admins/'))return json({},404);
  if(key.startsWith('members/')){
   if(key.endsWith('missing'))return json({},404);
   return json({fields:{role:{stringValue:'founder'},active:{booleanValue:!key.endsWith('inactive')},
     started:{timestampValue:'2000-01-01T00:00:00Z'}}})
  }
  if(url===root+':commit'){
   const {writes}=JSON.parse(opts.body);
   for(const w of writes){
    const target=(w.delete||w.update.name).split('/documents/')[1];
    if(target!==path&&!target.startsWith(path+'/chunks/'))writesOutsideVault++;
    const pre=w.currentDocument,doc=docs.get(target);
    if(pre&&((pre.exists===false&&doc)||pre.updateTime&&pre.updateTime!==doc?.updateTime))
      return json({error:{message:'version conflict'}},409)
   }
   commits++;
   for(const w of writes){
    const target=(w.delete||w.update.name).split('/documents/')[1];
    if(w.delete)docs.delete(target);
    else docs.set(target,{...w.update,updateTime:String(++version)})
   }
   return json({})
  }
  return docs.has(key)?json(docs.get(key)):json({},404)
 };
 try{
  for(let n=1;n<=15;n++){
   oneSession={localId:'founder-test-'+String(n).padStart(2,'0'),idToken:'test',until:Date.now()+60000};
   assert(await licenseAdmit('')==='founder','membership')
  }
  for(const role of ['missing','inactive']){
   oneSession.localId=role;
   let refused=false;
   try{await licenseAdmit('')}catch{refused=true}
   assert(refused&&!commits,'no silent member change')
  }
  oneSession.localId=id;
  const wrap=structuredClone(oneWrap),secret=oneKeyPhrase;
  const payload=async data=>{
   const salt=randomBytes(16),key=await derive(secret,salt);
   return JSON.stringify({...wrap,data:await seal(key,salt,data)})
  };
  const small=await payload({state:S,drafts});
  assert(small.length<=oneChunkSize,'inline copy');
  docs.set(path,{fields:{payload:{stringValue:small}},updateTime:String(++version)});
  oneClear();
  await oneConnect('signInWithPassword','fixture@example.invalid',pw);
  clearTimeout(effortTimer);
  assert(oneRole==='founder'&&oneKeyPhrase===secret&&JSON.stringify(wrap)===JSON.stringify(oneWrap),'login');
  await oneSync(true);
  assert(oneBase&&!commits,'same');
  const initial=await oneRemote('test');
  drafts.large={body:'a'.repeat(530000)};await save();clearTimeout(effortTimer);
  await oneSync(true);
  assert(commits===1&&docs.size===3,'chunk upload '+effortStatus);
  const remote=await oneRemote('test');
  const data=oneParse(remote.fields.payload.stringValue);
  assert((await unseal(data.data,secret)).data.drafts.large.body.length===530000,'chunk read');
  assert(JSON.stringify(data.wrap)===JSON.stringify(wrap.wrap),'no rewrap');
  let stale=false;
  try{await oneUpload(small,initial,'test')}catch{stale=true}
  assert(stale&&commits===1,'stale write');
  const part=path+'/chunks/'+remote.chunkIds[0],backup=docs.get(part);
  docs.delete(part);oneRemoteCache=null;
  let incomplete=false;
  try{await oneRemote('test')}catch{incomplete=true}
  assert(incomplete&&commits===1,'missing chunk');
  docs.set(part,backup);delete drafts.large;await save();clearTimeout(effortTimer);
  await oneSync(true);
  assert(commits===2&&docs.size===1&&!writesOutsideVault,'atomic cleanup');
  const next=oneParse(docs.get(path).fields.payload.stringValue);
  assert(await oneOpenSecret(next.wrap.recovery,'old-fixture-recovery',id)===secret,'recovery')
 }finally{window.fetch=original;oneClear()}
}
