async()=>{
 const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
 const oldAlert=window.alert,oldDownload=downloadVault;
 const stored=localStorage.getItem(vaultId);
 let exported,notice='';
 try{
  window.alert=t=>notice=t;
  downloadVault=x=>exported=x;
  go('Ajustes');
  // Use a real browser quota in a temporary, isolated test profile.
  S.name='Recuperar cambios';
  const filler='x'.repeat(65536);
  let count=0;
  try{while(count<160)localStorage.setItem('quota-'+count++,filler)}
  catch(err){assert(err.name==='QuotaExceededError',err.message)}
  assert(count<160,'quota unavailable');
  drafts.quota={title:'Prueba',body:'x'.repeat(100000)};
  await save();
  assert(failed&&notice.includes('lleno')&&localStorage.getItem(vaultId)===stored,'quota rollback');
  await $('#export').onclick();
  const data=(await unseal(exported,'Ficticio-2026-prueba')).data;
  assert(data.drafts.quota.body.length===100000&&data.state.name===S.name,'recovery export');
  await lock();
  assert(vaultKey&&!locking,'blocked unsafe lock');
  for(let i=0;i<count;i++)localStorage.removeItem('quota-'+i);
  delete drafts.quota;
  await save();
  assert(!failed&&lastVault!==stored,'retry');
  const corrupt=JSON.parse(exported);
  corrupt.cipher=corrupt.cipher.slice(0,-8);
  let rejected=false;
  try{await unseal(JSON.stringify(corrupt),'Ficticio-2026-prueba')}catch{rejected=true}
  assert(rejected,'truncated backup');
  const a={id:'a',title:'a'},b={id:'b',title:'b'};
  assert(sanctuaryThreeWay([a],[a,b],[]).data[0].id==='b','delete/add');
  assert(sanctuaryThreeWay([a],[],[]).data.length===0,'double delete');
  assert(sanctuaryThreeWay([], [a],[{...a,title:'otro'}]).conflicts.length,'same id');
  assert(oneDecision('L',null,'base')==='conflict','remote missing');
  assert(oneDecision('L','R',null,false)==='conflict','unknown base');
  assert(oneDecision('L','R','L')==='download','remote only');
  assert(oneDecision('L','R','R')==='upload','local only');
  for(const [text,doc] of [['x'.repeat(oneMaxPayload+1),null],['test',{}]]){
   let denied=false;
   try{await onePlanWrites(text,'test',doc)}catch{denied=true}
   assert(denied,'unsafe write');
  }
  const secret=b64(randomBytes()),code=b64(randomBytes());
  const wrap=await oneWrapSecret(secret,code,'fixture');
  assert(await oneOpenSecret(wrap,code,'fixture')===secret,'recovery');
  for(const [c,id] of [[code,'other'],['invalid','fixture']]){
   let denied=false;
   try{await oneOpenSecret(wrap,c,id)}catch{denied=true}
   assert(denied,'wrong recovery');
  }
 }finally{window.alert=oldAlert;downloadVault=oldDownload}
}
