// Anatomy content. Keys are the node names in models/hand.glb.
const D=['first','second','third','fourth','fifth'],F=['thumb','index finger','middle finger','ring finger','little finger'],M=['First','Second','Third','Fourth','Fifth'];
export const bones={};
const add=(id,group,name,where,meets)=>bones[id]={group,name,where,meets};
const c=n=>n+' bone',mc=i=>M[i]+' metacarpal bone',ph=(p,i)=>`${p} phalanx of ${D[i]} finger of hand`;
const prox='Wrist bone, row nearest the forearm',dist='Wrist bone, row nearest the palm';
add(c('Scaphoid'),'Wrist (carpals)','Scaphoid',prox+', thumb side',['Radius',c('Lunate'),c('Capitate'),c('Trapezium'),c('Trapezoid')]);
add(c('Lunate'),'Wrist (carpals)','Lunate',prox+', centre',['Radius',c('Scaphoid'),c('Triquetrum'),c('Capitate'),c('Hamate')]);
add(c('Triquetrum'),'Wrist (carpals)','Triquetrum',prox+', little finger side',[c('Lunate'),c('Pisiform'),c('Hamate')]);
add(c('Pisiform'),'Wrist (carpals)','Pisiform',prox+', in front of the triquetrum',[c('Triquetrum')]);
add(c('Trapezium'),'Wrist (carpals)','Trapezium',dist+', at the base of the thumb',[c('Scaphoid'),c('Trapezoid'),mc(0),mc(1)]);
add(c('Trapezoid'),'Wrist (carpals)','Trapezoid',dist+', at the base of the index finger',[c('Scaphoid'),c('Trapezium'),c('Capitate'),mc(1)]);
add(c('Capitate'),'Wrist (carpals)','Capitate',dist+', centre',[c('Scaphoid'),c('Lunate'),c('Trapezoid'),c('Hamate'),mc(1),mc(2),mc(3)]);
add(c('Hamate'),'Wrist (carpals)','Hamate',dist+', little finger side',[c('Lunate'),c('Triquetrum'),c('Capitate'),mc(3),mc(4)]);
const base=[[c('Trapezium')],[c('Trapezium'),c('Trapezoid'),c('Capitate'),mc(2)],[c('Capitate'),mc(1),mc(3)],[c('Capitate'),c('Hamate'),mc(2),mc(4)],[c('Hamate'),mc(3)]];
F.forEach((f,i)=>add(mc(i),'Palm (metacarpals)',M[i]+' metacarpal','Palm bone of the '+f,[...base[i],ph('Proximal',i)]));
F.forEach((f,i)=>{
  const g=f[0].toUpperCase()+f.slice(1),t=i===0;
  add(ph('Proximal',i),g,'Proximal phalanx',`Base bone of the ${f}`,[mc(i),ph(t?'Distal':'Middle',i)]);
  if(!t)add(ph('Middle',i),g,'Middle phalanx',`Middle bone of the ${f}`,[ph('Proximal',i),ph('Distal',i)]);
  add(ph('Distal',i),g,'Distal phalanx',`Tip bone of the ${f}`,[ph(t?'Proximal':'Middle',i)]);
});
add('Radius','Forearm','Radius','Forearm bone, thumb side (lower end shown)',['Ulna',c('Scaphoid'),c('Lunate')]);
add('Ulna','Forearm','Ulna','Forearm bone, little finger side (lower end shown)',['Radius']);
export const label=id=>/phalanx/.test(id)?`${bones[id].name}, ${bones[id].group.toLowerCase()}`:bones[id].name;
