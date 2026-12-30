'use strict';
const $=q=>document.querySelector(q),scope='https://www.googleapis.com/auth/drive.file',vault='essenthiam-life-v1-faith-beta-41',config='essenthiam-drive-client-id-v1';
let token='',until=0,busy=false,last='',lastFile='',timer=null;
const status=s=>$('#status').textContent=s;
const toggle=()=>{$('#backup').disabled=!token;$('#disconnect').disabled=!token};
$('#client').value=localStorage.getItem(config)||'';
function stop(note){token='';until=0;last='';lastFile='';clearInterval(timer);timer=null;toggle();status(note)}
$('#connect').onclick=()=>{
 const id=$('#client').value.trim();if(!/^[\w-]+\.apps\.googleusercontent\.com$/.test(id))return status('ID OAuth inválido. Usa el ID de aplicación web, no el secreto.');
 if(!window.google?.accounts?.oauth2)return status('Google Identity no disponible. Comprueba internet e inténtalo otra vez.');
 localStorage.setItem(config,id);
 try{google.accounts.oauth2.initTokenClient({client_id:id,scope,callback:r=>{
  if(r.error||!r.access_token||!google.accounts.oauth2.hasGrantedAllScopes(r,scope))return stop('Permiso de Drive no concedido.');
  token=r.access_token;until=Date.now()+Number(r.expires_in)*1000-60000;last='';lastFile='';toggle();status('Drive autorizado. Creando respaldo cifrado…');backup();timer=setInterval(backup,600000);
 },error_callback:()=>stop('No se completó la autorización.')}).requestAccessToken({prompt:''})}catch{stop('No se pudo abrir la autorización de Google.')}
};
async function backup(){
 if(busy||!token)return;
 if(Date.now()>=until)return stop('Sesión de Drive vencida. Autoriza nuevamente para continuar respaldando.');
 busy=true;let t=token;
 try{
  let raw=localStorage.getItem(vault);if(!raw)throw Error('Este navegador aún no tiene un refugio cifrado. Abre Essenthiam primero.');
  let obj=JSON.parse(raw);if(obj.version!==1||!['salt','iv','cipher'].every(k=>typeof obj[k]==='string'&&/^[A-Za-z0-9+/]+={0,2}$/.test(obj[k])))throw Error('El contenido no es un respaldo cifrado válido.');
  if(new Blob([raw]).size>5e6)throw Error('Copia superior a 5 MB. Descárgala manualmente desde Ajustes.');
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw))),x=>x.toString(16).padStart(2,'0')).join('');
  if(hash===last){status('Respaldo actualizado. No hay cambios nuevos.');return}
  if(token!==t)return;
  // Each new revision is an independent private file; no old backups are overwritten or deleted.
  const day=new Date().toISOString().slice(0,10),name='Essenthiam-cifrado-'+day+'-'+hash.slice(0,12)+'.json',auth={Authorization:'Bearer '+t};
  const q="name = '"+name+"' and trashed = false",list=await fetch('https://www.googleapis.com/drive/v3/files?spaces=drive&fields=files(id,name)&q='+encodeURIComponent(q),{headers:auth});
  if(list.status===401)return stop('La sesión venció. Autoriza Drive de nuevo.');
  if(!list.ok)throw Error('Drive no confirmó la consulta: '+list.status);
  let found=(await list.json()).files?.[0];if(token!==t)return;
  if(!found){
   let boundary='essenthiam_'+crypto.randomUUID(),body=new Blob(['--'+boundary+'\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'+JSON.stringify({name,mimeType:'application/json'})+'\r\n--'+boundary+'\r\nContent-Type: application/json\r\n\r\n',raw,'\r\n--'+boundary+'--\r\n']);
   let res=await fetch('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name',{method:'POST',headers:{...auth,'Content-Type':'multipart/related; boundary='+boundary},body});
   if(res.status===401)return stop('La sesión venció. Autoriza Drive de nuevo.');
   if(!res.ok)throw Error('Drive no confirmó la copia: '+res.status);
   found=await res.json();if(!found.id)throw Error('No se confirmó el archivo.');
  }
  if(token!==t)return;last=hash;lastFile=found.id;status('Respaldo cifrado confirmado: '+name+' · '+new Date().toLocaleTimeString('es-PR'));
 }catch(e){status('No se completó el respaldo. '+e.message)}finally{busy=false}
}
$('#backup').onclick=backup;
$('#disconnect').onclick=()=>{let t=token;stop('Drive desconectado.');if(t&&window.google?.accounts?.oauth2)google.accounts.oauth2.revoke(t,()=>{})};
