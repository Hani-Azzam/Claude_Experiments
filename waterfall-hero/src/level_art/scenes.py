"""The six pictures: where everything stands. `at` = x of the left side in the river level (far layers, colours and moon are taken there)."""
from mock import *
def feet(s,x0,x1,y):
    for i,x in enumerate(range(x0,x1,96)): s.G('foot_'+'abcd'[(i*3+1)%4],x,y)
def plat(s,x,y,kind='slab48'):
    w=18 if kind.startswith('slab48') else 10; s.T('post',x-w,y-13); s.T('post',x+w,y-13); s.T(kind,x,y-31)
def topof(n,dx):                                      # first painted row of a piece in the column dx from its anchor
    q=SP[n]; c=np.flatnonzero(q['frames'][0][:,q['ax']+dx]!=255); return int(c[0])-q['ay']
def lantern(s,x,y): s.T('lantern_on',x,y); s.lights.append((x,y-20,44,'hot',.55))
def z1():
    s=Scene(660,0,0,3); wl=239
    s.F('op_massif',150,wl); s.F('op_cliff',98,wl); s.F('op_trunk',3,262)
    for dx,c in ((-37,'a'),(-26,'a'),(23,'a'),(34,'b'),(46,'a'),(57,'e'),(66,'b')): s.trees.append(('bgpine_'+c,98+dx,wl+topof('op_cliff',dx)+5))
    for dx,dy,h in SP['op_massif']['pines'][2:]: s.trees.append(('bgpine_'+('a' if h<30 else 'b' if h<37 else 'e' if h<42 else 'c'),150+dx,wl+dy+2))
    s.pools=[(0,660,wl)]; s.falls=[(76,121,wl-98,wl,'op_fall','op_foot')]
    s.ground(170,262,236,'gacb',False,False,282); s.ground(262,330,218,'hg',True,True,280); s.ground(330,424,234,'gic',False,False,284); s.ground(424,548,204,'jgd',True,True,282); s.ground(548,660,226,'bhf',False,False,284)
    feet(s,160,660,283); s.G('op_bank_l',57,wl); s.G('op_bank_r',127,wl); s.N('op_stones',74,wl+13); s.N('op_glitter',54,wl); s.N('op_gold',144,wl)
    s.F('cloudpine',496,205); s.G('bough_c',451,176); s.G('bough_a',436,152)
    lantern(s,146,236)
    s.T('reed_a',166,238,4); s.T('reed_b',171,239,5); s.T('reed_c',60,246,4); s.T('reed_a',8,240,3)
    for n,x,y in (('boulder_c',214,237),('boulder_a',352,235),('boulder_b',572,227),('boulder_d',636,227)): s.T(n,x,y)
    for n,x,y in (('rock12_a',194,233),('rock20_a',238,228),('jar_tall',284,209),('jar_round',300,212),('rock34_a',384,222),('jar_small',470,199)): s.T(n,x,y)
    plat(s,604,226)
    s.deco_(180,258,236,5); s.deco_(268,326,218,6); s.deco_(334,420,234,7); s.deco_(430,544,204,8); s.deco_(552,656,226,9)
    s.M('hero_idle',36,233); s.M('skel_s_walk_l',312,218,2); s.M('skel_s_pile_l',396,234); s.M('skel_s_idle_l',528,204)
    s.T('moth',138,206,0); s.T('moth',152,200,1); s.T('bird_sit',438,147,0)
    return s,dict(side=(0,82),up=0,side2=(238,74),ref=(0,82),refup=0)
def z2():
    s=Scene(660,880,2,4); wl=252; s.look=1000
    for i,x in enumerate(range(0,660,96)): s.F('farbank_'+'abc'[i%3],x,wl+1)
    s.F('arch_far_a',394,wl+1); s.F('far_isle',590,wl+1); s.F('basalt_b',136,wl+1)
    s.F('willow',250,237)
    s.pools=[(0,660,wl)]
    s.ground(0,84,234,'agh',False,True,288); s.ground(188,322,236,'ijg',True,True,290); feet(s,0,80,289); feet(s,186,310,290)
    s.G('pier_old_a',110,234); s.G('pier_old_b',162,234); s.N('foot_b',84,284); s.N('foot_c',140,286)
    s.G('bough_a',201,161); s.G('bough_b',274,191)
    # the rope bridge between the old piers
    s.rope=[(322,234),(440,234)]; bridge(s,322,446,235,12); s.G('pier_old_a',468,234); s.N('foot_a',430,288)
    s.G('rstone_a',536,244); s.G('rstone_c',590,246); s.ground(624,660,236,'ab',True,False,290)
    for n,x,y in (('pads_a',356,266),('pads_c',508,272),('pads_b',580,280),('pads_a',20,304),('pads_c',380,296)): s.N(n,x,y)
    lantern(s,206,236); plat(s,54,234,'slab28'); s.T('rock20_b',222,228); s.T('jar_round',300,230); s.T('log',594,256,0)
    s.deco_(4,80,234,5); s.deco_(192,318,236,6); s.T('reed_b',90,250,4); s.T('reed_a',184,250,4); s.T('reed_c',326,252,5); s.T('reed_b',330,254,4); s.T('reed_a',508,254,4)
    s.M('hero_swing1',282,236,1); s.M('skel_s_wind_l',322+38,241,2); s.M('skel_s_walk_l',414,241,1); s.M('skel_b_draw_l',470,234,3)
    return s,dict(side=(70,96),up=190,side2=(238,96),ref=(880,82),refup=1060)
def bridge(s,x0,x1,y,sag):
    f=lambda x:y+sag*4*((x-x0)/(x1-x0))*(1-(x-x0)/(x1-x0)); n=int((x1-x0)/10.2)
    s.T('bpost',x0-1,y); s.T('bpost',x1+1,y)
    for i in range(n+1): x=x0+5+i*(x1-x0-10)/n; d=f(x+3)-f(x-3); s.T('bplank_'+'abc'[i%3],x,f(x)+1,1 if d>1.8 else 15 if d<-1.8 else 0)
    for k,dy in (('hand',25),):
        for i in range(0,int((x1-x0)/6)): x=x0+i*6; t=math.degrees(math.atan2(f(x+6)-f(x),6)); s.T('rope',x,f(x)*.8+y*.2-dy,0 if abs(t)<7 else 1 if t>0 else 0)
    for i in range(1,n,2): x=x0+5+i*(x1-x0-10)/n; [s.T('rope',x,yy,8) for yy in range(int(f(x)*.8+y*.2-25),int(f(x))-4,6)]
def z3():
    s=Scene(660,1700,4,6); s.look=1900; g=250
    s.cave(0,660,60); s.F('hall_a',300,g+2); s.F('hall_c',520,g+2); s.F('column_b',150,g+2); s.F('column_a',442,g+2); s.F('column_c',610,g+2)
    s.F('skyhole',76,22); s.F('beam_a',84,58); s.F('heart_far',560,g+4)
    s.F('ripples_a',180,g-4); s.F('ripples_b',450,g-2); s.roof(0,660,66,'abdacbda'); s.ground(0,660,g,'bhgdac',False,False); s.fg=False
    for n,x,y in (('geode_a',70,300),('geode_b',248,288),('geode_c',388,304),('strata_a',180,300),('strata_c',470,302),('geode_b',590,292)): s.G(n,x,y)
    s.falls=[(204,224,70,g,'cavefall','gf_spray')]; s.T('pool_stone_a',190,g+3); s.T('pool_stone_c',240,g+3)
    for x,n in ((300,'crystal_hang'),(336,'crystal_hang'),(470,'crystal_hang')): s.T(n,x,67,0); s.lights.append((x,90,40,'cold',.55))
    for x,n in ((404,'crystal_great'),(452,'crystal_floor'),(640,'crystal_floor2'),(24,'crystal_floor2')): s.T(n,x,g+1,0); s.lights.append((x,g-16,62 if 'great' in n else 42,'cold',.6))
    lantern(s,112,g); s.T('rock20_c',164,g-8); plat(s,548,g); s.T('wall_crack1',626,g)
    s.deco_(8,640,g,8,.55,('smallshroom','pebbles','grass','pebbles'))
    s.M('hero_run',204+44,g,2); s.M('skel_s_rise_l',310,g,4); s.M('skel_s_idle_l',346,g); s.M('skel_s_pile_l',372,g); s.M('skel_b_draw_l',548,g-36,3)
    s.N('near_tooth_a',190,0); s.N('near_tooth_b',500,0)
    return s,dict(side=(62,104),up=232,side2=(238,104),ref=(1690,96),refup=1900)
def z4():
    s=Scene(660,2460,7,7); g=250; s.look=2700
    for n,x in (('a',30),('b',88),('c',196),('d',236),('a',262),('b',416),('c',438),('d',482),('a',560),('b',600)): s.F('midtrunk_'+n,x,g+16)
    for n,x in (('a',110),('b',250),('a',380),('b',500)): s.F('haze_'+n,x,24)
    for i,x in enumerate(range(0,660,96)): s.F('canopy_back_'+'ab'[i%2],x-20,0); s.F('under_'+'ab'[i%2],x,g+1)
    s.F('giant_a',62,g+1); s.F('giant_hollow',330,g+1); s.F('giant_b',528,g+1); s.F('giant_c',640,g+1)
    for i,x in enumerate(range(-40,660,92)): s.F('canopy_'+'abc'[i%3],x,0)
    for n,x,y in (('sidebough_l_a',46,96),('sidebough_r_a',82,118),('sidebough_r_b',380,86),('sidebough_l_b',282,70),('sidebough_l_a',510,92),('sidebough_r_b',548,120)): s.F(n,x,y)
    for n,x,y in (('rung_r_a',81,206),('rung_r_b',80,166),('rung_l_a',510,204),('rung_l_b',509,160)): s.G(n,x,y)
    s.ground(0,660,g,'ijahcb',False,False)
    # hunters' platforms: posts, beam, hanging floor
    for x in (180,464): s.T('hang_beam_post',x-32,g); s.T('hang_beam_post',x+32,g); s.T('hang_beam',x,g-92); hang(s,x-18,g-81,g-50); hang(s,x+18,g-81,g-50); s.T('raft44',x,g-46)
    s.T('pine',238,g+1,4); s.T('log',414,g-4); s.T('stump',592,g+1); s.T('log',438,g-4)
    lantern(s,120,g); s.deco_(6,656,g,8,1.,('grass','fern','grass','smallshroom','flower'))
    s.M('hero_swing2',222,g,1); s.M('skel_b_draw_l',180,g-49,2); s.M('skel_s_idle_l',282,g); s.M('skel_s_walk_l',312,g,3); s.M('skel_b_idle_l',468,g-49); s.M('skel_s_idle_l',390,g)
    s.T('owl',560,110,0) if 'owl' in SP else None; s.N('near_bough_a',130,0); s.N('near_bough_b',470,0)
    return s,dict(side=(66,104),up=130,side2=(238,104),ref=(2460,110),refup=2700)
def hang(s,x,y0,y1):
    for y in range(y0,y1,6): s.T('rope',x,y,8)
def z5():
    s=Scene(660,3330,9,8); g=236; s.look=3500; c=86
    for i,x in enumerate(range(0,660,192)): s.F('gf_far_'+'ab'[i%2],x,232)
    for x in range(64,660,96):
        for y in (c+4,c+132): s.F('wet_'+'ab'[(x//96+y//100)%2],x,y,72,606)
    for n,x,y in (('gf_rib_b',78,c+6),('gf_rib_a',186,c-4),('gf_rib_b',284,c),('gf_rib_c',386,c-8),('gf_rib_a',482,c),('gf_rib_b',594,c+10)): s.F(n,x,y)
    for x,y,k in ((76,c+5,'a'),(182,c-4,'b'),(191,c-3,'a'),(284,c,'a'),(380,c-7,'b'),(392,c-7,'e'),(482,c,'a')): s.trees.append(('bgpine_'+k,x,y))
    for a,x in (('gf_sheet_b',86),('gf_sheet_a',196),('gf_sheet_c',300),('gf_sheet_b',402),('gf_sheet_a',492)): w_={'a':104,'b':88,'c':72}[a[-1]]; y0=c-6+(x//100)%3*2; (s.F(a+'~dim',x,y0,0,9999,g+6 if x<290 else g+18) if x in(196,300,402) else s.falls.append((x,x+w_,y0,g+6 if x<290 else 300,a,None)))
    s.cliff(-20,80,112,300,'bea'); s.F('shrine_arch',606,205)
    s.ground(0,150,g,'nmg',False,True); [s.G('ground_deep_'+q,x,g+22,150,262) for q,x in (('b',150),('c',246))]; [s.G('pool_bed_'+q,x,g+22,150,262) for q,x in (('a',150),('b',246))]; s.ground(262,372,g,'gnm',True,True); s.ground(470,660,204,'hng',True,False)
    s.G('gf_shelf_b',422,g-4)
    s.G('gf_ledge_a',318,146); s.G('gf_ledge_b',236,166); s.G('gf_ledge_c',536,140)
    s.pools=[(150,262,g+6),(372,470,g+18)]; s.falls.append((446,476,c+2,g+18,'gf_torrent','gf_spray'))
    for x in (110,206,330): s.N('gf_spray',x,g+4)
    s.N('gf_mist_a',150,322); s.N('gf_mist_b',342,322)
    for x,y in ((198,g+22),(234,g+22)): s.T('post',x,y-13)
    s.T('slab48',216,g-9); s.T('slab48',218,g-19); s.T('post',206,g-37); s.T('post',230,g-37); s.T('slab28',218,g-55)
    s.T('rock34_a',566,188); s.T('rock34_b',604,188); s.T('rock20_a',522,196); lantern(s,24,g)
    s.F('cloudpine_s',484,c+4); s.deco_(4,140,g,5,.7,('grass','pebbles','fern')); s.deco_(270,366,g,6,.7,('grass','pebbles')); s.deco_(476,650,204,7)
    s.M('hero_run',86,g,5); s.M('skel_b_draw_l',218,g-60,3); s.M('skel_s_idle_l',282,g); s.M('skel_s_walk_l',316,g,2); s.M('skel_s_wind_l',346,g,1); s.M('skel_b_idle_l',424,g-4)
    s.fg=False
    return s,dict(side=(0,82),up=150,side2=(238,70),ref=(3330,84),refup=3430)
def z6():
    s=Scene(660,4150,11,9); hz=212; g=248; s.look=4500
    for i,x in enumerate(range(0,660,192)): s.F('lake_'+'ab'[i%2],x,hz)
    s.F('headland_l',0,hz); s.F('headland_r',659,hz); s.F('lakeisle_b',248,hz); s.F('lakeisle_c',350,hz+1); s.F('lakeisle_a',318,hz)
    s.lake=hz
    for n,x in (('menhir_a',60),('menhir_b',96),('menhir_c',138),('menhir_e',172),('menhir_d',338),('menhir_c',372)): s.F(n,x,g+1)
    s.F('shrine_wall_b',492,g+1); s.F('shrine_wall_a',392,g+1); s.F('blossom',590,g+1)
    s.ground(0,210,g,'kcgl',False,True,300); s.ground(210,290,g+16,'hg',False,False,300); s.ground(290,660,g,'klkl',True,False,300)
    s.pools=[(0,660,276)]; feet(s,0,660,299)
    s.G('dais',498,g); s.T('gate_open',498,g-24+2); 
    lantern(s,28,g); lantern(s,414,g); plat(s,226+22,g+16,'slab28'); s.T('rock20_a',190,g-8); s.T('rock34_a',320,g-16); s.T('jar_tall',112,g-9); s.T('jar_round',126,g-7)
    for q,x in zip('abcab',(560,596,620,440,350)): s.N('petals_'+q,x,g)
    s.deco_(6,206,g,5,.7,('grass','flower','pebbles')); s.deco_(292,404,g,6,.5,('grass','flower')); s.deco_(590,656,g,7); s.T('reed_a',214,g+15,4); s.T('reed_b',284,g+15,4)
    for n,x,y in (('pads_a',60,308),('pads_c',250,304),('pads_b',330,312)): s.N(n,x,y)
    s.M('hero_swing3',152,g,1); s.M('skel_s_hurt_l',196,g,0); s.M('skel_s_walk_l',250,g+16,2); s.M('skel_s_idle',96,g); s.M('skel_b_draw_l',342,g,3); s.M('skel_s_idle_l',380,g)
    return s,dict(side=(40,104),up=345,side2=(238,104),ref=(4150,104),refup=4600)
def main(which):
    loadall(); ref=np.array(Image.open(os.path.join(HERE,'../../../moonlit-river/level-map.png')).convert('RGB')); out={}
    for k in range(1,7):
        s,v=globals()[f'z{k}'](); s.N_=None; out[f'zone{k}']=dict(at=s.at,far=s.far,terrain=s.ter,deco=s.deco,near=s.near,trees=s.trees,pools=s.pools,falls=s.falls,things=s.things,figures=s.figs)
        if k not in which: continue
        x,y=v['side']; a=s.shot(x,422,195,y); x2,y2=v['side2']; b=s.shot(x2,422,195,y2); u=s.shot(v['up'],195,320,0,tall=102); rx,ry_=v['ref']; r1=ref[ry_:ry_+195,rx:rx+422]; r2=ref[:,v['refup']:v['refup']+195]; r2=np.vstack([r2,np.zeros((102,195,3),np.uint8)])
        G=6; col=np.vstack([a,np.zeros((G,422,3),np.uint8),b]); col=np.vstack([col,np.zeros((422-col.shape[0],422,3),np.uint8)]) if col.shape[0]<422 else col[:422]
        ra=np.vstack([r1,np.full((422-195,422,3),12,np.uint8)]); pic=np.hstack([col,np.zeros((422,G,3),np.uint8),u,np.full((422,G*2,3),70,np.uint8),ra,np.zeros((422,G,3),np.uint8),r2]); Image.fromarray(pic).resize((pic.shape[1]*2,pic.shape[0]*2),0).save(OUT+f'mock-zone{k}.png'); print('zone',k,pic.shape)
    json.dump(dict(note='the pieces of each mock-up with their places: [name, x, y, x0, x1, y1] for far and terrain; x runs from 0 in each picture, its height is the world height',**out),open(OUT+'scenes.json','w'),separators=(',',':'),default=lambda o:int(o) if isinstance(o,np.integer) else float(o))
if __name__=='__main__': main([int(c) for c in (sys.argv[1] if len(sys.argv)>1 else '123456')])
