async () => {
 const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
 const row={id:'fixture',title:'Ficticio'},date=today(),body='Texto';
 const photo=await flPhoto(await (await fetch('./icon-192.png')).blob(),240,240);
 const pdf='data:application/pdf;base64,'+b64(new TextEncoder().encode('%PDF-1.4\n% prueba\n%%EOF'));
 const state={
  ...defaults(),moods:{[date]:'😊'},flourish:{...S.flourish,avatar:photo,cover:photo},
  journal:[{...row,date,body,book:'Personal'}],tasks:[{...row,date,time:'10:00',done:false}],
  habits:[{...row,days:[date]}],goals:[{...row,date,photos:[photo],progress:45}],
  faith:[{...row,date,body,kind:'Oración'}],prayers:[{...row,date,body,category:'Familia',status:'Pendiente'}],
  harmony:{events:[{...row,date,time:'10:00',module:'Agenda',person:'',repeat:'Una vez',end:'',notes:''}]},
  personalFinance:{cards:[],entries:[],savings:[{...row,opening:'10',target:'20'}]},
  kitchen:{recipes:[{...row,kind:'food',ingredients:'Pan',instructions:'Servir'}],plan:{[date]:'fixture'},
           shopping:[{id:'fixture',name:row.title,quantity:'1',sources:[],done:false}]},
  homeGarden:{clean:[row],plants:[row],garden:[],stock:[]},
  fashion:{clothes:[{...row,photo}],beauty:[row],outfits:[]},
  libraryTravel:{library:[row],trips:[row],entries:[]},
  businessCreative:{businesses:[row],records:[],content:[]},
  creator:{ideas:[row],tasks:[],brands:[],schedules:[]},
  strength:{profile:{initial:'',goal:''},records:[],workouts:[{...row,date}],wellness:[]},
  familyCare:{people:[{...row,records:[{...row,kind:Object.keys(fcDefs)[0],pdf}]}],logs:[]}
 };
 assert(bibleBooks.length===66 && verses.length>31000,'Biblia');
 for(let phase of ['create','edit','delete']){
  S=JSON.parse(JSON.stringify(state),(_,x)=>{
    if(phase==='delete'&&Array.isArray(x))return [];
    return phase==='edit'&&x==='Ficticio'?'Editado':x
  });
  if(phase==='delete'){S.kitchen.plan={};S.moods={};delete S.flourish.avatar;delete S.flourish.cover}
  assert(validPayload({state:S,drafts}),phase);
  for(let x of [...pages,...extras]){
    try{go(x)}catch(err){throw Error(phase+' '+x+' '+err)}
  }
  go('Inicio');
  if(phase==='create'){
   assert(document.querySelectorAll('.flCover img').length===2,'portada');
   $('.flHomeGoals button').click();
   assert(page==='Metas'&&$('.flGoalFocus'),'galería');
  }
  await save();
  const restored=await unseal(localStorage.getItem(vaultId),'Ficticio-2026-prueba');
  assert(JSON.stringify(restored.data.state)===JSON.stringify(S),phase+' persistencia');
 }
 return state
}
