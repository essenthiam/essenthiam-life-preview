async()=>{
 const report=[],alerts=[],old=window.alert;
 window.alert=t=>alerts.push(t);
 async function submit(id,tab=''){
  const f=document.getElementById(id);
  if(!f)throw Error(page+' '+tab+' missing '+id);
  const label=[page,tab,id].join(' '), before=JSON.stringify(S);
  const empty=f.querySelector('input[required]:invalid');
  if(empty&&f.checkValidity())throw Error(label+' required');
  for(const el of f.elements){
   if(!el.name)continue;
   if(el.name==='name')el.value='Prueba de formulario';
   if(el.name==='frequency'&&tab==='meds')el.value='Ocasional';
   if(el.name==='times')el.value='08:00';
   else if(el.type==='checkbox')el.checked=true;
   else if(el.type==='select-one'&&!el.value)el.selectedIndex=el.options.length-1;
   else if(el.type==='date'&&!el.value&&el.required)el.value=today();
   else if(el.type==='time'&&!el.value)el.value='09:00';
   else if(el.type==='number'&&(!el.value||el.value==='0'))el.value=el.max?Math.min(3,+el.max):'3';
   else if(['text','textarea','tel'].includes(el.type)&&el.name!=='times'&&!el.value)
    el.value=['value','weight','initial','goal','amount','water','sleep','quantity','price'].includes(el.name)?'3':'Prueba';
  }
  const invalid=[...f.querySelectorAll(':invalid')].map(x=>x.name);
  if(!invalid.length)f.requestSubmit();
  await queue;
  report.push([label,!failed&&before!==JSON.stringify(S)&&validPayload({state:S,drafts}),invalid,alerts.splice(0)]);
 }
 try{
  for(const name of [...pages,...extras,'Agenda clásica']){
   if(['Inicio','Más','Diario'].includes(name))continue;
   go(name);
   for(const id of [...document.forms].map(f=>f.id))await submit(id);
   if(name==='Negocios')await submit('bcRecord');
   if(name==='Viajes'&&$('#ltentry'))await submit('ltentry');
   for(const attr of ['pftab','crtab','sgtab','fct']){
    const tabs=[...document.querySelectorAll('[data-'+attr+']')].map(x=>x.dataset[attr]);
    for(const tab of tabs.filter(v=>!['overview','tasks','records','today'].includes(v))){
     document.querySelector('[data-'+attr+'="'+tab+'"]').click();
     for(const f of [...document.forms])if(!['fcAdd','creativeForm','sgProfile'].includes(f.id))await submit(f.id,tab);
    }
    if(attr==='fct'&&tabs.length){
     $('[data-fct="today"]').click();
     if($('#hOcc'))await submit('hOcc');
    }
   }
  }
  return report
 }finally{window.alert=old}
}
