// Regions, ready-made views, and the links between muscles and nerves. Ids are the keys of structures.js.
// turn: degrees about the long axis (0 palm, 90 ulnar side, 180 back, 270 radial side). tilt: degrees, fingertips toward you when positive.
// frame: the structures that should fill the screen; anything else in the view may run off it.
import { structures } from './structures.js';

const all = Object.keys(structures), FOUR = ['index', 'long', 'ring', 'small'];
const ids = (...names) => names.flat().flatMap(n => structures[n] ? [n] : n.split(' '));           // 'a b c' or a name with spaces
const each = (stems, digits = FOUR) => digits.flatMap(d => stems.split(' ').map(s => s + '_' + d));
const group = (...names) => all.filter(id => names.includes(structures[id].group));
const bones = { carpus: group('Carpal bones'), metacarpals: group('Metacarpals'), forearm: group('Forearm').filter(id => structures[id].layer === 'bone') };
const metacarpal = n => n + ' metacarpal bone', phalanx = (p, n) => `${p} phalanx of ${n} finger of hand`;

/* ---------- regions: everything in one part of the hand. A structure can be in more than one ---------- */
const digit = (key, title, nth, more, turn = 0) => ({
  key, title, turn, line: key === 'thumb' ? 'The thumb with its metacarpal and the muscles that move it.' : 'The finger with its metacarpal and small muscles.',
  ids: [...all.filter(id => structures[id].finger.split(' ').includes(key)), ...ids(metacarpal(nth), more)],
  frame: [...['Proximal', 'Middle', 'Distal'].map(p => phalanx(p, nth.toLowerCase())).filter(id => structures[id]), 'cap_mcp_' + key, ...(key === 'thumb' ? ids(metacarpal(nth), 'Trapezium bone') : [])],
});
export const regions = [
  digit('thumb', 'Thumb', 'First', ids('Trapezium bone', 'n_rca sp_thenar apb op fpb_s fpb_d adp_o adp_t dio1 fpl epl epb apl rb n_rmb a_dma1 aol drl dcl pol iml commis_p commis_d')),
  digit('index', 'Index finger', 'Second', ids('dio1 pio1 lum1 ei n_cpd2 a_cpd2 a_dma1 a_dma2 v_dmv1 v_dmv2')),
  digit('long', 'Long finger', 'Third', ids('dio2 dio3 lum2 n_cpd2 n_cpd3 a_cpd2 a_cpd3 a_dma2 a_dma3 v_dmv2 v_dmv3')),
  digit('ring', 'Ring finger', 'Fourth', ids('dio4 pio2 lum3 n_cpd3 n_cpd4 a_cpd3 a_cpd4 a_dma3 a_dma4 v_dmv3 v_dmv4')),
  digit('small', 'Small finger', 'Fifth', ids('pio3 lum4 adm fdm odm edm n_cpd4 a_cpd4 a_dma4 v_dmv4')),
  {
    key: 'palm', title: 'Palm', turn: 0, line: 'From the carpal tunnel to the webs of the fingers.', frame: [...bones.metacarpals, 'nat'],
    ids: [...bones.metacarpals, ...bones.carpus, ...group('Thenar and adductor', 'Hypothenar', 'Lumbricals', 'Interossei', 'Palm'), ...each('fds fdp a1 vp_mcp zn_2d'),
      ...ids('sp_midpalmar sp_thenar frd zn_3 zn_t3 n_rca n_median n_rmb n_pcb n_ulnar_sup n_ulnar_deep n_comm n_cpd2 n_cpd3 n_cpd4 n_pd_thumb_r n_pd_thumb_u n_pd_index_r n_pd_small_u a_spa a_dpa a_spb a_dpb a_pma a_cpd2 a_cpd3 a_cpd4 a_princeps a_radialis_indicis a_pd_small_u',
        'v_spv v_spva v_dpva v_nat fpl rb ub syn_thumb syn_small tcl nat sp_web_index_long sp_web_long_ring sp_web_ring_small commis_p commis_d cmc_p mc_p mc_i iml cr_dpc cr_ppc cr_thenar ln_kaplan ln_long ln_ring'), ...each('dtml', ['index_long', 'long_ring', 'ring_small'])],
  },
  {
    key: 'back', title: 'Back of the hand', turn: 180, line: 'From the extensor retinaculum to the knuckles.', frame: [...bones.metacarpals],
    ids: [...bones.metacarpals, ...bones.carpus, ...each('edc rsb usb'), ...each('junct', ['index_long', 'long_ring', 'ring_small']), ...each('n_dd', FOUR.flatMap(d => [d + '_r', d + '_u'])),
      ...ids('sp_dorsal ei edm ecrl ecrb ecu c4s c5s dio1 dio2 dio3 dio4 n_srn n_dub n_dd_thumb_u a_dma1 a_dma2 a_dma3 a_dma4 v_dvn v_dmv1 v_dmv2 v_dmv3 v_dmv4 v_ic v_perf1 cmc_d mc_d mc_i iml')],
  },
  {
    key: 'wrist', title: 'Wrist', turn: 0, line: 'The wrist and the end of the forearm, front and back.', frame: [...bones.carpus, 'er', 'pq'],
    ids: [...bones.forearm, ...bones.carpus, ...bones.metacarpals, ...each('fds fdp edc'),
      ...group('Forearm flexors', 'Forearm extensors', 'Wrist arteries', 'Forearm veins', 'Extensor compartment sheaths', 'Distal radioulnar joint', 'Forearm', 'Palmar wrist ligaments', 'Interosseous carpal ligaments', 'Dorsal wrist ligaments', 'Pisiform ligaments', 'Carpal and ulnar tunnels', 'Thumb CMC joint', 'Dorsal wrist', 'Flexor retinaculum', 'Tunnels at the wrist', 'Wrist joint', 'Points you can feel', 'Areas'),
      ...ids('sp_parona zn_4 zn_5 wl a_scaph_d a_scaph_p n_lacn n_median n_pcb n_ain n_ulnar n_ulnar_sup n_ulnar_deep n_dub n_srn n_pin a_radial a_ulnar a_spb a_dpb v_radial v_ulnar fpl fcr fcu pl ei edm epl epb apl ecrl ecrb ecu br rb ub fcrs cmc_d cmc_p cap_wrist cap_cmc_thumb cr_wrist_dist cr_wrist_prox')],
  },
];

/* ---------- muscles and nerves: read from the "Nerve" line of each muscle, so the links always agree with the text ---------- */
const NERVES = [
  ['median nerve, recurrent motor branch', 'n_rmb'], ['ulnar nerve, deep branch', 'n_ulnar_deep'], ['ulnar nerve, superficial branch', 'n_ulnar_sup'],
  ['anterior interosseous nerve (median)', 'n_ain'], ['posterior interosseous nerve (radial)', 'n_pin'], ['median nerve', 'n_median'], ['ulnar nerve', 'n_ulnar'],
];
const BRANCHES = { n_median: ['n_ain', 'n_rmb'], n_ulnar: ['n_ulnar_sup', 'n_ulnar_deep'] };
// 'Ulnar nerve, deep branch; varies' -> [['Ulnar nerve, deep branch', 'n_ulnar_deep'], ['; varies']]
export function nerveLinks(text) {
  const out = []; let rest = text;
  while (rest) {
    const low = rest.toLowerCase(), [at, size, id] = NERVES.map(([n, id]) => [low.indexOf(n), n.length, id]).filter(m => m[0] >= 0).sort((a, b) => a[0] - b[0] || b[1] - a[1])[0] || [rest.length, 0];
    if (at) out.push([rest.slice(0, at)]);
    if (size) out.push([rest.slice(at, at + size), id]);
    rest = rest.slice(at + size);
  }
  return out;
}
const supply = {};
for (const id of all) for (const [k, v] of structures[id].facts) if (k === 'Nerve') for (const [, n] of nerveLinks(v)) if (n) (supply[n] ??= []).push(id);
// what a nerve supplies, itself and through its branches: muscle bellies, and the tendons whose belly is not in the model
const supplied = n => [...new Set([n, ...(BRANCHES[n] || [])].flatMap(m => supply[m] || []))];
export const musclesOf = n => { const own = supplied(n); return own.filter(id => structures[id].layer === 'muscle' || !structures[id].see.some(s => own.includes(s) && structures[s].layer === 'muscle') && ['fcr', 'pl', 'fcu'].includes(id)); };
export const territory = n => ({
  key: n, pick: n, title: structures[n].name, turn: 0, line: 'The nerve, its branches, and the muscles they supply.',
  ids: [n, ...(BRANCHES[n] || []), ...musclesOf(n), ...bones.carpus, ...bones.metacarpals, ...bones.forearm, ...group('Phalanges')], frame: musclesOf(n).filter(id => structures[id].group !== 'Forearm flexors'),
});

/* ---------- ready-made views ---------- */
const view = (key, title, line, turn, tilt, frame, ...content) => ({ key, title, line, turn, tilt, frame, ids: content.flat(), set: true });
const { carpus, metacarpals, forearm } = bones, wrist = [...carpus, ...metacarpals, ...forearm];
export const views = [
  view('carpal', 'Carpal tunnel', 'The median nerve and nine flexor tendons. Hide the transverse carpal ligament to open the tunnel.', 0, -20, [...carpus, 'tcl'],
    wrist, ids('tcl n_median n_rmb n_pcb ub rb fpl'), each('fds fdp')),
  view('guyon', 'Ulnar tunnel (Guyon’s canal)', 'The ulnar nerve and artery between the pisiform and the hook of the hamate, with the three zones of the tunnel in color.', 10, 0, ids(carpus, 'pcl'),
    wrist, ids('sp_ulnar_1 sp_ulnar_2 sp_ulnar_3 n_ulnar n_ulnar_sup n_ulnar_deep n_cpd4 a_ulnar a_dpb a_spa pcl tcl pisohamate pisometacarpal fcu')),
  view('sheath', 'Flexor sheaths and pulleys', 'Annular and cruciate pulleys, the synovial sheaths inside them, and the flexor tendons.', 0, 0, [...each('a1 a5'), ...ids('a1_thumb a2_thumb ub rb')],
    wrist, group('Phalanges', 'Sesamoids', 'Index finger pulleys', 'Long finger pulleys', 'Ring finger pulleys', 'Small finger pulleys', 'Thumb pulleys', 'Vincula'), each('fds fdp syn'), ids('fpl syn_thumb ub rb')),
  view('zones', 'Flexor tendon zones', 'Zones 1 to 5 with the parts of zones 1 and 2, and T1 to T3 in the thumb.', 0, 0, [...each('a1 a5'), ...ids('a1_thumb a2_thumb tcl')],
    wrist, group('Phalanges', 'Sesamoids'), each('fds fdp a2 a4'), ids('fpl'), all.filter(id => structures[id].layer === 'zone')),
  view('spaces', 'Deep spaces of the hand', 'Where infection can collect: thenar, midpalmar, web, dorsal and Parona’s spaces.', 0, 0, [...metacarpals, ...carpus, 'pq'],
    wrist, group('Phalanges', 'Deep spaces of the hand'), ids('pq adp_t adp_o')),
  view('extensor', 'Extensor mechanism', 'Long finger: sagittal bands, hood, central slip, lateral bands and the ligaments between them.', 205, 0, ids('cap_mcp_long cap_dip_long', phalanx('Proximal', 'third'), phalanx('Middle', 'third')),
    ids(metacarpal('Third')), ['Proximal', 'Middle', 'Distal'].map(p => phalanx(p, 'third')), each('edc cslip hood lb rsb usb tri rtrl utrl rorl uorl', ['long']), ids('dio2 dio3 lum2')),
  view('compartments', 'Extensor compartments', 'Six compartments under the extensor retinaculum, with their tendons and sheaths.', 185, 0, [...carpus, ...ids('er c1s c2s c3s c4s c5s c6s')],
    wrist, group('Extensor compartment sheaths'), each('edc'), ids('er ers erd apl epb ecrl ecrb epl ei edm ecu')),
  view('snuffbox', 'Anatomic snuffbox', 'The radial artery between the thumb tendons, over the scaphoid and trapezium.', 250, 0, ids('Scaphoid bone', 'Trapezium bone', 'ar_snuffbox', metacarpal('First')),
    wrist, [phalanx('Proximal', 'first'), phalanx('Distal', 'first')], ids('apl epb epl ecrl ecrb a_radial n_srn n_dd_thumb_r n_dd_thumb_u v_ceph er')),
  view('fingertip', 'Fingertip', 'Long finger: nail, nail bed and matrix, pulp, tendon insertions, and the end of the arteries and nerves.', 215, 15, ids(phalanx('Distal', 'third'), 'nail_plate_long nail_fold_long'),
    [phalanx('Middle', 'third'), phalanx('Distal', 'third')], all.filter(id => /^nail_.*_long$/.test(id)), each('lil septa fdp lb a5 vp_dip rcl_dip racl_dip ucl_dip uacl_dip n_db a_arch', ['long']), ids('n_pd_long_r n_pd_long_u a_pd_long_r a_pd_long_u')),
  view('pip', 'PIP joint', 'Long finger: volar plate, collateral and checkrein ligaments, with the tendons that cross the joint.', 290, 0, ids('vp_pip_long rcl_pip_long checkrein_long a2_long a4_long'),
    [phalanx('Proximal', 'third'), phalanx('Middle', 'third')], each('vp_pip rcl_pip racl_pip ucl_pip uacl_pip checkrein fds fdp hood lb tri rtrl utrl edc cslip a2 a3 a4 c1 c2', ['long'])),
  view('thumb-base', 'Base of the thumb', 'Ligaments of the thumb CMC joint. Turn to the back for the dorsal ones.', 350, 0, ids('aol drl', 'Trapezium bone', 'Trapezoid bone', 'Scaphoid bone'),
    wrist, ids('aol ucl_cmc_thumb drl dcl pol iml apl fcr')),
  view('wrist-ligaments', 'Wrist ligaments', 'Palmar, dorsal and interosseous ligaments. Turn to the back for the dorsal ones.', 0, 0, ids(carpus, 'rsc lrl srl prul'),
    wrist, group('Distal radioulnar joint', 'Palmar wrist ligaments', 'Interosseous carpal ligaments', 'Dorsal wrist ligaments'), ids('sp_poirier')),
  view('scaphoid', 'Scaphoid blood supply', 'Most of the bone is fed from its dorsal ridge, the far end from the palm. Turn to the palm for the second.', 240, 0, ids('Scaphoid bone', 'Trapezium bone', 'Lunate bone'),
    wrist, ids('a_radial a_spb a_scaph_d a_scaph_p a_dca')),
  view('tfcc', 'TFCC and distal radioulnar joint', 'The disc and its ligaments, seen from the fingers with the carpal bones left out.', 180, 50, ids('tfcc prul drul ul ut uc c6s'),
    forearm, ids('tfcc prul drul mh ucl_w ecus ul ut uc ecu c6s dob')),
  view('arches', 'Palmar arches', 'The superficial and deep arches, and the arteries that leave them for the thumb and fingers.', 0, 0, [...metacarpals, ...carpus],
    wrist, group('Phalanges', 'Radial artery and deep arch', 'Ulnar artery and superficial arch'), all.filter(id => /^a_pd_/.test(id))),
  { ...territory('n_median'), title: 'Median nerve and its muscles', set: true },
  { ...territory('n_ulnar'), title: 'Ulnar nerve and its muscles', set: true },
  { ...view('landmarks', 'Surface landmarks', 'Creases, reference lines and points you can feel, on solid skin.', 0, 0, null, all.filter(id => structures[id].layer === 'landmark' && id !== 'wl' || /^nail_(plate|epo|fold|lat|lunula)/.test(id))), skin: 'solid' },
];
