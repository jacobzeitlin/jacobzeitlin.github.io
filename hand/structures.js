// Anatomy content. Keys are the node names in models/hand.glb.
// Each entry: layer, group (for the list), name, finger, line (one sentence), facts [[label, text]], see (related ids), also (extra search words).
const K=['thumb','index','long','ring','small'],F=['thumb','index finger','long finger','ring finger','small finger'],C=F.map(f=>f[0].toUpperCase()+f.slice(1));
const D=['first','second','third','fourth','fifth'],O=['First','Second','Third','Fourth','Fifth'];
export const layers=[['landmark','Landmarks'],['nail','Nails'],['nerve','Nerves'],['artery','Arteries'],['vein','Veins'],['muscle','Muscles'],['tendon','Tendons'],['sheath','Sheaths'],['zone','Flexor zones'],['fascia','Fascia'],['space','Spaces'],['ligament','Ligaments'],['capsule','Capsules'],['bone','Bones']];
export const structures={};
let layer,group;
const add=(id,name,line,facts={},see=[],also='',finger='')=>structures[id]={layer,group,name,finger,line,facts:Object.entries(facts),see,also};
const c=n=>n+' bone',mc=i=>O[i]+' metacarpal bone',ph=(p,i)=>`${p} phalanx of ${D[i]} finger of hand`,four=[1,2,3,4],five=[0,1,2,3,4];

/* ---------- nerves ---------- */
layer='nerve';
const ner=(id,name,line,facts,see,also,finger)=>add(id,name,line,facts,see,also,finger);
group='Median nerve';
ner('n_median','Median nerve','Enters the palm through the carpal tunnel, on the radial side of the finger flexor tendons.',{Muscles:'In the forearm: pronator teres, FCR, palmaris longus and FDS, and more through the anterior interosseous nerve. In the hand: APB, opponens pollicis, the superficial head of FPB, and the first two lumbricals',Skin:'Palmar thumb, index and long fingers, and the radial half of the ring finger'},['tcl','n_rmb','n_pcb','n_cpd2'],'carpal tunnel');
ner('n_rmb','Recurrent motor branch','Usually leaves the nerve just past the flexor retinaculum, but can arise under it or pierce it.',{Muscles:'APB, opponens pollicis and the superficial head of FPB'},['n_median','apb','op','ln_kaplan'],'thenar motor branch median');
ner('n_pcb','Palmar cutaneous branch, median nerve','Leaves the nerve well proximal to the wrist and passes superficial to the flexor retinaculum.',{Skin:'Thenar eminence and central palm'},['n_median','fcr','cr_thenar'],'PCB PCBMN');
ner('n_ain','Anterior interosseous nerve','Runs on the interosseous membrane, deep to pronator quadratus.',{Muscles:'FPL, FDP to the index and long fingers, and pronator quadratus',Joints:'Palmar wrist'},['pq','a_aia','iom'],'AIN median');
const NW=['index and long','long and ring','ring and small'];
[2,3].forEach((j,k)=>ner('n_cpd'+j,`Common palmar digital nerve, ${['second','third'][k]}`,'Divides in the distal palm, before the common artery does.',{From:'Median nerve',Skin:`Facing sides of the ${NW[k]} fingers`},[`n_pd_${K[j-1]}_u`,`n_pd_${K[j]}_r`,'a_cpd'+j,'n_median'],'web',''));
ner('n_comm','Communicating branch','Joins the ulnar and median digital nerves in the palm (Berrettini). Found in about 6 in 10 hands.',{Links:'Fourth and third common palmar digital nerves'},['n_cpd3','n_cpd4','a_spa'],'ramus communicans Berrettini');
ner('n_rca','Riche-Cannieu connection','Joins the median and ulnar motor branches in the thenar muscles, in about half of hands.',{Links:'Recurrent motor branch of the median nerve and deep branch of the ulnar nerve','Why it matters':'Thenar muscles can keep working after a median nerve injury'},['n_rmb','n_ulnar_deep','fpb_d'],'Riche Cannieu anastomosis communicating');
group='Ulnar nerve';
ner('n_ulnar','Ulnar nerve','Enters the hand through the ulnar tunnel (Guyon’s canal), on the ulnar side of the artery.',{Muscles:'In the forearm: FCU, and FDP to the ring and small fingers. In the hand: hypothenar muscles, interossei, third and fourth lumbricals, adductor pollicis, and usually the deep head of FPB',Skin:'Small finger and the ulnar half of the ring finger'},['n_ulnar_sup','n_ulnar_deep','a_ulnar','pcl'],'Guyon');
ner('n_ulnar_sup','Superficial branch, ulnar nerve','Divides into the digital nerves of the ring and small fingers.',{Muscles:'Palmaris brevis',Skin:'Palmar small finger and the ulnar half of the ring finger'},['n_ulnar','n_cpd4','n_pd_small_u','pb'],'sensory');
ner('n_ulnar_deep','Deep branch, ulnar nerve','Turns around the hook of the hamate and crosses the palm with the deep arch.',{Muscles:'Hypothenar muscles, interossei, third and fourth lumbricals, adductor pollicis, and usually the deep head of FPB'},['n_ulnar','a_dpa','pt_hook','adp_t'],'motor branch');
ner('n_cpd4','Common palmar digital nerve, fourth','Divides in the distal palm, before the common artery does.',{From:'Superficial branch of the ulnar nerve',Skin:'Facing sides of the ring and small fingers'},['n_pd_ring_u','n_pd_small_r','a_cpd4','n_comm'],'web');
ner('n_dub','Dorsal branch, ulnar nerve','Leaves the nerve in the distal forearm and passes under FCU to the back of the hand.',{Skin:'Ulnar side of the dorsal hand, small finger and part of the ring finger; varies'},['n_ulnar','fcu','n_dd_small_u'],'dorsal sensory cutaneous branch DSBUN');
group='Radial nerve';
ner('n_srn','Superficial branch, radial nerve','Comes out from under the brachioradialis tendon and branches over the radial wrist.',{Skin:'Radial side of the dorsal hand, thumb, index and long fingers; varies'},['br','c1s','n_dd_thumb_u','ar_snuffbox'],'SRN SBRN sensory Wartenberg');
ner('n_lacn','Lateral antebrachial cutaneous nerve','Runs under the skin beside the radial artery. It often joins the superficial radial nerve.',{From:'Musculocutaneous nerve',Skin:'Radial forearm, to the base of the thenar eminence'},['a_radial','n_srn','fcr'],'LACN LABC musculocutaneous');
ner('n_pin','Posterior interosseous nerve','Its last part runs in the floor of the fourth extensor compartment.',{Muscles:'Finger and thumb extensors, APL and ECU, through branches that leave in the forearm',Joints:'Dorsal wrist capsule'},['c4s','cap_wrist','a_pia'],'PIN terminal branch');
const palmFrom=[['Median nerve','Median nerve'],['Median nerve','Second common palmar digital nerve'],['Second common palmar digital nerve','Third common palmar digital nerve'],['Third common palmar digital nerve','Fourth common palmar digital nerve'],['Fourth common palmar digital nerve','Superficial branch of the ulnar nerve']],
 palmSee=[['n_median','n_median'],['n_median','n_cpd2'],['n_cpd2','n_cpd3'],['n_cpd3','n_cpd4'],['n_cpd4','n_ulnar_sup']],RU=[['r','Radial'],['u','Ulnar']];
group='Proper digital nerves';
five.forEach(i=>RU.forEach(([s,S],k)=>ner(`n_pd_${K[i]}_${s}`,`${S} digital nerve`,i?'Runs beside the flexor sheath, palmar to the digital artery.':'Lies close under the skin at the MCP crease.',{From:palmFrom[i][k],Skin:`${S} side of the ${i?'palmar finger':'palmar thumb'}, the pulp and the nail bed`},[palmSee[i][k],i===1&&!k?'a_radialis_indicis':`a_pd_${K[i]}_${s}`,...(i?['cleland_'+K[i],'grayson_'+K[i]]:['a1_thumb'])],'proper palmar digital nerve PDN',F[i])));
[1,2,3].forEach(i=>ner('n_db_'+K[i],'Dorsal branches of the digital nerves','Leave the palmar digital nerves near the proximal phalanx and pass dorsally.',{Skin:'Dorsal finger beyond the PIP joint'},[`n_pd_${K[i]}_r`,`n_pd_${K[i]}_u`],'',F[i]));
group='Dorsal digital nerves';
const dorF=[['n_srn','n_srn'],['n_srn','n_srn'],['n_srn','n_dub'],['n_dub','n_dub'],['n_dub','n_dub']];
five.forEach(i=>RU.forEach(([s,S],k)=>ner(`n_dd_${K[i]}_${s}`,`${S} dorsal digital nerve`,i===0||i===4?'Reaches the nail region.':'Usually ends over the middle phalanx.',{From:dorF[i][k]==='n_srn'?'Superficial branch of the radial nerve':'Dorsal branch of the ulnar nerve; varies',Skin:`${S} side of the dorsal ${i?'finger':'thumb'}`},[dorF[i][k],...(i&&i<4?['n_db_'+K[i]]:[]),'v_dd_'+K[i]],'sensory',F[i])));

/* ---------- arteries ---------- */
layer='artery';
const art=(id,name,line,From,Supplies,see,also,finger)=>add(id,name,line,{From,Supplies},see,also,finger);
group='Radial artery and deep arch';
art('a_radial','Radial artery','Crosses the snuffbox, then passes between the heads of the first dorsal interosseous.','Brachial artery','Thumb, radial index finger and the deep palmar arch',['a_dpa','a_spb','a_princeps','ar_snuffbox'],'pulse');
art('a_dpa','Deep palmar arch','Lies across the metacarpal bases, deep to the flexor tendons.','Mainly the radial artery, joined by the deep branch of the ulnar artery','Palmar metacarpal arteries and the interossei',['a_radial','a_dpb','a_pma','n_ulnar_deep'],'DPA');
art('a_scaph_d','Scaphoid branches, dorsal','Enter along the dorsal ridge of the scaphoid and run back to its proximal pole.','Radial artery, in the snuffbox','70 to 80% of the scaphoid, including the whole proximal pole',[c('Scaphoid'),'a_radial','a_scaph_p'],'scaphoid blood supply nonunion avascular necrosis proximal pole');
art('a_scaph_p','Scaphoid branches, palmar','Enter near the scaphoid tubercle.','Radial artery or its superficial palmar branch','20 to 30% of the scaphoid, at its distal end',[c('Scaphoid'),'a_spb','a_scaph_d'],'scaphoid blood supply tubercle distal pole');
art('a_spb','Superficial palmar branch, radial artery','Crosses or passes through the thenar muscles. Its size varies.','Radial artery, at the wrist','Thenar muscles; may complete the superficial arch',['a_radial','a_spa','apb'],'');
art('a_princeps','Princeps pollicis artery','Runs along the ulnar side of the first metacarpal, then divides.','Radial artery, as it enters the palm','Both sides of the thumb',['a_pd_thumb_r','a_pd_thumb_u','a_radial'],'first palmar metacarpal artery',F[0]);
art('a_radialis_indicis','Radialis indicis artery','The radial digital artery of the index finger. Its origin varies.','Shown from the radial artery; may come from either arch','Radial side of the index finger',['a_radial','n_pd_index_r','a_pd_index_u'],'proper digital artery',F[1]);
art('a_pma','Palmar metacarpal arteries','Run on the interossei and join the common digital arteries near the webs.','Deep palmar arch','Interossei and metacarpals',['a_dpa','a_cpd2','a_cpd3','a_cpd4'],'');
group='Ulnar artery and superficial arch';
art('a_ulnar','Ulnar artery','Passes through the ulnar tunnel, on the radial side of the ulnar nerve.','Brachial artery','Superficial palmar arch and the finger arteries',['a_spa','a_dpb','n_ulnar','pcl'],'Guyon pulse');
art('a_spa','Superficial palmar arch','Lies just deep to the palmar aponeurosis, distal to the deep arch. Its form varies.','Ulnar artery; other vessels may complete it on the radial side','Common palmar digital arteries',['a_ulnar','a_cpd3','apo','ln_kaplan'],'SPA');
art('a_dpb','Deep palmar branch, ulnar artery','Goes with the deep branch of the ulnar nerve between the hypothenar muscles.','Ulnar artery','Hypothenar muscles; completes the deep arch',['a_ulnar','a_dpa','n_ulnar_deep'],'');
four.slice(1).forEach((j,k)=>art('a_cpd'+j,`Common palmar digital artery, ${['second','third','fourth'][k]}`,'Divides near the web, beyond the division of the nerve.','Superficial palmar arch',`Facing sides of the ${NW[k]} fingers`,['a_spa',`a_pd_${K[j-1]}_u`,`a_pd_${K[j]}_r`,'n_cpd'+j],'web'));
group='Finger and thumb arteries';
five.forEach(i=>RU.forEach(([s,S],k)=>{if(i===1&&!k)return;
 art(`a_pd_${K[i]}_${s}`,`${S} digital artery`,i?'Lies dorsal and lateral to the digital nerve in the finger.':'Runs with the digital nerve of the thumb.',i?(i===4&&k?'Superficial palmar arch':`${['Second','Third','Fourth'][k?i-1:i-2]} common palmar digital artery`):'Princeps pollicis artery',`${S} side of the ${i?'finger':'thumb'}`,[`n_pd_${K[i]}_${s}`,'a_arch_'+K[i],i?(i===4&&k?'a_spa':'a_cpd'+(k?i+1:i)):'a_princeps'],'proper palmar digital artery PDA',F[i]);}));
structures.a_dpa.facts.push(['Complete in','About 95% of hands']);structures.a_spa.facts.push(['Complete in','About 80% of hands']);
for(const [a,b] of [['index_u','ulnar'],['long_u','ulnar'],['ring_r','radial'],['small_r','radial']])structures['a_pd_'+a].facts.push(['Size',`Usually the larger of the two: the ${b} artery in the ${a[0]==='i'||a[0]==='l'?'index and long':'ring and small'} fingers`]);
five.forEach(i=>art('a_arch_'+K[i],i?'Digital arterial arches':'Digital arterial arches',i?'Join the two digital arteries near the PIP and DIP joints and in the pulp.':'Join the two digital arteries near the IP joint and in the pulp.','Both digital arteries',`Joints, ${i?'vincula, ':''}pulp and nail bed`,[i===1?'a_radialis_indicis':`a_pd_${K[i]}_r`,`a_pd_${K[i]}_u`,...(i?['vinc_'+K[i]]:[]),'nail_bed_'+K[i]],'transverse palmar arch nail bed',F[i]));
group='Dorsal hand arteries';
four.forEach(j=>art('a_dma'+j,`Dorsal metacarpal artery, ${['first','second','third','fourth'][j-1]}`,j===1?'Runs on or in the first dorsal interosseous toward the index finger.':'Runs on the interosseous muscle to the web.',j===1?'Radial artery, in the snuffbox':'Dorsal carpal arch and perforating branches of the deep arch',j===1?'Skin over the proximal index finger':`Dorsal skin of the ${NW[j-2]} fingers near the web`,['dio'+j,j===1?'a_radial':'a_dca'],'DMA '+(j===1?'FDMA kite flap':'')));
RU.forEach(([s,S])=>art('a_dth_'+s,`${S} dorsal artery`,'Small vessel along the side of the dorsal thumb.','Radial artery','Dorsal skin of the thumb',['a_radial','a_princeps'],'dorsal digital',F[0]));
group='Wrist arteries';
art('a_dca','Dorsal carpal arch','Crosses the back of the carpus deep to the extensor tendons.','Radial, ulnar and interosseous arteries','Carpal bones and the dorsal metacarpal arteries',['a_dma2','a_radial','a_pia'],'dorsal intercarpal arch');
art('a_pca','Palmar carpal arch','Small vessel across the front of the distal radius.','Radial, ulnar and anterior interosseous arteries','Distal radius and carpal bones',['a_radial','a_ulnar','pq'],'palmar radiocarpal arch');
art('a_aia','Anterior interosseous artery','Runs on the interosseous membrane; its dorsal branch passes to the back of the wrist.','Common interosseous artery','Pronator quadratus, distal radius and carpus',['n_ain','a_pca','a_dca','iom'],'AIA');
art('a_pia','Posterior interosseous artery','Runs between the extensor muscles to the dorsal carpal arch.','Common interosseous artery','Extensor muscles and dorsal forearm skin',['a_dca','n_pin'],'PIA flap');

/* ---------- veins ---------- */
layer='vein';
const vei=(id,name,line,Drains,Into,see,also,finger)=>add(id,name,line,{Drains,'Drains into':Into},see,also,finger);
const VN='Vein patterns vary a great deal; one common form is shown.';
group='Dorsal veins';
five.forEach(i=>vei('v_dd_'+K[i],'Dorsal digital veins',i?'The main veins of the finger. Arches join them over the phalanges.':'The main veins of the thumb.',i?'Finger, nail bed and pulp':'Thumb, nail bed and pulp',i?(i===4?'Dorsal metacarpal veins, on the ulnar side':'Dorsal metacarpal veins'):'Cephalic vein',[i?'v_dmv'+i:'v_ceph','v_pd_'+K[i],'n_dd_'+K[i]+'_u'],'replant',F[i]));
four.forEach(j=>vei('v_dmv'+j,`Dorsal metacarpal vein, ${['first','second','third','fourth'][j-1]}`,'Lies in the fat under the skin, superficial to the extensor tendons.','Dorsal veins of the neighboring fingers','Dorsal venous network',['v_dvn','v_ic'],''));
vei('v_dvn','Dorsal venous network','Cross links between the dorsal metacarpal veins, in the middle layer of the dorsal fat.','Dorsal hand','Cephalic and basilic veins',['v_ceph','v_bas','v_dmv2'],'dorsal venous arch IV');
vei('v_ic','Intercapitular veins','Pass between the metacarpal heads, from the palm to the back of the hand.','Palmar digital and web veins','Dorsal metacarpal veins',['v_nat','v_dmv3'],'');
vei('v_perf1','Perforating vein, first web','Joins the deep and dorsal veins through the first web space.','Deep palmar veins','Dorsal veins of the radial hand',['v_radial','v_ceph'],'');
group='Forearm veins';
vei('v_ceph','Cephalic vein','Forms over the snuffbox and runs up the radial side of the forearm.','Radial side of the dorsal hand, and the thumb','Axillary vein',['v_dvn','v_dd_thumb','ar_snuffbox'],'');
vei('v_bas','Basilic vein','Forms over the ulnar dorsal hand and runs up the ulnar side of the forearm.','Ulnar side of the dorsal hand','Brachial or axillary vein',['v_dvn','v_dmv4'],'');
vei('v_mab','Median antebrachial vein','Runs up the front of the forearm under the skin. It varies.','Superficial veins of the palm','Median cubital or basilic vein',['v_spv'],'median vein of the forearm');
group='Palmar veins';
five.forEach(i=>vei('v_pd_'+K[i],'Palmar digital veins','Fine veins under the palmar skin, smaller than the dorsal veins.',i?'Palmar finger':'Palmar thumb',i?'Natatory and dorsal veins':'Dorsal veins of the thumb',['v_dd_'+K[i],...(i?['v_nat']:[])],'',F[i]));
vei('v_nat','Natatory vein','Crosses the webs just under the skin.','Palmar digital veins','Intercapitular veins',['v_ic','nat'],'web');
vei('v_spv','Superficial palmar veins','Fine network under the skin of the palm.','Skin of the palm','Median antebrachial vein',['v_mab'],'');
vei('v_spva','Superficial palmar venous arch','Runs in pairs beside the superficial palmar arch.','Common palmar digital veins','Ulnar and radial veins',['a_spa','v_ulnar'],'venae comitantes');
vei('v_dpva','Deep palmar venous arch','Runs in pairs beside the deep palmar arch.','Palmar metacarpal veins','Radial and ulnar veins',['a_dpa','v_radial'],'venae comitantes');
vei('v_radial','Radial veins','A pair that runs beside the radial artery.','Deep palmar venous arch','Brachial veins',['a_radial'],'venae comitantes');
vei('v_ulnar','Ulnar veins','A pair that runs beside the ulnar artery.','Palmar venous arches','Brachial veins',['a_ulnar'],'venae comitantes');

/* ---------- muscles ---------- */
layer='muscle';
const MOT='Median nerve, recurrent motor branch',DU='Ulnar nerve, deep branch',AIN='Anterior interosseous nerve (median)',PIN='Posterior interosseous nerve (radial)';
const mus=(id,name,line,Origin,Insertion,Action,Nerve,see,also,finger)=>add(id,name,line,{Origin,Insertion,Action,Nerve},see,also,finger);
group='Thenar and adductor';
mus('apb','Abductor pollicis brevis','The most superficial thenar muscle.','Flexor retinaculum, scaphoid tubercle and trapezium','Radial base of the thumb’s proximal phalanx, and its extensor expansion','Lifts the thumb away from the palm (palmar abduction)',MOT,['fpb_s','op','tcl'],'APB');
mus('fpb_s','Flexor pollicis brevis, superficial head','Lies on the ulnar side of abductor pollicis brevis.','Flexor retinaculum and trapezium','Radial sesamoid and radial base of the thumb’s proximal phalanx','Flexes the thumb MCP joint','Median nerve, recurrent motor branch; varies',['fpb_d','apb','ses_tr'],'FPB');
mus('fpb_d','Flexor pollicis brevis, deep head','Passes deep to the FPL tendon to join the superficial head.','Trapezoid and capitate','Radial sesamoid, with the superficial head','Flexes the thumb MCP joint','Ulnar nerve, deep branch; varies',['fpb_s','fpl','adp_o'],'FPB');
mus('op','Opponens pollicis','Lies deep to abductor pollicis brevis.','Flexor retinaculum and trapezium','Radial border of the first metacarpal','Brings the first metacarpal across the palm and rotates it (opposition)',MOT,['apb',mc(0)],'OP');
mus('adp_o','Adductor pollicis, oblique head','Joins the transverse head at the ulnar sesamoid.','Capitate and bases of the second and third metacarpals','Ulnar sesamoid, ulnar base of the thumb’s proximal phalanx, and its extensor expansion','Adducts the thumb; main power for key pinch',DU,['adp_t','ses_tu','dio1'],'AdP');
mus('adp_t','Adductor pollicis, transverse head','Crosses the palm, palmar to the interossei.','Palmar surface of the third metacarpal','Ulnar sesamoid, ulnar base of the thumb’s proximal phalanx, and its extensor expansion','Adducts the thumb; main power for key pinch',DU,['adp_o','ses_tu','dio1'],'AdP');
group='Hypothenar';
mus('pb','Palmaris brevis','Thin slips in the fat over the hypothenar muscles.','Flexor retinaculum and ulnar border of the palmar aponeurosis','Skin of the ulnar border of the palm','Tightens the skin of the palm for grip','Ulnar nerve, superficial branch',['apo','adm'],'PB');
mus('adm','Abductor digiti minimi','The most ulnar hypothenar muscle.','Pisiform and the end of the FCU tendon','Ulnar base of the small finger’s proximal phalanx, and its extensor hood','Spreads the small finger away from the ring finger',DU,['fdm','odm',c('Pisiform')],'ADM');
mus('fdm','Flexor digiti minimi brevis','Lies on the radial side of abductor digiti minimi.','Hook of the hamate and flexor retinaculum','Ulnar base of the small finger’s proximal phalanx','Flexes the small finger MCP joint',DU,['adm','odm',c('Hamate')],'FDM');
mus('odm','Opponens digiti minimi','The deepest hypothenar muscle.','Hook of the hamate and flexor retinaculum','Ulnar border of the fifth metacarpal','Flexes and rotates the fifth metacarpal to cup the palm',DU,['adm','fdm',mc(4)],'ODM');
group='Lumbricals';
const lumO=['Radial side of the index FDP tendon','Radial side of the long finger FDP tendon','Facing sides of the long and ring finger FDP tendons','Facing sides of the ring and small finger FDP tendons'];
four.forEach(i=>mus('lum'+i,O[i-1]+' lumbrical','Passes palmar to the deep transverse metacarpal ligament.',lumO[i-1],`Radial lateral band of the ${F[i]}’s extensor hood`,'Extends the PIP and DIP joints and helps flex the MCP joint',i<3?'Median nerve':DU,['fdp_'+K[i],'hood_'+K[i],'lb_'+K[i]],'intrinsic '+F[i]));
structures.lum3.facts.push(['Varies','The median nerve supplies it too in about 6 in 10 hands']);
group='Interossei';
const dioS=['radial side of the index finger','radial side of the long finger','ulnar side of the long finger','ulnar side of the ring finger'],dioA=['Moves the index finger away from the long finger','Moves the long finger to the radial side','Moves the long finger to the ulnar side','Moves the ring finger away from the long finger'],dioF=[1,2,2,3];
four.forEach(i=>mus('dio'+i,O[i-1]+' dorsal interosseous',`Fills the space between the ${D[i-1]} and ${D[i]} metacarpals.`,`Facing sides of the ${D[i-1]} and ${D[i]} metacarpals`,i===1?'Mainly the radial base of the index finger’s proximal phalanx':`Base of the proximal phalanx and extensor hood, ${dioS[i-1]}`,i===1?dioA[0]+' and flexes its MCP joint; braces it in pinch':dioA[i-1]+'; flexes the MCP joint and extends the IP joints',DU,['hood_'+K[dioF[i-1]],mc(i-1),mc(i)],'intrinsic DI FDI abduct'));
const pioS=['Ulnar side of the second metacarpal','Radial side of the fourth metacarpal','Radial side of the fifth metacarpal'],pioF=[1,3,4],pioT=['ulnar','radial','radial'];
pioF.forEach((f,j)=>mus('pio'+(j+1),O[j]+' palmar interosseous',`Acts on the ${F[f]}, dorsal to the deep transverse metacarpal ligament.`,pioS[j],`Mainly the extensor hood, ${pioT[j]} side of the ${F[f]}`,`Draws the ${F[f]} toward the long finger; flexes the MCP joint and extends the IP joints`,DU,['hood_'+K[f],mc(f)],'intrinsic PI adduct'));
group='Forearm flexors';
mus('fds_m','Flexor digitorum superficialis','Muscle belly, distal end shown.','Medial epicondyle, coronoid process and radius','Sides of the middle phalanges, index to small finger','Flexes the PIP joints','Median nerve',four.map(i=>'fds_'+K[i]),'FDS sublimis');
mus('fdp_m','Flexor digitorum profundus','Muscle belly, distal end shown.','Ulna and interosseous membrane','Palmar bases of the distal phalanges, index to small finger','Flexes the DIP joints','Index and long: anterior interosseous nerve (median). Ring and small: ulnar nerve',four.map(i=>'fdp_'+K[i]),'FDP');
mus('fpl_m','Flexor pollicis longus','Muscle belly, distal end shown.','Radius and interosseous membrane','Palmar base of the thumb’s distal phalanx','Flexes the thumb IP joint',AIN,['fpl'],'FPL');
mus('pq','Pronator quadratus','Square muscle across the distal radius and ulna, deep to the flexor tendons.','Palmar surface of the distal ulna','Palmar surface of the distal radius','Pronates the forearm and steadies the distal radioulnar joint',AIN,['Radius','Ulna'],'PQ');
group='Forearm extensors';
mus('edc_m','Extensor digitorum','Muscle belly, distal end shown.','Lateral epicondyle','Extensor hoods and middle phalanges, index to small finger','Extends the MCP joints',PIN,four.map(i=>'edc_'+K[i]),'EDC communis');
mus('ei_m','Extensor indicis','Muscle belly. It often reaches further distally than the others.','Distal ulna and interosseous membrane','Extensor hood of the index finger, on the ulnar side of the EDC tendon','Extends the index finger on its own',PIN,['ei'],'EIP proprius');
mus('edm_m','Extensor digiti minimi','Muscle belly, distal end shown.','Lateral epicondyle','Extensor hood of the small finger','Extends the small finger on its own',PIN,['edm'],'EDM EDQ');
mus('ecu_m','Extensor carpi ulnaris','Muscle belly, distal end shown.','Lateral epicondyle and ulna','Ulnar base of the fifth metacarpal','Extends and ulnar deviates the wrist',PIN,['ecu'],'ECU');
mus('apl_m','Abductor pollicis longus','Muscle belly, distal end shown.','Ulna, radius and interosseous membrane','Radial base of the first metacarpal, often the trapezium too','Abducts and extends the thumb at the CMC joint',PIN,['apl'],'APL');
mus('epb_m','Extensor pollicis brevis','Muscle belly, distal end shown.','Radius and interosseous membrane','Dorsal base of the thumb’s proximal phalanx','Extends the thumb MCP joint',PIN,['epb'],'EPB');
mus('epl_m','Extensor pollicis longus','Muscle belly, distal end shown.','Ulna and interosseous membrane','Dorsal base of the thumb’s distal phalanx','Extends the thumb IP joint and lifts the thumb dorsally',PIN,['epl'],'EPL');

/* ---------- tendons ---------- */
layer='tendon';
const ten=(id,name,line,Insertion,Action,Nerve,extra,see,also,finger)=>add(id,name,line,{Insertion,Action,...extra,Nerve},see,also,finger);
group='Flexor tendons';
four.forEach(i=>ten('fds_'+K[i],'Flexor digitorum superficialis tendon','Splits around the profundus tendon and rejoins dorsal to it (Camper’s chiasm).','Palmar sides of the middle phalanx, by two slips','Flexes the PIP joint','Median nerve',{},['fdp_'+K[i],'fds_m','a2_'+K[i]],'FDS sublimis decussation Camper',F[i]));
four.forEach(i=>ten('fdp_'+K[i],'Flexor digitorum profundus tendon','Passes through the division of the superficialis tendon.','Palmar base of the distal phalanx','Flexes the DIP joint and helps at the PIP and MCP joints',i<3?AIN:'Ulnar nerve',{},['fds_'+K[i],'fdp_m','lum'+i],'FDP',F[i]));
ten('fpl','Flexor pollicis longus tendon','Runs through the carpal tunnel and between the two sesamoids of the thumb.','Palmar base of the thumb’s distal phalanx','Flexes the thumb IP joint',AIN,{},['fpl_m','ob_thumb','rb'],'FPL');
ten('fcr','Flexor carpi radialis tendon','Runs beside the trapezium in its own tunnel, outside the carpal tunnel.','Palmar base of the second metacarpal, often the third too','Flexes and radially deviates the wrist','Median nerve',{},['fcrs',mc(1),c('Trapezium')],'FCR');
ten('fcu','Flexor carpi ulnaris tendon','Ends on the pisiform; its pull carries on through two ligaments.','Pisiform, then the hook of the hamate and fifth metacarpal base through the pisohamate and pisometacarpal ligaments','Flexes and ulnar deviates the wrist','Ulnar nerve',{},[c('Pisiform'),'pisohamate','pisometacarpal'],'FCU');
ten('pl','Palmaris longus tendon','Runs superficial to the flexor retinaculum. Absent in some people.','Flexor retinaculum and palmar aponeurosis','Tightens the palmar aponeurosis and weakly flexes the wrist','Median nerve',{},['apo','tcl'],'PL');
group='Extensor tendons';
const X=(n,s='')=>({Compartment:n+s});
four.forEach(i=>ten('edc_'+K[i],'Extensor digitorum tendon',i===4?'Varies: it can be absent, or a branch shared with the ring finger.':'Joins the extensor hood over the MCP joint and goes on as the central slip.','Extensor hood, and the middle phalanx through the central slip','Extends the MCP joint; extends the PIP joint with the intrinsic muscles',PIN,X('Fourth'),['hood_'+K[i],'cslip_'+K[i],'edc_m',i===1?'ei':i===4?'edm':'junct_long_ring'],'EDC communis',F[i]));
ten('ei','Extensor indicis tendon','Lies on the ulnar side of the index EDC tendon.','Extensor hood of the index finger','Extends the index finger on its own',PIN,X('Fourth'),['ei_m','edc_index','hood_index'],'EIP proprius');
ten('edm','Extensor digiti minimi tendon','Lies on the ulnar side of the small finger’s EDC tendon. It has two slips in about 3 of 4 hands.','Extensor hood of the small finger','Extends the small finger on its own',PIN,X('Fifth'),['edm_m','edc_small','hood_small'],'EDM EDQ');
ten('epl','Extensor pollicis longus tendon','Turns round Lister’s tubercle on the dorsal radius.','Dorsal base of the thumb’s distal phalanx','Extends the thumb IP joint and lifts the thumb dorsally',PIN,X('Third'),['epl_m','c3s','epb'],'EPL Lister');
ten('epb','Extensor pollicis brevis tendon','Runs with abductor pollicis longus along the radial wrist.','Dorsal base of the thumb’s proximal phalanx','Extends the thumb MCP joint',PIN,X('First'),['epb_m','apl','c1s'],'EPB');
ten('apl','Abductor pollicis longus tendon','Often has several slips. Two are shown.','Radial base of the first metacarpal; a slip to the trapezium in most hands','Abducts and extends the thumb at the CMC joint',PIN,X('First'),['apl_m','epb','c1s',c('Trapezium')],'APL');
ten('ecrl','Extensor carpi radialis longus tendon','The more radial of the two radial wrist extensors.','Dorsal base of the second metacarpal','Extends and radially deviates the wrist','Radial nerve',X('Second'),['ecrb','c2s',mc(1)],'ECRL');
ten('ecrb','Extensor carpi radialis brevis tendon','The most central wrist extensor.','Dorsal base of the third metacarpal','Extends the wrist','Radial nerve or one of its branches; varies',X('Second'),['ecrl','c2s',mc(2)],'ECRB');
ten('ecu','Extensor carpi ulnaris tendon','Runs in a groove beside the ulnar styloid.','Ulnar base of the fifth metacarpal','Extends and ulnar deviates the wrist, and steadies the distal radioulnar joint',PIN,X('Sixth'),['ecu_m','c6s',mc(4)],'ECU');
ten('br','Brachioradialis tendon','The only tendon here that ends on the radius.','Radial side of the distal radius, just proximal to the styloid','Flexes the elbow','Radial nerve',{},['Radius'],'BR');
group='Extensor mechanism';
const att=(id,name,line,Attaches,Role,see,also,finger)=>add(id,name,line,{Attaches,Role},see,also,finger);
four.forEach(i=>att('hood_'+K[i],'Extensor hood','Where the extensor tendon meets the intrinsic muscles, over the proximal phalanx.','Extensor tendon in the midline; interosseous and lumbrical tendons at its edges','Lets the intrinsic muscles flex the MCP joint and extend the IP joints',['edc_'+K[i],'lb_'+K[i],'rsb_'+K[i]],'dorsal aponeurosis expansion apparatus',F[i]));
four.forEach(i=>att('cslip_'+K[i],'Central slip','The middle part of the extensor tendon, over the PIP joint.','Dorsal base of the middle phalanx','Extends the PIP joint. Loss of it leads to a boutonnière deformity.',['edc_'+K[i],'lb_'+K[i],'tri_'+K[i],ph('Middle',i)],'boutonniere central band',F[i]));
att('adap_thumb','Adductor aponeurosis','Spreads from the adductor pollicis over the ulnar side of the thumb MCP joint.','Adductor pollicis to the extensor pollicis longus tendon','Covers the ulnar collateral ligament. A torn ligament can come to lie superficial to it (Stener lesion).',['adp_o','ucl_mcp_thumb','epl','usb_thumb'],'Stener gamekeeper skier hood',F[0]);
four.forEach(i=>att('lb_'+K[i],'Lateral bands and terminal tendon','Pass either side of the PIP joint and join over the middle phalanx.','Dorsal base of the distal phalanx','Extend the DIP joint, and the PIP joint with the central slip',['cslip_'+K[i],'hood_'+K[i],'tri_'+K[i],'rorl_'+K[i]],'conjoined lateral band',F[i]));
[['r','Radial'],['u','Ulnar']].forEach(([s,S])=>five.forEach(i=>att(s+'sb_'+K[i],S+' sagittal band','Wraps the side of the MCP joint.',i?'Extensor tendon to the volar plate and deep transverse metacarpal ligament':'Extensor tendons to the volar plate','Keeps the extensor tendon centered over the metacarpal head',[(s==='r'?'u':'r')+'sb_'+K[i],i?'edc_'+K[i]:'epl','vp_mcp_'+K[i]],'',F[i])));
[[1,2],[2,3],[3,4]].forEach(([a,b])=>att(`junct_${K[a]}_${K[b]}`,'Junctura tendinum','Band between neighboring extensor tendons, proximal to the MCP joints. Its form varies.',`EDC tendons of the ${F[a]} and ${F[b]}`,'Shares pull between the tendons and limits how far one finger extends alone',['edc_'+K[a],'edc_'+K[b]],'juncturae intertendinous connection',`${K[a]} to ${K[b]}`));

/* ---------- pulleys and synovial sheaths ---------- */
layer='sheath';
const pul={a1:['A1 pulley','Over the MCP joint.','Volar plate of the MCP joint','Holds the flexor tendons against the joint',['a2_','vp_mcp_']],a2:['A2 pulley','Over the proximal half of the proximal phalanx. The longest pulley.','Proximal phalanx','With A4, the main restraint against bowstringing',['a1_','a4_']],c1:['C1 pulley','Thin crossing fibers between A2 and A3.','Proximal phalanx','Folds as the finger bends',['a2_','a3_']],a3:['A3 pulley','Small ring over the PIP joint.','Volar plate of the PIP joint','Holds the tendons close at the PIP joint',['a2_','a4_','vp_pip_']],c2:['C2 pulley','Thin crossing fibers between A3 and A4.','Middle phalanx','Folds as the finger bends',['a3_','a4_']],a4:['A4 pulley','Over the middle of the middle phalanx.','Middle phalanx','With A2, the main restraint against bowstringing',['a2_','a3_']],c3:['C3 pulley','Thin crossing fibers between A4 and A5.','Middle phalanx','Folds as the finger bends',['a4_','a5_']],a5:['A5 pulley','Small ring over the DIP joint.','Volar plate of the DIP joint','Holds the profundus tendon close at the DIP joint',['a4_','vp_dip_']]};
four.forEach(i=>{group=C[i]+' pulleys';for(const [k,p] of Object.entries(pul))att(k+'_'+K[i],p[0],p[1],p[2],p[3],[...p[4].map(s=>s+K[i]),(/a4|c3|a5/.test(k)?'fdp_':'fds_')+K[i]].slice(0,4),k[0]==='a'?'annular':'cruciate cruciform',F[i]);});
group='Thumb pulleys';
att('a1_thumb','A1 pulley','Over the MCP joint, centered on the two sesamoids.','Volar plate of the MCP joint and base of the proximal phalanx','Holds the FPL tendon against the joint',['av_thumb','ob_thumb','vp_mcp_thumb'],'annular',F[0]);
att('av_thumb','Variable annular pulley','Between A1 and the oblique pulley. Its form varies and it can be absent.','Proximal phalanx','Adds to the restraint from A1 and the oblique pulley',['a1_thumb','ob_thumb'],'Av annular',F[0]);
att('ob_thumb','Oblique pulley','Runs from proximal ulnar to distal radial, in line with the adductor.','Proximal phalanx','A main restraint against bowstringing of the FPL tendon',['a1_thumb','a2_thumb','fpl'],'',F[0]);
att('a2_thumb','A2 pulley','Over the IP joint.','Volar plate of the IP joint','Holds the FPL tendon close at the IP joint',['ob_thumb','vp_ip_thumb'],'annular',F[0]);
group='Flexor synovial sheaths';
const wrap=(id,name,line,Contains,see,also,finger)=>add(id,name,line,{Contains},see,also,finger);
five.forEach(i=>wrap('syn_'+K[i],'Digital synovial sheath',[ 'Continuous with the radial bursa.','Starts at the metacarpal neck.','Starts at the metacarpal neck.','Starts at the metacarpal neck.','Usually continuous with the ulnar bursa.'][i],i?'FDS and FDP tendons':'FPL tendon',i?['fds_'+K[i],'fdp_'+K[i],...(i===4?['ub']:['a2_'+K[i]])]:['fpl','rb'],'tenosynovium',F[i]));
wrap('ub','Ulnar bursa','Common flexor sheath, from proximal to the carpal tunnel to the mid palm.','All FDS and FDP tendons',['syn_small','rb','tcl'],'common flexor sheath tenosynovium');
wrap('rb','Radial bursa','From proximal to the carpal tunnel into the thumb.','FPL tendon',['syn_thumb','fpl','ub'],'tenosynovium');
wrap('fcrs','Flexor carpi radialis sheath','Beside the trapezium, outside the carpal tunnel.','FCR tendon',['fcr'],'FCR');
group='Extensor compartment sheaths';
[['APL and EPB tendons',['apl','epb'],'de Quervain'],['ECRL and ECRB tendons',['ecrl','ecrb'],''],['EPL tendon',['epl'],'Lister'],['EDC and EI tendons',['edc_long','ei'],''],['EDM tendon',['edm'],''],['ECU tendon',['ecu'],'']].forEach(([t,s,a],j)=>wrap(`c${j+1}s`,`${['First','Second','Third','Fourth','Fifth','Sixth'][j]} dorsal compartment sheath`,['Over the radial styloid.','Radial to Lister’s tubercle.','Ulnar to Lister’s tubercle.','Over the ulnar half of the distal radius.','Over the distal radioulnar joint.','Beside the ulnar styloid.'][j],t,[...s,'er'],a+' extensor tenosynovium'));

group='Vincula';
four.forEach(i=>add('vinc_'+K[i],'Vincula of the flexor tendons','Thin folds: a short and a long one to each tendon. Their pattern varies.',{Carry:'Vessels from the digital arteries to the FDS and FDP tendons'},['fdp_'+K[i],'fds_'+K[i],'a_arch_'+K[i]],'vinculum breve longum VBP VLP VBS VLS',F[i]));

/* ---------- ligaments ---------- */
layer='ligament';
const lig=(id,name,line,From,To,Role,see,also,finger)=>add(id,name,line,{From,To,Role},see,also,finger);
group='Distal radioulnar joint';
lig('prul','Palmar radioulnar ligament','Palmar edge of the triangular fibrocartilage complex.','Palmar edge of the sigmoid notch of the radius','Fovea and styloid of the ulna','Stabilizes the distal radioulnar joint',['drul','tfcc'],'TFCC DRUJ PRUL volar');
lig('drul','Dorsal radioulnar ligament','Dorsal edge of the triangular fibrocartilage complex.','Dorsal edge of the sigmoid notch of the radius','Fovea and styloid of the ulna','Stabilizes the distal radioulnar joint',['prul','tfcc'],'TFCC DRUJ DRUL');
lig('tfcc','Triangular fibrocartilage disc','Lies between the ulnar head and the carpus.','Ulnar edge of the radius','Fovea and styloid of the ulna, with the radioulnar ligaments','Carries load from the ulnar carpus to the ulna',['prul','drul',c('Triquetrum')],'TFCC articular disc');
lig('mh','Meniscus homologue','Soft tissue that fills the gap between the disc and the triquetrum.','Ulnar edge of the disc and the ulnar styloid','Triquetrum','Part of the triangular fibrocartilage complex',['tfcc','ucl_w',c('Triquetrum')],'TFCC homolog');
lig('ucl_w','Ulnar collateral ligament of the wrist','Thickening of the capsule on the ulnar side of the wrist.','Ulnar styloid','Triquetrum','Part of the triangular fibrocartilage complex',['mh','ecus','ut'],'UCL TFCC ulnocarpal');
att('ecus','ECU subsheath','Its own sheath deep to the extensor retinaculum.','Edges of the groove on the ulnar head','Keeps the ECU tendon in its groove as the forearm turns',['ecu','c6s','er','tfcc'],'extensor carpi ulnaris subluxation TFCC');
group='Forearm';
lig('iom','Interosseous membrane','Distal part shown.','Interosseous border of the radius','Interosseous border of the ulna','Joins the two forearm bones and gives origin to deep muscles',['dob','a_aia','n_ain'],'IOM');
lig('dob','Distal oblique bundle','Thick band in the distal interosseous membrane. Not present in every forearm.','Distal ulnar shaft','Distal radius, near the sigmoid notch','Helps steady the distal radioulnar joint',['iom','drul','prul'],'DOB');
group='Palmar wrist ligaments';
lig('rsc','Radioscaphocapitate ligament','Passes across the waist of the scaphoid.','Radial styloid and palmar rim of the radius','Palmar capitate','Supports the scaphoid waist and resists ulnar shift of the carpus',['lrl','uc',c('Scaphoid')],'RSC extrinsic volar');
lig('lrl','Long radiolunate ligament','Ulnar to the radioscaphocapitate ligament.','Palmar rim of the scaphoid fossa of the radius','Radial side of the palmar lunate','Holds the lunate to the radius',['rsc','srl',c('Lunate')],'LRL extrinsic volar');
lig('srl','Short radiolunate ligament','Short, broad band at the ulnar end of the radius.','Palmar rim of the lunate fossa of the radius','Palmar lunate','Holds the lunate to the radius',['lrl','ul',c('Lunate')],'SRL extrinsic volar');
lig('ul','Ulnolunate ligament','Continues the line of the short radiolunate ligament.','Palmar radioulnar ligament','Palmar lunate','Supports the ulnar side of the carpus',['ut','uc','prul'],'UL ulnocarpal');
lig('ut','Ulnotriquetral ligament','The most ulnar palmar ligament.','Palmar radioulnar ligament','Palmar triquetrum','Supports the ulnar side of the carpus',['ul','uc','prul'],'UT ulnocarpal');
lig('uc','Ulnocapitate ligament','Superficial to the other two ulnocarpal ligaments.','Region of the ulnar fovea and palmar radioulnar ligament','Palmar capitate, beside the radioscaphocapitate ligament','Supports the ulnar side of the carpus',['ul','ut','rsc'],'UC ulnocarpal arcuate');
lig('stt','Scaphotrapeziotrapezoid ligament','Covers the palmar radial side of the joint.','Scaphoid tubercle','Trapezium and trapezoid','Stabilizes the distal scaphoid',['sc',c('Trapezium')],'STT scaphotrapezial');
lig('sc','Scaphocapitate ligament','Distal and parallel to the radioscaphocapitate ligament.','Palmar distal scaphoid','Palmar capitate','Stabilizes the distal scaphoid',['stt','rsc'],'SC');
lig('tqc','Triquetrocapitate ligament','Ulnar limb of the palmar midcarpal ligaments.','Palmar triquetrum','Palmar capitate','Stabilizes the midcarpal joint',['tqh','uc'],'TC midcarpal arcuate');
lig('tqh','Triquetrohamate ligament','Short band on the ulnar side of the midcarpal joint.','Palmar triquetrum','Palmar hamate','Stabilizes the midcarpal joint',['tqc',c('Hamate')],'TH midcarpal');
lig('rsl','Radioscapholunate ligament','Soft tuft of synovium and vessels, not a strong ligament (ligament of Testut).','Palmar rim of the radius, between its two fossae','Scapholunate ligament and nearby bone','Carries vessels and nerves to the scapholunate joint',['lrl','srl','sl'],'RSL Testut Kuentz');
group='Interosseous carpal ligaments';
lig('sl','Scapholunate ligament','C-shaped. The dorsal part is the thickest and strongest.','Scaphoid','Lunate','Main link between the scaphoid and lunate',['lt','dic',c('Scaphoid'),c('Lunate')],'SL SLIL interosseous');
lig('lt','Lunotriquetral ligament','C-shaped. The palmar part is the thickest and strongest.','Lunate','Triquetrum','Main link between the lunate and triquetrum',['sl','drc',c('Triquetrum')],'LT LTIL interosseous');
lig('tt','Trapeziotrapezoid ligament','Palmar and dorsal parts shown.','Trapezium','Trapezoid','Binds the distal carpal row',['tdc','ch'],'interosseous');
lig('tdc','Trapezoidocapitate ligament','Palmar and dorsal parts shown.','Trapezoid','Capitate','Binds the distal carpal row',['tt','ch'],'trapezocapitate interosseous');
lig('ch','Capitohamate ligament','Palmar and dorsal parts shown.','Capitate','Hamate','Binds the distal carpal row',['tdc','tt'],'interosseous');
group='Dorsal wrist ligaments';
lig('drc','Dorsal radiocarpal ligament','Crosses the dorsal lunate on its way to the triquetrum.','Dorsal rim of the radius','Dorsal triquetrum, with fibers to the lunate','Resists ulnar shift of the carpus',['dic','lt'],'DRC dorsal radiotriquetral');
lig('dic','Dorsal intercarpal ligament','Forms a V with the dorsal radiocarpal ligament.','Dorsal triquetrum','Dorsal scaphoid and trapezoid','Supports the scaphoid and the head of the capitate dorsally',['drc','sl'],'DIC');
group='Pisiform ligaments';
lig('pisohamate','Pisohamate ligament','Continues the pull of the FCU tendon.','Pisiform','Hook of the hamate','Anchors the pisiform; floor of the ulnar tunnel at the wrist',['fcu','pisometacarpal'],'Guyon');
lig('pisometacarpal','Pisometacarpal ligament','Continues the pull of the FCU tendon.','Pisiform','Palmar base of the fifth metacarpal','Anchors the pisiform',['fcu','pisohamate'],'');
lig('pisotriquetral','Pisotriquetral ligaments','Bind the pisiform to the bone beneath it.','Pisiform','Palmar triquetrum','Steady the pisiform when FCU pulls',['pisohamate',c('Pisiform'),c('Triquetrum')],'');
group='Carpal and ulnar tunnels';
att('tcl','Transverse carpal ligament','The strong middle part of the flexor retinaculum, and the roof of the carpal tunnel.','Scaphoid tubercle and trapezium ridge to the pisiform and hook of the hamate','Holds the flexor tendons in the carpal tunnel and gives origin to thenar and hypothenar muscles',['frp','frd','sp_carpal','apb'],'TCL flexor retinaculum carpal tunnel');
att('pcl','Palmar carpal ligament','Thin roof of the ulnar tunnel (Guyon’s canal).','Pisiform and FCU to the flexor retinaculum','Covers the ulnar nerve and artery at the wrist',['n_ulnar','a_ulnar','tcl'],'Guyon volar carpal ligament');
group='Thumb CMC joint';
lig('aol','Anterior oblique ligament','Also called the beak ligament. Thinner than the dorsal ligaments.','Palmar trapezium','Palmar ulnar base (beak) of the first metacarpal','Steadies the palmar side of the joint',['ucl_cmc_thumb','drl'],'AOL beak volar trapeziometacarpal basal joint');
lig('ucl_cmc_thumb','Ulnar collateral ligament, CMC joint','Ulnar to the anterior oblique ligament.','Trapezium ridge and flexor retinaculum','Palmar ulnar base of the first metacarpal','Steadies the ulnar palmar side of the joint',['aol','iml'],'UCL trapeziometacarpal basal joint',F[0]);
lig('drl','Dorsoradial ligament','One of three stout dorsal ligaments.','Dorsoradial tubercle of the trapezium','Dorsal base of the first metacarpal','A main stabilizer of the thumb CMC joint',['dcl','pol'],'DRL dorsal deltoid trapeziometacarpal basal joint');
lig('dcl','Dorsal central ligament','Middle of the three dorsal ligaments.','Dorsoradial tubercle of the trapezium','Dorsal base of the first metacarpal','A main stabilizer of the thumb CMC joint',['drl','pol'],'DCL dorsal deltoid trapeziometacarpal basal joint');
lig('pol','Posterior oblique ligament','The most ulnar of the three dorsal ligaments.','Dorsal ulnar trapezium','Dorsal ulnar base of the first metacarpal','Steadies the dorsal ulnar side of the joint',['dcl','iml'],'POL dorsal deltoid trapeziometacarpal basal joint');
lig('iml','First intermetacarpal ligament','Joins the bases of the first two metacarpals.','Dorsoradial base of the second metacarpal','Ulnar base of the first metacarpal','Holds the first metacarpal against radial shift',['pol','aol'],'IML');
group='Metacarpal ligaments';
[['index','long'],['long','ring'],['ring','small']].forEach(([a,b])=>lig(`dtml_${a}_${b}`,'Deep transverse metacarpal ligament','The interossei pass dorsal to it and the lumbricals palmar.',`Volar plate of the ${a} finger MCP joint`,`Volar plate of the ${b} finger MCP joint`,'Holds the metacarpal heads together',['vp_mcp_'+a,'vp_mcp_'+b],'DTML intermetacarpal',`${a} to ${b}`));
lig('cmc_d','Dorsal carpometacarpal ligaments','Finger CMC joints.','Dorsal distal carpal row','Dorsal bases of the second to fifth metacarpals','Bind the metacarpals to the carpus',['cmc_p','mc_d'],'CMC');
lig('cmc_p','Palmar carpometacarpal ligaments','Finger CMC joints.','Palmar distal carpal row','Palmar bases of the second to fifth metacarpals','Bind the metacarpals to the carpus',['cmc_d','mc_p'],'CMC');
lig('mc_d','Dorsal metacarpal ligaments','Between neighboring metacarpal bases.','Dorsal base of one metacarpal','Dorsal base of the next','Bind the metacarpal bases together',['mc_p','mc_i'],'intermetacarpal');
lig('mc_p','Palmar metacarpal ligaments','Between neighboring metacarpal bases.','Palmar base of one metacarpal','Palmar base of the next','Bind the metacarpal bases together',['mc_d','mc_i'],'intermetacarpal');
lig('mc_i','Interosseous metacarpal ligaments','Deep between neighboring metacarpal bases.','Side of one metacarpal base','Side of the next','Bind the metacarpal bases together',['mc_d','mc_p'],'intermetacarpal');
const joints=i=>i?[['mcp','MCP',mc(i),ph('Proximal',i),'metacarpal head','proximal phalanx'],['pip','PIP',ph('Proximal',i),ph('Middle',i),'proximal phalanx head','middle phalanx'],['dip','DIP',ph('Middle',i),ph('Distal',i),'middle phalanx head','distal phalanx']]:[['mcp','MCP',mc(0),ph('Proximal',0),'metacarpal head','proximal phalanx'],['ip','IP',ph('Proximal',0),ph('Distal',0),'proximal phalanx head','distal phalanx']];
five.forEach(i=>{group=C[i]+' joints';if(i)lig('checkrein_'+K[i],'Checkrein ligaments, PIP joint','Two bands that tether the volar plate, one on each side.','Proximal corners of the volar plate','Palmar surface of the proximal phalanx','Stop hyperextension; they shorten when the joint stiffens in flexion',['vp_pip_'+K[i],'vinc_'+K[i],'a2_'+K[i]],'check rein volar plate',F[i]);
 for(const [j,J,,,a,b] of joints(i)){const t=`_${j}_${K[i]}`;
  lig('vp'+t,`Volar plate, ${J} joint`,j==='pip'?'Two checkrein ligaments tether it proximally.':'Thick distally and thin proximally.',`Palmar base of the ${b}`,j==='pip'?'Proximal phalanx, by the checkrein ligaments':`Neck of the ${a.replace(' head','')}`,'Stops hyperextension and forms the floor of the flexor sheath',['racl'+t,'uacl'+t,...(i&&j!=='ip'?[({mcp:'a1_',pip:'a3_',dip:'a5_'})[j]+K[i]]:[])],'palmar plate VP',F[i]);
  for(const [s,S] of [['r','Radial'],['u','Ulnar']]){
    lig(s+'cl'+t,`${S} collateral ligament, ${J} joint`,'Proper collateral ligament.',`${S} side of the ${a}${j==='mcp'?', dorsal to the axis of rotation':''}`,`Palmar part of the ${s==='r'?'radial':'ulnar'} base of the ${b}`,j==='mcp'?'Stabilizes the joint from side to side; tightens as the joint bends':'Stabilizes the joint from side to side',[s+'acl'+t,(s==='r'?'ucl':'rcl')+t,'vp'+t],s.toUpperCase()+'CL PCL proper',F[i]);
    lig(s+'acl'+t,`Accessory ${S.toLowerCase()} collateral ligament, ${J} joint`,'Lies palmar to the proper collateral ligament.',`${S} side of the ${a}`,'Edge of the volar plate','Stabilizes the joint from side to side when it is straight',[s+'cl'+t,'vp'+t],s.toUpperCase()+'CL ACL accessory',F[i]);}}});

group='Extensor mechanism ligaments';
four.forEach(i=>att('tri_'+K[i],'Triangular ligament','Thin sheet over the middle phalanx.','Between the two lateral bands, distal to the central slip','Stops the lateral bands sliding palmarward',['lb_'+K[i],'cslip_'+K[i]],'',F[i]));
[['r','radial'],['u','ulnar']].forEach(([s,S])=>four.forEach(i=>att(s+'trl_'+K[i],`Transverse retinacular ligament, ${S}`,'Short band at the side of the PIP joint.','Flexor sheath at the PIP joint to the edge of the lateral band','Stops the lateral band sliding dorsally',['lb_'+K[i],s+'orl_'+K[i],'a3_'+K[i]],'TRL',F[i])));
[['r','radial'],['u','ulnar']].forEach(([s,S])=>four.forEach(i=>att(s+'orl_'+K[i],`Oblique retinacular ligament, ${S}`,'Runs palmar to the PIP joint and dorsal to the DIP joint.','Proximal phalanx and flexor sheath to the terminal tendon','Links the two joints, so the DIP joint tends to extend as the PIP joint extends',['lb_'+K[i],s+'trl_'+K[i]],'ORL Landsmeer',F[i])));
group='Finger webs';
att('nat','Natatory ligament','Crosses the finger webs under the skin (superficial transverse metacarpal ligament).','Skin of the webs and the sides of the flexor sheaths','Limits how far the fingers spread',['tlpa','apo'],'web');
att('commis_p','Proximal commissural ligament','Crosses the first web in line with the transverse fibers of the palmar aponeurosis.','Palmar aponeurosis to the thumb','Supports the skin of the first web; can tighten in Dupuytren’s disease',['tlpa','commis_d'],'first web Dupuytren');
att('commis_d','Distal commissural ligament','Crosses the edge of the first web in line with the natatory ligament.','Natatory ligament to the thumb','Supports the edge of the first web; can tighten in Dupuytren’s disease',['nat','commis_p'],'first web Dupuytren');
group='Skin ligaments of the fingers';
four.forEach(i=>{
 lig('cleland_'+K[i],'Cleland’s ligaments','Dorsal to the digital nerve and artery. Four bundles on each side, at the PIP and DIP joints.','Phalanges and joint capsules beside the PIP and DIP joints','Skin at the side of the finger','Hold the skin and the nerve and artery in place as the finger bends',['grayson_'+K[i],`n_pd_${K[i]}_r`,i===1?'a_radialis_indicis':`a_pd_${K[i]}_r`],'neurovascular bundle cutaneous',F[i]);
 lig('grayson_'+K[i],'Grayson’s ligaments','Palmar to the digital nerve and artery. Thin and easily torn.','Flexor sheath','Skin at the side of the finger','Hold the nerve and artery in place and keep them from bowstringing',['cleland_'+K[i],`n_pd_${K[i]}_r`,'a4_'+K[i]],'neurovascular bundle cutaneous',F[i]);});
group='Fingertip ligaments';
five.forEach(i=>{
 lig('lil_'+K[i],'Lateral interosseous ligaments','A cord on each side of the distal phalanx, bridging its narrow waist.','Side of the base of the distal phalanx','Side of its tuft','Vessels and nerves to the nail bed pass beneath them',[ph('Distal',i),'nail_bed_'+K[i],'a_arch_'+K[i]],'rima ungulam distal phalanx',F[i]);});

/* ---------- fascia ---------- */
layer='fascia';
group='Palm';
att('apo','Palmar aponeurosis','Fan of strong fascia under the skin of the palm.','Palmaris longus tendon and flexor retinaculum to the fingers','Anchors the skin and covers the flexor tendons, vessels and nerves',['pl','tlpa','nat'],'palmar fascia pretendinous');
att('tlpa','Transverse fibers of the palmar aponeurosis','Cross the palm just proximal to the A1 pulleys (palmar aponeurosis pulley).','Vertical septa on either side of the flexor tendons','Act as a pulley proximal to A1',['apo','a1_long','nat'],'Skoog PA pulley superficial transverse ligament');
four.forEach(i=>att('slj_'+K[i],'Septa of Legueu and Juvara','Two thin walls, one on each side of the flexor tendons. The radial one is longer.','Transverse fibers of the palmar aponeurosis to the volar plate and the deep transverse metacarpal ligament','Divide the distal palm into canals: four for the flexor tendons, and three between them for the lumbricals, digital nerves and arteries',['tlpa','a1_'+K[i],'vp_mcp_'+K[i],...(i>1?['lum'+i]:['lum1'])],'vertical septa paratendinous Legueu Juvara',F[i]));
group='Flexor retinaculum';
att('frp','Flexor retinaculum, proximal part','Thickened deep fascia of the forearm, proximal to the transverse carpal ligament.','Fascia over the forearm flexors to the transverse carpal ligament','Can press on the median nerve, so it is often released with the ligament',['tcl','frd','n_median'],'volar carpal ligament antebrachial fascia carpal tunnel release');
att('frd','Flexor retinaculum, distal part','Thin fascia between the thenar and hypothenar muscles, just beyond the carpal tunnel.','Thenar muscles to the hypothenar muscles','Covers the median nerve as it divides',['tcl','frp','n_median','n_rmb'],'aponeurosis carpal tunnel');
group='Dorsal wrist';
att('er','Extensor retinaculum','Oblique band over the dorsal wrist.','Anterolateral radius to the triquetrum and pisiform','Holds the extensor tendons in six compartments',['ers','erd','c1s','c4s'],'');
att('ers','Septa of the extensor retinaculum','Six walls that run from the retinaculum down to the bone and separate the compartments.','Deep surface of the retinaculum to the distal radius','Keep each group of tendons in its own compartment',['er','erd','c3s'],'vertical septa compartments');
att('erd','Extensor retinaculum, deep layer','Thinner layer under the tendons. It is found only in the three ulnar compartments.','Radius to the ulnar side of the wrist, under the EDC, EI, EDM and ECU tendons','Floor of the fourth, fifth and sixth compartments',['er','ers','c4s','c5s'],'infratendinous');
group='Fingertips';
five.forEach(i=>lig('septa_'+K[i],'Fibrous septa of the pulp','Strands that divide the pulp fat into small compartments.','Palmar side of the distal phalanx','Skin of the pulp','Keep the pulp firm for grip. A felon is an infection within these compartments.',[ph('Distal',i),'nail_hypo_'+K[i]],'felon fingertip',F[i]));

/* ---------- spaces ---------- */
layer='space';
const spc=(id,name,line,facts,see,also,finger)=>add(id,name,line,facts,see,also,finger);
group='Deep spaces of the hand';
spc('sp_thenar','Thenar space','Between adductor pollicis and the index flexor tendons, radial to the third metacarpal.',{'In front':'Flexor tendons and first lumbrical',Behind:'Adductor pollicis','Spreads to':'The first web, around the edge of the adductor'},['adp_t','fdp_index','sp_midpalmar'],'infection abscess');
spc('sp_midpalmar','Midpalmar space','Between the flexor tendons of the long, ring and small fingers and the interossei.',{'In front':'Flexor tendons and lumbricals',Behind:'Interossei and metacarpals','Spreads to':'The web spaces along the lumbricals, and Parona’s space through the carpal tunnel'},['sp_thenar','sp_parona','lum3'],'infection abscess');
spc('sp_parona','Parona’s space','In the distal forearm, between the deep flexor tendons and pronator quadratus.',{'In front':'FDP and FPL',Behind:'Pronator quadratus','Spreads to':'The radial and ulnar bursae and the midpalmar space'},['pq','fdp_m','ub','rb'],'infection horseshoe abscess');
spc('sp_dorsal','Dorsal subaponeurotic space','On the back of the hand, between the extensor tendons and the interossei.',{'In front':'Interossei and metacarpals',Behind:'Extensor tendons and the fascia that joins them'},['edc_long','dio3','junct_long_ring'],'infection abscess');
[[1,2],[2,3],[3,4]].forEach(([a,b])=>spc(`sp_web_${K[a]}_${K[b]}`,'Web space','Fat between the bases of two fingers, under the natatory ligament.',{Contents:'The ends of the common digital nerve and artery, and the lumbrical tendon','Infection here':'A collar-button abscess, with a palmar and a dorsal pocket'},['nat',`n_cpd${b}`,`a_cpd${b}`,'lum'+b],'collar button abscess',`${K[a]} to ${K[b]}`));
group='Tunnels at the wrist';
spc('sp_carpal','Carpal tunnel','Between the carpal bones and the transverse carpal ligament.',{Roof:'Transverse carpal ligament',Floor:'Carpal bones and the palmar wrist ligaments',Contents:'Median nerve, four FDS tendons, four FDP tendons and FPL'},['tcl','n_median','ub','rb'],'CTS');
spc('sp_ulnar_1','Ulnar tunnel, zone 1','From the start of the tunnel to where the ulnar nerve divides.',{Contents:'Ulnar nerve and artery','Pressure here':'Can affect both movement and feeling'},['n_ulnar','pcl','sp_ulnar_2','sp_ulnar_3'],'Guyon canal');
spc('sp_ulnar_2','Ulnar tunnel, zone 2','Around the deep branch of the ulnar nerve, beside the hook of the hamate.',{Contents:'Deep (motor) branch of the ulnar nerve','Pressure here':'Affects movement only'},['n_ulnar_deep','a_dpb','pt_hook','sp_ulnar_1'],'Guyon canal');
spc('sp_ulnar_3','Ulnar tunnel, zone 3','Around the superficial branch of the ulnar nerve.',{Contents:'Superficial (mainly sensory) branch of the ulnar nerve, and the ulnar artery','Pressure here':'Affects mainly feeling'},['n_ulnar_sup','a_ulnar','sp_ulnar_1'],'Guyon canal');
group='Wrist joint';
spc('sp_poirier','Space of Poirier','Thin part of the palmar capsule over the joint between the lunate and the capitate.',{Borders:'Radioscaphocapitate and ulnocapitate ligaments distally, long radiolunate ligament proximally','Why it matters':'The weak spot where a lunate can dislocate into the carpal tunnel'},['rsc','lrl',c('Lunate'),c('Capitate')],'perilunate dislocation');

/* ---------- zones of the flexor tendons ---------- */
layer='zone';
const zon=(id,name,line,Tendons,see,also='',finger='')=>add(id,name,line,{Tendons},see,also,finger);
const ZN=[['1a','1A','The last part of the FDP tendon, distal to the A5 pulley.','FDP',['fdp_','a5_']],['1b','1B','From the distal edge of the A4 pulley to the A5 pulley.','FDP',['fdp_','a4_','a5_']],['1c','1C','Under the distal part of the A4 pulley, beyond the end of the FDS tendon.','FDP',['fdp_','a4_']],
 ['2a','2A','Where the two FDS slips insert on the middle phalanx.','FDP and the end of FDS',['fds_','fdp_','a4_']],['2b','2B','From the distal edge of the A2 pulley to the FDS insertion.','FDS and FDP',['fds_','fdp_','a3_']],['2c','2C','The part covered by the A2 pulley.','FDS and FDP',['a2_','fds_','fdp_']],['2d','2D','From the start of the sheath to the A2 pulley.','FDS and FDP',['a1_','fds_','fdp_']]];
four.forEach(i=>{group=C[i]+' flexor zones';ZN.forEach(([k,n,line,t,see])=>zon(`zn_${k}_${K[i]}`,'Flexor zone '+n,line,t,see.map(a=>a+K[i]),(k[0]==='2'?'no man’s land zone II ':'zone I ')+'flexor tendon repair Verdan',F[i]));});
group='Thumb flexor zones';
zon('zn_t1','Flexor zone T1','Distal to the IP joint.','FPL',['fpl','a2_thumb'],'flexor tendon repair',F[0]);
zon('zn_t2','Flexor zone T2','From the A1 pulley to the IP joint.','FPL',['fpl','a1_thumb','ob_thumb'],'flexor tendon repair',F[0]);
zon('zn_t3','Flexor zone T3','Through the thenar muscles, proximal to the A1 pulley.','FPL',['fpl','fpb_s','a1_thumb'],'flexor tendon repair',F[0]);
group='Palm and wrist flexor zones';
zon('zn_3','Flexor zone 3','In the palm, from the carpal tunnel to the start of the finger sheaths.','FDS and FDP, with the lumbricals',['fds_long','fdp_long','lum2','zn_4'],'zone III flexor tendon repair');
zon('zn_4','Flexor zone 4','In the carpal tunnel.','FDS, FDP and FPL, with the median nerve',['tcl','sp_carpal','n_median'],'zone IV flexor tendon repair');
zon('zn_5','Flexor zone 5','Proximal to the carpal tunnel.','FDS, FDP, FPL and the wrist flexors',['fds_m','fdp_m','fcr'],'zone V spaghetti wrist flexor tendon repair');

/* ---------- joint capsules ---------- */
layer='capsule';
group='Joint capsules';
five.forEach(i=>{for(const [j,J,,,a,b] of joints(i))add(`cap_${j}_${K[i]}`,`Joint capsule, ${J} joint`,'Sleeve around the joint. The collateral ligaments and volar plate strengthen it.',{Joins:`${a[0].toUpperCase()+a.slice(1)} and ${b}`},[`rcl_${j}_${K[i]}`,`ucl_${j}_${K[i]}`,`vp_${j}_${K[i]}`],'',F[i]);});
add('cap_cmc_thumb','Joint capsule, CMC joint','Loose enough to let the thumb turn and swing.',{Joins:'Trapezium and first metacarpal'},['aol','drl','pol'],'trapeziometacarpal basal joint',F[0]);
add('cap_wrist','Wrist joint capsule','One sleeve from the radius to the metacarpal bases, with a pouch at the distal radioulnar joint.',{'Strengthened by':'The palmar and dorsal wrist ligaments'},['rsc','drc','dic','n_pin'],'radiocarpal midcarpal');

/* ---------- bones ---------- */
layer='bone';
const bone=(id,name,line,see,finger='')=>add(id,name,line,{},see,'',finger);
group='Carpal bones';
const prox='Proximal carpal row',dist='Distal carpal row';
bone(c('Scaphoid'),'Scaphoid',prox+', radial side.',['Radius',c('Lunate'),c('Capitate'),c('Trapezium'),c('Trapezoid')]);
bone(c('Lunate'),'Lunate',prox+', center.',['Radius',c('Scaphoid'),c('Triquetrum'),c('Capitate'),c('Hamate')]);
bone(c('Triquetrum'),'Triquetrum',prox+', ulnar side.',[c('Lunate'),c('Pisiform'),c('Hamate')]);
bone(c('Pisiform'),'Pisiform',prox+', palmar to the triquetrum. A sesamoid in the FCU tendon.',[c('Triquetrum')]);
bone(c('Trapezium'),'Trapezium',dist+', at the base of the thumb.',[c('Scaphoid'),c('Trapezoid'),mc(0),mc(1)]);
bone(c('Trapezoid'),'Trapezoid',dist+', at the base of the index finger.',[c('Scaphoid'),c('Trapezium'),c('Capitate'),mc(1)]);
bone(c('Capitate'),'Capitate',dist+', center. The largest carpal bone.',[c('Scaphoid'),c('Lunate'),c('Trapezoid'),c('Hamate'),mc(1),mc(2),mc(3)]);
bone(c('Hamate'),'Hamate',dist+', ulnar side. Its hook projects into the palm.',[c('Lunate'),c('Triquetrum'),c('Capitate'),mc(3),mc(4)]);
group='Metacarpals';
const base=[[c('Trapezium')],[c('Trapezium'),c('Trapezoid'),c('Capitate'),mc(2)],[c('Capitate'),mc(1),mc(3)],[c('Capitate'),c('Hamate'),mc(2),mc(4)],[c('Hamate'),mc(3)]];
five.forEach(i=>bone(mc(i),O[i]+' metacarpal',`Metacarpal of the ${F[i]}.`,[...base[i],ph('Proximal',i)]));
group='Phalanges';
five.forEach(i=>{const t=i===0;
  bone(ph('Proximal',i),'Proximal phalanx','Between the MCP and '+(t?'IP':'PIP')+' joints.',[mc(i),ph(t?'Distal':'Middle',i)],F[i]);
  if(!t)bone(ph('Middle',i),'Middle phalanx','Between the PIP and DIP joints.',[ph('Proximal',i),ph('Distal',i)],F[i]);
  bone(ph('Distal',i),'Distal phalanx','Carries the nail and the finger pulp.'.replace('finger',t?'thumb':'finger'),[ph(t?'Proximal':'Middle',i)],F[i]);});
group='Sesamoids';
bone('ses_tr','Radial sesamoid','In the volar plate of the thumb MCP joint, where flexor pollicis brevis ends.',[mc(0),'fpb_s'],F[0]);
bone('ses_tu','Ulnar sesamoid','In the volar plate of the thumb MCP joint, where adductor pollicis ends.',[mc(0),'adp_o'],F[0]);
bone('ses_ip','IP joint sesamoid','In the volar plate of the thumb IP joint. Present in about 3 of 4 hands.',[ph('Proximal',0),'vp_ip_thumb','fpl'],F[0]);
bone('ses_i','Sesamoid','Radial side of the MCP joint. Present in about half of hands.',[mc(1)],F[1]);
bone('ses_s','Sesamoid','Ulnar side of the MCP joint. Present in about 6 in 10 hands.',[mc(4)],F[4]);
group='Forearm';
bone('Radius','Radius','Distal end shown.',['Ulna',c('Scaphoid'),c('Lunate')]);
bone('Ulna','Ulna','Distal end shown. The fibrocartilage disc separates it from the carpus.',['Radius']);

/* ---------- nails and fingertips ---------- */
layer='nail';
const nl=(id,name,line,facts,see,also,i)=>add(id+'_'+K[i],name,line,facts,see.map(s=>/_$/.test(s)?s+K[i]:s).filter(Boolean),also,F[i]);
five.forEach(i=>{group=i?C[i].replace(' finger','')+' fingernail':'Thumbnail';const tt=i?'lb_':'epl';
 nl('nail_plate','Nail plate','Hard plate of keratin. Its root lies under the proximal nail fold.',{'Made by':'Mostly the germinal matrix; the sterile matrix adds to its underside',Role:'Protects the fingertip and backs the pulp for pinch and touch'},['nail_germ_','nail_bed_','nail_lunula_'],'fingernail',i);
 nl('nail_epo','Eponychium','Thin edge of the proximal nail fold, sealed to the plate. The cuticle is what it leaves on the nail.',{Role:'Closes the gap between the nail fold and the plate'},['nail_fold_','nail_plate_','nail_lat_'],'cuticle',i);
 nl('nail_fold','Proximal nail fold','Skin over the nail root. Its underside is the roof of the nail fold.',{Role:'Covers the germinal matrix; its roof adds to the shine of the plate'},['nail_epo_','nail_germ_'],'nail wall dorsal roof perionychium',i);
 nl('nail_lat','Lateral nail folds','Skin along each side of the plate (paronychium).',{Role:'Hold the sides of the plate. Infection here is a paronychia.'},['nail_plate_','nail_epo_'],'paronychium paronychia perionychium',i);
 nl('nail_lunula','Lunula','The pale part of the germinal matrix that shows through the plate.'+(i===4?' Often hidden in the small finger.':''),{Marks:'The distal end of the germinal matrix'},['nail_germ_','nail_bed_'],'half moon',i);
 nl('nail_germ','Germinal matrix','Floor of the nail fold, under the nail root.',{Role:'Makes most of the nail plate','Close by':`The ${i?'terminal':'EPL'} tendon ends about 1 to 1.5 mm proximal to it`},['nail_lunula_','nail_plate_','nail_bed_',tt],'nail bed root',i);
 nl('nail_bed','Sterile matrix','The nail bed from the lunula to the hyponychium, close on the distal phalanx.',{Role:'Holds the plate down and adds to its underside'},['nail_germ_','nail_hypo_','a_arch_',ph('Distal',i)],'nail bed',i);
 nl('nail_hypo','Hyponychium','Skin under the free edge of the nail, where the nail bed meets the fingertip.',{Role:'Seals the space under the nail against infection'},['nail_bed_','nail_plate_','septa_'],'',i);});

/* ---------- surface landmarks ---------- */
layer='landmark';
const mark=(id,name,line,facts,see,also,finger)=>add(id,name,line,facts,see,also,finger);
group='Palm and wrist creases';
mark('cr_dpc','Distal palmar crease','Bends with the MCP joints of the long, ring and small fingers.',{'Deep to it':'Lies about 7 to 10 mm from those MCP joints, near the start of the A1 pulleys'},['cr_ppc',mc(2),mc(3),mc(4)],'distal transverse palmar heart line');
mark('cr_ppc','Proximal palmar crease','Starts with the thenar crease at the radial border of the hand.',{'Deep to it':'Closest to the MCP joint at the index finger, and farther from the joints toward the ulnar side'},['cr_dpc','cr_thenar',mc(1)],'middle palmar proximal transverse head line');
mark('cr_thenar','Thenar crease','Curves around the base of the thenar eminence.',{Use:'Carpal tunnel incisions are usually kept just ulnar to it','Deep to it':'Median nerve and its motor and palmar cutaneous branches'},['n_median','n_rmb','n_pcb','tcl'],'radial longitudinal life line carpal tunnel');
mark('cr_wrist_dist','Distal wrist crease','Runs from the scaphoid tubercle to the pisiform.',{'Deep to it':'Proximal carpal row and the start of the flexor retinaculum'},['pt_scaphoid','pt_pisiform','tcl','cr_wrist_prox'],'');
mark('cr_wrist_prox','Proximal wrist crease','About 1 cm proximal to the distal crease.',{'Deep to it':'Close to the radiocarpal joint'},['cr_wrist_dist','Radius',c('Lunate')],'');
group='Finger and thumb creases';
four.forEach(i=>{
 mark('cr_prox_'+K[i],'Proximal digital crease','At the base of the finger, level with the webs.',{'Deep to it':'Proximal phalanx, 14 to 20 mm beyond the MCP joint'},['a2_'+K[i],ph('Proximal',i)],'palmar digital crease',F[i]);
 mark('cr_mid_'+K[i],'Middle digital crease','Often double.',{'Deep to it':'About 2 to 3 mm proximal to the PIP joint'},['vp_pip_'+K[i],'a3_'+K[i]],'PIP crease',F[i]);
 mark('cr_dist_'+K[i],'Distal digital crease','The flexion crease for the DIP joint.',{'Deep to it':'About 7 to 8 mm proximal to the DIP joint'},['vp_dip_'+K[i],'fdp_'+K[i]],'DIP crease',F[i]);});
mark('cr_prox_thumb','Proximal digital crease','At the MCP joint, often double.',{'Deep to it':'A1 pulley. The digital nerves lie close under the skin here.'},['a1_thumb','n_pd_thumb_r','n_pd_thumb_u'],'MCP crease trigger thumb',F[0]);
mark('cr_dist_thumb','Distal digital crease','The flexion crease for the IP joint.',{'Deep to it':'Just proximal to the IP joint'},['vp_ip_thumb','a2_thumb'],'IP crease',F[0]);
group='Reference lines';
mark('ln_kaplan','Kaplan’s cardinal line','Drawn from the top of the first web to the hook of the hamate.',{Definition:'Four versions are in use. This is one of the two that follow the deep structures best.','On this hand':'The top of the superficial arch lies 18 mm distal to it and the top of the deep arch 8 mm distal. The recurrent motor branch lies proximal to it.',Limits:'A guide for incisions, not an exact locator'},['ln_long','ln_ring','a_spa','n_rmb'],'KCL cardinal');
mark('ln_long','Long finger line','Radial border of the long finger, carried down the palm.',{Use:'Where it meets Kaplan’s line is a guide to the recurrent motor branch','On this hand':'The branch passes 9 mm from that point, on its proximal ulnar side'},['ln_kaplan','n_rmb'],'');
mark('ln_ring','Ring finger line','Ulnar border of the ring finger, carried down the palm.',{Use:'Where it meets Kaplan’s line is a guide to the hook of the hamate','On this hand':'The hook lies 6 mm from that point'},['ln_kaplan','pt_hook','n_ulnar_deep'],'');
mark('wl','Watershed line','Ridge on the palmar side of the distal radius, just proximal to the joint.',{'Why it matters':'A plate that stands past this line can rub on the flexor tendons, FPL first','Close by':'Pronator quadratus ends proximal to it, and the palmar wrist ligaments start distal to it'},['Radius','fpl','pq','rsc'],'volar plate distal radius fracture');
group='Points you can feel';
mark('pt_pisiform','Pisiform point','At the ulnar end of the distal wrist crease.',{'Deep to it':'Pisiform, where FCU ends','Close by':'The ulnar nerve and artery pass on its radial side'},[c('Pisiform'),'fcu','n_ulnar'],'');
mark('pt_hook','Hook of the hamate','Deep in the palm, distal and radial to the pisiform. Press firmly.',{'Close by':'The deep branch of the ulnar nerve turns around it'},[c('Hamate'),'n_ulnar_deep','tcl','ln_kaplan'],'hamulus');
mark('pt_scaphoid','Scaphoid tubercle','At the radial end of the distal wrist crease, beside the FCR tendon.',{'Deep to it':'Scaphoid tubercle and the flexor retinaculum',Tip:'Easier to feel with the wrist extended'},[c('Scaphoid'),'fcr','tcl'],'');
mark('pt_trapezium','Ridge of the trapezium','Just distal to the scaphoid tubercle.',{'Deep to it':'Trapezium and the origin of the thenar muscles'},[c('Trapezium'),'pt_scaphoid','apb'],'tubercle');
mark('pt_radstyl','Radial styloid','Tip of the radius, at the proximal end of the snuffbox.',{'Close by':'APL and EPB tendons in the first compartment'},['Radius','c1s','ar_snuffbox'],'');
mark('pt_ulnstyl','Ulnar styloid','On the ulnar side of the wrist, just proximal to the triquetrum.',{'Close by':'ECU tendon and the dorsal branch of the ulnar nerve'},['Ulna','ecu','n_dub'],'');
mark('pt_lister','Lister’s tubercle','Ridge on the dorsal radius.',{'Close by':'EPL turns around its ulnar side'},['Radius','epl','ecrb'],'dorsal tubercle');
group='Areas';
mark('ar_snuffbox','Anatomic snuffbox','Hollow between the thumb extensor tendons when the thumb is extended.',{Borders:'EPL on the ulnar side; EPB and APL on the radial side',Floor:'Scaphoid and trapezium',Contents:'Radial artery. Branches of the superficial radial nerve cross over it.'},['a_radial',c('Scaphoid'),'epl','epb'],'tabatiere');

export const label=id=>{const s=structures[id];return s.name+(s.finger?', '+s.finger:'');};
