"""BodyParts3D file for each Z-Anatomy object the build uses."""

ORD = ['first', 'second', 'third', 'fourth', 'fifth']
BONES = {
    'Radius.r': 'FMA23464',
    'Ulna.r': 'FMA23467',
    'Trapezoid bone.r': 'FMA23725',
    'Scaphoid bone.r': 'FMA24435',
    'Lunate bone.r': 'FMA24437',
    'Triquetrum bone.r': 'FMA24439',
    'Pisiform bone.r': 'FMA24441',
    'Trapezium bone.r': 'FMA24443',
    'Capitate bone.r': 'FMA24446',
    'Hamate bone.r': 'FMA24448',
}
for i, f in enumerate(ORD):
    BONES[f'Proximal phalanx of {f} finger of hand.r'] = f'FMA{24450+i}'
    BONES[f'Distal phalanx of {f} finger of hand.r'] = f'FMA{24459+i}'
    BONES[f'{f.title()} metacarpal bone.r'] = f'FMA{24464+2*i}'
    if i:
        BONES[f'Middle phalanx of {f} finger of hand.r'] = f'FMA{24454+i}'
MUS = {
    'Humeral head of extensor carpi ulnaris.r': 'BP45',
    'Ulnar head of extensor carpi ulnaris.r': 'BP47',
    'Interosseous membrane of forearm.r': 'FMA23707',
    'Abductor pollicis brevis.r': 'FMA37386',
    'Opponens pollicis muscle.r': 'FMA37390',
    'Abductor digiti minimi of hand.r': 'FMA37396',
    'Flexor digiti minimi of hand.r': 'FMA37398',
    'Opponens digiti minimi muscle of hand.r': 'FMA37400',
    'Pronator quadratus.r': 'FMA38454',
    'Flexor carpi radialis.r': 'FMA38460',
    'Palmaris longus muscle.r': 'FMA38463',
    'Flexor digitorum profundus.r': 'FMA38479',
    'Flexor pollicis longus.r': 'FMA38482',
    'Brachioradialis muscle.r': 'FMA38486',
    'Extensor carpi radialis longus.r': 'FMA38495',
    'Extensor carpi radialis brevis.r': 'FMA38498',
    'Extensor digitorum.r': 'FMA38501',
    'Extensor digiti minimi.r': 'FMA38504',
    'Abductor pollicis longus.r': 'FMA38516',
    'Extensor pollicis brevis.r': 'FMA38519',
    'Extensor pollicis longus.r': 'FMA38522',
    'Extensor indicis.r': 'FMA38525',
    'Humeral head of flexor carpi ulnaris.r': 'FMA38617',
    'Ulnar head of flexor carpi ulnaris.r': 'FMA38619',
    'Humero-ulnar head of flexor digitorum superficialis.r': 'FMA38638',
    'Radial head of flexor digitorum superficialis.r': 'FMA38640',
    'Flexor retinaculum of wrist.r': 'FMA40120',
    'Lumbrical muscles of hand.r': 'FMA42398',
    'Palmar interossei muscles.r': 'FMA42402',
    'Dorsal interossei muscles of hand.r': 'FMA42404',
    'Deep head of flexor pollicis brevis.r': 'FMA46110',
    'Oblique head of adductor pollicis.r': 'FMA46121',
    'Transverse head of adductor pollicis.r': 'FMA46123',
    'Superficial head of flexor pollicis brevis.r': 'FMA65198',
}
