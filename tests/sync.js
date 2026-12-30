async state=>{
 const assert=(ok,msg)=>{if(!ok)throw Error(msg+' '+effortStatus)};
 const original={oneToken,oneRequest,fetch,confirm};
 let doc=null,seq=0,parts=new Map(),commits=0;
 try{
  oneToken=async()=>'test';
  oneSession={localId:'fixture'};
  oneKeyPhrase=b64(randomBytes());
  const key=await oneWrapSecret(oneKeyPhrase,'test','fixture');
  oneWrap={format:2,wrap:{password:key,recovery:key}};
  window.fetch=async url=>{
   let data=url.includes('/chunks/')?parts.get(url.split('/').pop()):doc;
   return data?Response.json(data):new Response(null,{status:404})
  };
  oneRequest=async(url,{writes})=>{
   const root=writes.find(w=>w.update&&!w.update.name.includes('/chunks/'));
   assert(doc?root.currentDocument.updateTime===doc.updateTime:root.currentDocument.exists===false,'CAS');
   for(let w of writes){
    if(w.delete)parts.delete(w.delete.split('/').pop());
    else if(w!==root)parts.set(w.update.name.split('/').pop(),w.update)
   }
   doc={...root.update,updateTime:String(++seq)};commits++
  };
  S=state;
  await save();
  for(let i=0;!commits&&i<80;i++)await new Promise(resolve=>setTimeout(resolve,100));
  while(oneBusy)await new Promise(resolve=>setTimeout(resolve,50));
  assert(commits===1&&oneLocal,'auto');
  const remoteData=async()=> (await unseal(oneParse((await oneRemote('test')).fields.payload.stringValue).data,oneKeyPhrase)).data;
  assert(JSON.stringify((await remoteData()).state)===JSON.stringify(state),'photo/pdf');
  const external=async fn=>{
   const data=await remoteData();fn(data.state);
   const salt=randomBytes(16),k=await derive(oneKeyPhrase,salt);
   await oneUpload(JSON.stringify({...oneWrap,data:await seal(k,salt,data)}),await oneRemote('test'),'test');
   commits--
  };
  await external(s=>s.name='Remoto');
  S.journal[0].body='Local';await save();clearTimeout(effortTimer);
  await oneSync(true);
  assert(commits===2&&S.name==='Remoto'&&(await remoteData()).state.journal[0].body==='Local','merge');
  await external(s=>s.name='Otro');
  S.name='Aquí';await save();clearTimeout(effortTimer);
  await oneSync();
  assert(effortConflict&&commits===2&&S.name==='Aquí','conflict');
  window.confirm=()=>false;await oneSync(true);
  assert(commits===2&&(await remoteData()).state.name==='Otro','cancel');
  assert(sanctuaryThreeWay([{id:'1',x:1}],[],[{id:'1',x:2}]).conflicts.length,'delete/edit');
  const salt=randomBytes(16),k=await derive(oneKeyPhrase,salt);
  const large=JSON.stringify({...oneWrap,data:await seal(k,salt,{state,drafts:{test:{body:'A'.repeat(720000)}}})});
  await oneUpload(large,await oneRemote('test'),'test');
  assert(parts.size===2&&(await oneRemote('test')).fields.payload.stringValue===large,'chunks');
  oneRemoteCache=null;
  parts.values().next().value.fields.payload.bytesValue='x';
  let rejected=false;
  try{await oneRemote('test')}catch{rejected=true}
  assert(rejected,'incomplete');
 }finally{
  oneClear();effortConflict=false;oneToken=original.oneToken;oneRequest=original.oneRequest;
  window.fetch=original.fetch;window.confirm=original.confirm
 }
}
