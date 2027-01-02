"""Three CALM colour ideas for look B. Every ramp is set by hand: 0-3 lie in the shade, 4-7 in the sun, and the hue walks with the light.
B4 sun-bleached paint: the low light of the first B; the paint is old: lime, pale terracotta, dusty blue; mauve shade.
B5 dusty noon: a veiled high sun, chalk, olive, warm stone; soft brown shade; the distance sinks into the dust.
B6 bare limestone: cream stone and slate shade; ONE red, and it lies only on the edges one can run on (ramp KEY)."""
NAME={'B4':'Old faded paint','B5':'Dusty noon','B6':'Bare stone, one red'}
LIGHT={'B4':'B1','B5':'B2','B6':'B2'}         # where the shadows fall: B1 low sun on the left, B2 sun above
R8={'B4':{
'MAR':'332f48 524d6c 787391 a6a0b4 dcbe98 f0dab4 faeed4 fffaea',
'LIM':'302b42 4d4660 736a84 9b90a0 c89e70 e2c08c f0d6a8 f9eacb',
'ROS':'3a2c42 5c4860 826a80 aa8e98 c48a74 dca890 ebc2a8 f6dcc6',
'TER':'38283c 5a3f52 805a64 a67a74 b06a50 cc8866 e0a684 f0c8a8',
'RED':'4c324a 62405a 7e4a58 a0666a a04a44 bd6457 d28674 e4ae9a',
'KEY':'38243a 5a354c 7e4a58 a0666a a04a44 bd6457 d28674 e4ae9a',
'BLU':'24304c 3a4a6a 566a8a 7a8ca6 4a6c8c 6a90ac 94b2c2 c2d6d8',
'GLD':'42344a 665058 8c745e b0987a b08a4a d0ac62 e6cc8a f6e8ba',
'WOO':'241f30 3c3242 584855 74626a 7a5a48 9c7a5c bc9c78 d8be98',
'BRO':'1e2c3a 34484e 4e665e 6c8478 6a7450 8e9668 b2b68a d6d8b4',
'OLI':'24303c 384a4c 50645a 6c7e6a 647248 86925c a8b07a cccfa0',
'CLO':'4a4862 726f8a 9c98ac c4bfc8 e4d2b2 f4e6cc fdf5e2 fffdf2',
'GRN':'22343c 36504e 506c60 6e8a76 587a5c 7a9c76 a2bc94 ccdab8',
'GRD':'26223a 3e3854 5a526e 786e86 9a7e74 ba9e7e d6ba90 ecd8b0'},
'B5':{
'MAR':'4a4438 6c6454 928a76 b8ae96 d2c5a6 e6dabc f3ead2 fcf7e8',
'LIM':'463c30 665a46 8a785e ac9a7a c2aa80 d8c298 e8d6ac f5e9c8',
'ROS':'4a3a32 6c5648 907464 b29480 c6997a d8b28c e7c8a4 f3dec2',
'TER':'44302a 68483c 8a604c a87c60 b2704c ca8e66 dcaa82 ecc8a4',
'RED':'3e2624 603a32 825246 a06e5e 984c3a b46854 c88a72 dcb096',
'KEY':'3e2624 603a32 825246 a06e5e 984c3a b46854 c88a72 dcb096',
'BLU':'343e40 4c5c5e 68787a 8a9896 5c7476 7c9494 a0b2ac c6d0c4',
'GLD':'4c4230 6c6046 908060 ae9e7a ac9052 c8ae6c decb90 f0e4b8',
'WOO':'2a241e 423a30 5c5144 766a58 766048 967e62 b49e7e d2be9e',
'BRO':'2a342c 424e40 5c6a54 7c886c 707a52 909a6c b0b88e d2d4b2',
'OLI':'2e3420 464e2e 606a3e 7e8658 727c3a 949c52 b2b872 d2d49c',
'CLO':'5e5a52 827d72 a6a092 c6c0b0 dad2c0 ebe4d4 f6f1e4 fffcf4',
'GRN':'2e3a2c 46543e 627052 82906e 687e4e 889a68 a8b68a c8d0ae',
'GRD':'3c3228 5c4c38 7c6a50 9a886c a89270 c0aa84 d6c49c e8dab4'},
'B6':{
'MAR':'2a303a 454d5a 6b7480 98a0a6 d0c2a6 e8dec6 f5efde fffcf4',
'LIM':'282d36 424852 646b74 8c9298 bca684 d6c5a0 e6d9bc f3ecd8',
'ROS':'2b2e36 464a52 6a6e74 939596 b09a80 cab698 dccbb0 ecdfc8',
'TER':'302f34 4b4a50 726a66 9a8e80 a68a6c c0a582 d4bf9e e8d6ba',
'RED':'262c38 3c4452 586270 7a848e 5c6874 76828c 98a2a8 bec4c4',
'KEY':'3a2026 5a2c30 7c3c3c 9c5650 96402f b4503c cc705a e0a088',
'BLU':'222a38 384454 526072 74828f 50606f 6c7d8b 94a2ac c0cacd',
'GLD':'3c3a3c 5a5650 7c7464 a0967e ac9a72 ccbc92 e4d8b2 f5edd2',
'WOO':'1c2028 31353d 4a4c50 656468 6c6154 8a7c6a a99b86 c9bca6',
'BRO':'202a30 36434a 526066 727f80 6a7672 8b9690 aeb6ac d2d6cc',
'OLI':'232b2f 3a4444 535f5a 6f7a72 6a7254 89916e aaae8a ccccae',
'CLO':'3e4654 626b78 8d959e b8bdc0 dad5c9 ece8dd f8f5ec ffffff',
'GRN':'242f32 3a4a4a 55665f 6f807a 62746a 82938a a6b2a6 ccd2c6',
'GRD':'22262f 383d47 50555e 6c7178 94876e b0a284 c8b896 ded0b2'}}
# air: sky (top to horizon), clouds, mountains (far 0-2, near 3-5), far houses, nearer houses, roofs, far green, far paint, the sun, fire
HAZ={'B4':{
'SKY':'5688a6 6a9ab4 82acbe 9abcc4 b4ccc8 ccd6c4 e0dcbe eedcb2 f6d8a4',
'CLD':'d4bfae ead8be f6ead2 fffaea','HIL':'8f95aa a3a8b6 bcbcbe 7c8298 9296a0 b8aaa2',
'FAR':'8a8498 a39ba6 c0b2ae e0c49c efd8b0 f8e8c8','CIT':'6c6680 8a8294 aa9a9c ccaa84 e6c594 f2d8ae','RUF':'80606a 9c7470 bc8672 d2a088',
'FTR':'4e6260 687c6c 8a9a7a aeb690','HPA':'6f90a8 b8746a','SUN':'fff2d0 fffaf0','FIR':'c04c30 ec8a44 fcc868 fff2bc'},
'B5':{
'SKY':'a2babe b0c3c2 c0ccc2 ced3c0 dad8be e4ddbe ede2c2 f3e6c8 f7ebd0',
'CLD':'e0dcc2 eae3ca f2ebd4 f9f4e2','HIL':'c2c6b8 cecebc dcd7c2 b2b8a4 c0c0ac d2ccb4',
'FAR':'b8b29c c6bea4 d2c8ae dfd2b4 e9dcbe f1e8ce','CIT':'988c74 aea186 c2b492 d0be98 dfcfaa ebdfbc','RUF':'a08672 b0947c c2a48a d0b69c',
'FTR':'8c947a 9ea488 b0b498 c2c4aa','HPA':'9aaaa6 bca090','SUN':'fcf3d4 fffcf0','FIR':'bc5434 e48c48 f8c870 fff0be'},
'B6':{
'SKY':'86a2b6 97b0c0 a9bdc8 bccacd ced5d0 dddccc e8e2cc f0e6cc f5e8ca',
'CLD':'c8cdce dcdcd6 ece9de faf7ee','HIL':'a3afba b1bbc2 c4c9ca 93a0ad a3adb5 bcbfbe',
'FAR':'949ca6 abb1b6 c4c4c0 dcd0b8 ebe0c8 f6eedc','CIT':'747e8a 919aa2 adb0b0 c8b99c dcceb0 ebe0c8','RUF':'8e8682 a5988a bca98e d0c0a4',
'FTR':'66716e 7e8880 98a094 b2b8aa','HPA':'8797a6 a9a096','SUN':'fffaf0 ffffff','FIR':'c04c30 ec8a44 fcc868 fff2bc'}}

# ==================== round 4: B4 stays as it is, a FEW things get strong clean colour ====================
# Three accents, each with one job. They have full colour in the shade as well (0-3), so that they glow there.
#  VER vermilion   : cloth and flags. Where you see it there is an awning that throws you up, or the road goes on.
#  SAF saffron     : what is worth something or burns: coins, fruit, lamps, fire.
#  ULT ultramarine : the quiet third. Small, and never behind the hero (blue cape) or the fire pot man (blue robe).
#  EMB ember       : only the light of the kiln on its own bricks.
ACC={
'VER':'5c1634 8c2038 b42e36 d04638 c02c24 e0482a f46a3a ffa474',
'SAF':'5e3030 8e4e2c ba742e dc9c40 c87a18 e8a020 fcc63a ffe88c',
'ULT':'1c1e50 283076 384a9c 5068b8 2448a0 3066c4 5490de 9cc6f2',
'EMB':'5a2230 862e2c b0462e d06636 d45c28 ee8236 fcae58 ffdc94'}
NAME.update({'V1':'A few bright things','V2':'Bright things and painted bands'})
FIRE='d43c1c fc8a24 ffd046 fff8cc'                     # the flames, stronger than in B4
for v in('V1','V2'): LIGHT[v]='B1'; R8[v]=dict(R8['B4']); HAZ[v]=dict(HAZ['B4'],FIR=FIRE)
for v in('B4','V1','V2'): R8[v]=dict(R8[v],**ACC)       # B4 has them too, but uses none
# role of a thing -> ramp. What is not named here keeps its faded B4 colour.
THINGS={'awn_bazaar':'VER','awn_terrace':'ULT','awn_shop1':'SAF','awn_shop2':'VER',
 'fruit1':'VER','fruit2':'SAF','hang1':'SAF','hang2':'VER','coin':'SAF','bowl':'SAF',
 'roofcloth':'SAF','wash_r':'VER','wash_b':'ULT','wash_y':'SAF','flower':'VER','flag':'VER',
 'vat_r':'VER','vat_b':'ULT','vat_y':'SAF','glow':'EMB'}
PAINT={'fr_field':'VER','fr_tri':'ULT','fr_sign':'SAF','cap_r':'VER','cap_b':'ULT','cap_g':'SAF','shutter':'ULT','crest':'VER','shield':'ULT',
 'jar_r':'VER','jar_y':'SAF','post_r':'VER','post_b':'ULT','post_g':'SAF','leaf':'VER','plinth':'ULT'}
ROLE={'V1':THINGS,'V2':dict(THINGS,**PAINT)}
