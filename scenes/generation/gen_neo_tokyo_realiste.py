#!/usr/bin/env python3
"""Neo-Tokyo 1984 : L'Avenue des Miroirs  (version réaliste)
Usage : python3 scenes/generation/gen_neo_tokyo_realiste.py > scenes/generation/neo_tokyo_realiste.scene
Unités = mètres. Axe -Z = vers l'horizon. NB : le moteur applique un gamma ~2.2,
les couleurs ci-dessous sont donc des valeurs LINEAIRES (0.05 paraît déjà gris sombre).*

ENTIEREMENT GENERE PAR IA (CLAUDE et Gemini)
Ceci n'est pas notre travail, mais celui de l'IA.

"""
import math, random, sys
random.seed(1984)

mats, body, lights = {}, [], []
S = {"tri": 0, "sph": 0}
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]

def M(name, rgb, amb, dif, spe, shi, ref):
    mats[name] = "material %s %.4f %.4f %.4f %.3f %.3f %.3f %g %.3f" % (name, *rgb, amb, dif, spe, shi, ref)
def E(name, rgb, k=1.0):                      # matériau émissif
    M(name, tuple(c*k for c in rgb), 1.0, 0.0, 0.0, 1, 0.0)

def tri(a,b,c,mat,n):
    """triangle dont la normale pointe du côté de n"""
    if dot(cross(sub(b,a),sub(c,a)), n) < 0: b,c = c,b
    body.append("triangle %.3f %.3f %.3f  %.3f %.3f %.3f  %.3f %.3f %.3f %s" % (*a,*b,*c,mat)); S["tri"]+=1
def quad(a,b,c,d,mat,n): tri(a,b,c,mat,n); tri(a,c,d,mat,n)
def sph(c,r,mat): body.append("sphere %.3f %.3f %.3f %.3f %s" % (*c,r,mat)); S["sph"]+=1
def light(p,rgb,k): lights.append("light %.2f %.2f %.2f %.3f %.3f %.3f %.2f" % (*p,*rgb,k))

def box(x0,x1,y0,y1,z0,z1,mat,skip=("bas",)):
    F = {"+z":((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),(0,0,1)),
         "-z":((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(0,0,-1)),
         "+x":((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(1,0,0)),
         "-x":((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),(-1,0,0)),
         "haut":((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),(0,1,0)),
         "bas":((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(0,-1,0))}
    for k,f in F.items():
        if k in skip: continue
        quad(*f[:4],mat,f[4])
def flat(pts,y,mat):                           # polygone horizontal (convexe) vers le haut
    c = (sum(p[0] for p in pts)/len(pts), y, sum(p[1] for p in pts)/len(pts))
    for i in range(len(pts)):
        a,b = pts[i], pts[(i+1)%len(pts)]
        tri(c,(a[0],y,a[1]),(b[0],y,b[1]),mat,(0,1,0))
def stroke_z(p1,p2,z,t,mat):                   # trait dans un plan z=cste, tourné vers +z
    dx,dy = p2[0]-p1[0], p2[1]-p1[1]; L = math.hypot(dx,dy); dx/=L; dy/=L
    a = (p1[0]-dx*t/2, p1[1]-dy*t/2); b = (p2[0]+dx*t/2, p2[1]+dy*t/2); nx,ny = -dy*t/2, dx*t/2
    quad((a[0]+nx,a[1]+ny,z),(b[0]+nx,b[1]+ny,z),(b[0]-nx,b[1]-ny,z),(a[0]-nx,a[1]-ny,z),mat,(0,0,1))

# ============================================================ MATÉRIAUX (linéaires)
M("asphalte", (0.060,0.060,0.068), 0.14, 0.85, 0.40, 50, 0.13)       # bitume mouillé
M("trottoir", (0.16,0.15,0.15),    0.10, 0.80, 0.15, 12, 0.06)
M("bordure",  (0.22,0.21,0.20),    0.10, 0.80, 0.05, 8, 0.0)
M("peint_blanc", (0.85,0.85,0.85), 0.35, 0.80, 0.15, 20, 0.05)
M("peint_jaune", (0.85,0.55,0.04), 0.35, 0.80, 0.15, 20, 0.05)
M("flaque",   (0.012,0.014,0.022), 0.02, 0.10, 1.00, 300, 0.78)
M("fonte",    (0.05,0.05,0.055),   0.10, 0.50, 0.50, 40, 0.20)
M("beton",    (0.17,0.17,0.18),    0.10, 0.80, 0.10, 10, 0.0)
M("brique",   (0.20,0.085,0.055),  0.10, 0.80, 0.08, 10, 0.0)
M("pierre",   (0.10,0.10,0.115),   0.10, 0.80, 0.12, 14, 0.0)
M("creme",    (0.28,0.25,0.20),    0.10, 0.80, 0.10, 10, 0.0)
M("verre_miroir", (0.05,0.075,0.10), 0.05, 0.30, 1.00, 200, 0.55)    # tours en verre miroir
M("vitre",    (0.006,0.010,0.020), 0.20, 0.15, 1.00, 160, 0.40)      # vitres sombres
M("toit",     (0.05,0.05,0.055),   0.10, 0.70, 0.10, 10, 0.0)
M("mat_noir", (0.015,0.015,0.018), 0.10, 0.50, 0.50, 40, 0.10)
M("chrome",   (0.95,0.95,1.00),    0.02, 0.05, 1.00, 300, 0.92)
M("feuille",  (0.020,0.060,0.025), 0.15, 0.80, 0.08, 10, 0.0)
M("pneu",     (0.008,0.008,0.008), 0.10, 0.50, 0.10, 5, 0.0)
M("peau",     (0.20,0.10,0.07),    0.10, 0.80, 0.05, 8, 0.0)
for nm,c in [("c_blanc",(0.60,0.60,0.62)),("c_noir",(0.015,0.015,0.02)),("c_rouge",(0.40,0.02,0.02)),
             ("c_bleu",(0.03,0.07,0.28)),("c_argent",(0.35,0.36,0.40)),("c_jaune",(0.55,0.38,0.02))]:
    M(nm, c, 0.10, 0.70, 0.9, 120, 0.22)                              # carrosserie vernie
for nm,c in [("u_rouge",(0.5,0.02,0.03)),("u_bleu",(0.03,0.10,0.5)),("u_vert",(0.02,0.35,0.12)),
             ("u_jaune",(0.6,0.45,0.02)),("u_noir",(0.02,0.02,0.025)),("u_rose",(0.6,0.12,0.30)),
             ("u_trans",(0.5,0.55,0.6))]:
    M(nm, c, 0.12, 0.8, 0.3, 30, 0.0)
M("v_noir",(0.02,0.02,0.025),0.1,0.7,0.1,10,0)
M("v_gris",(0.12,0.13,0.16),0.1,0.7,0.1,10,0)
M("v_beige",(0.30,0.25,0.18),0.1,0.7,0.1,10,0)
E("lampe",    (1.0,0.72,0.35))
E("phare",    (1.0,0.95,0.80))
E("feu_ar",   (1.0,0.03,0.02))
E("feu_rouge",(1.0,0.05,0.03)); E("feu_vert",(0.1,1.0,0.35)); E("feu_off",(0.02,0.02,0.02))
E("balise",   (1.0,0.05,0.03))
# fenêtres allumées (émissif, plusieurs intensités/teintes)
E("w_chaud1",(1.0,0.70,0.30),0.85); E("w_chaud2",(0.95,0.60,0.25),0.45); E("w_chaud3",(1.0,0.78,0.45),1.0)
E("w_froid1",(0.60,0.72,0.95),0.45); E("w_froid2",(0.45,0.55,0.80),0.28)
E("w_tv",(0.20,0.35,1.0),0.7); E("w_vert",(0.2,0.9,0.4),0.5)
# boutiques / néons
E("shop_chaud",(1.0,0.66,0.30),0.55); E("shop_froid",(0.75,0.85,1.0),0.40); E("shop_rose",(1.0,0.35,0.6),0.40)
for nm,c in [("n_rose",(1.0,0.08,0.50)),("n_cyan",(0.0,0.95,1.0)),("n_vert",(0.1,1.0,0.3)),
             ("n_orange",(1.0,0.35,0.02)),("n_blanc",(1.0,0.95,0.85)),("n_violet",(0.55,0.15,1.0)),("n_jaune",(1.0,0.85,0.1))]:
    E(nm,c); E("s"+nm,c,0.55)
M("panneau",(0.015,0.012,0.025),0.10,0.40,0.5,30,0.0)
E("lune_ciel",(1,1,1))

# ============================================================ SOL, TROTTOIRS, MARQUAGES
body.append("plane 0 0 0 0 1 0 asphalte")
ROAD, CURB_IN, CURB_OUT = 7.5, 7.5, 11.0
for sd in (-1,1):
    box(min(sd*CURB_IN,sd*CURB_OUT),max(sd*CURB_IN,sd*CURB_OUT),0,0.15,-330,16,"trottoir")
    # liseré de bordure (face verticale visible vers la route)
    xb = sd*CURB_IN
    quad((xb,0,16),(xb,0,-330),(xb,0.15,-330),(xb,0.15,16),"bordure",(-sd,0,0))
Y = 0.006
def paint(x0,x1,z0,z1,mat,y=Y): quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,(0,1,0))
for sd in (-1,1): paint(sd*7.1,sd*7.25,16,-330,"peint_blanc")                  # lignes de rive
paint(-0.22,-0.10,16,-330,"peint_jaune"); paint(0.10,0.22,16,-330,"peint_jaune")  # double ligne continue
XS = (-62.0,-80.0)                                                             # carrefour : z entre -62 et -80
for sd in (-1,1):                                                              # pointillés de voies
    z = 14.0
    while z > -210:
        z0, z1 = z, z-3.0
        if not (z1 < XS[0]+3 and z0 > XS[1]-3): paint(sd*3.70,sd*3.84,z0,z1,"peint_blanc")
        z -= 9.0
for zc in (-57.0, -85.0):                                                      # passages piétons
    x = -6.8
    while x < 6.9:
        paint(x,x+0.55,zc,zc-3.2,"peint_blanc"); x += 1.1
paint(-7.0,-0.3,-54.5,-54.9,"peint_blanc"); paint(0.3,7.0,-88.6,-89.0,"peint_blanc")  # lignes d'arrêt
for (x,z) in [(-1.9,-26.0),(3.7,-47.0),(-3.7,-100.0),(1.9,-135.0)]:             # plaques d'égout
    flat([(x+0.55*math.cos(a*math.pi/4+0.39), z+0.55*math.sin(a*math.pi/4+0.39)) for a in range(8)], 0.010, "fonte")
for _ in range(16):                                                            # flaques
    cx, cz = random.uniform(-6.5,6.5), random.uniform(10,-190)
    r = random.uniform(0.4,1.0); sx = random.uniform(0.8,1.5)
    flat([(cx+r*sx*math.cos(a*math.pi/3), cz+r*math.sin(a*math.pi/3)*1.3) for a in range(6)], 0.012, "flaque")

# ============================================================ FAÇADES ET IMMEUBLES
FLOOR = 3.5; GROUND = 4.5
WCOL = [("w_chaud1",5),("w_chaud2",3),("w_chaud3",3),("w_froid1",3),("w_froid2",2),("w_tv",0.5),("w_vert",0.3)]
def wmat():
    return random.choices([w for w,_ in WCOL],[p for _,p in WCOL])[0]
SHOPSIGN = ["n_rose","n_cyan","n_vert","n_orange","n_blanc","n_violet","n_jaune"]

def facade_street(sd, xw, z0, z1, f0, f1, lit, glass=True):
    """façade côté rue (normale = -sd en x). étages f0..f1-1, 1 ruban vitré + vitres éclairées"""
    xg = xw - sd*0.03; xl = xw - sd*0.06; n = (-sd,0,0)
    for f in range(f0, f1):
        y = GROUND + (f-1)*FLOOR + 0.8
        if glass:
            quad((xg,y,z0+0.7),(xg,y,z1-0.7),(xg,y+1.8,z1-0.7),(xg,y+1.8,z0+0.7),"vitre",n)
        z = z1-0.7
        while z-2.4 > z0+0.6:
            if random.random() < lit:
                m = wmat(); a,b = z-0.5, z-1.9
                quad((xl,y+0.05,a),(xl,y+0.05,b),(xl,y+1.75,b),(xl,y+1.75,a),m,n)
            z -= 2.4

def facade_front(xa, xb, zf, f0, f1, lit):
    """façade tournée vers la caméra (+z), x de xa à xb"""
    xg = zf+0.03; xl = zf+0.06
    for f in range(f0, f1):
        y = GROUND + (f-1)*FLOOR + 0.8
        quad((xa+0.7,y,xg),(xb-0.7,y,xg),(xb-0.7,y+1.8,xg),(xa+0.7,y+1.8,xg),"vitre",(0,0,1))
        x = xa+0.7
        while x+2.4 < xb-0.6:
            if random.random() < lit:
                quad((x+0.5,y+0.05,xl),(x+1.9,y+0.05,xl),(x+1.9,y+1.75,xl),(x+0.5,y+1.75,xl),wmat(),(0,0,1))
            x += 2.4

def shopfront(sd, xw, z0, z1):
    xg = xw - sd*0.04; n = (-sd,0,0)
    z = z1-0.6
    while z > z0+3.0:
        wdt = min(random.uniform(3.2,6.0), z-z0-0.6)
        zb = z-wdt
        interior = random.choice(["shop_chaud","shop_chaud","shop_froid","shop_rose","vitre"])
        quad((xg,0.3,z),(xg,0.3,zb),(xg,3.4,zb),(xg,3.4,z),"vitre",n)
        quad((xg-sd*0.03,0.55,z-0.3),(xg-sd*0.03,0.55,zb+0.3),(xg-sd*0.03,3.1,zb+0.3),(xg-sd*0.03,3.1,z-0.3),interior,n)
        sign = "s"+random.choice(SHOPSIGN)                                    # enseigne néon
        quad((xg-sd*0.08,3.6,z-0.4),(xg-sd*0.08,3.6,zb+0.4),(xg-sd*0.08,3.95,zb+0.4),(xg-sd*0.08,3.95,z-0.4),sign,n)
        z = zb - random.uniform(0.5,1.4)

def roof(xa,xb,y,z0,z1):
    for _ in range(random.randint(1,3)):                                      # blocs techniques
        w = random.uniform(2,5); d = random.uniform(2,5)
        cx = random.uniform(xa+w/2+0.5, xb-w/2-0.5); cz = random.uniform(z0+d/2+0.5, z1-d/2-0.5)
        box(cx-w/2,cx+w/2,y,y+random.uniform(1.2,3.0),cz-d/2,cz+d/2,"toit")
    if random.random() < 0.7:                                                 # antenne + balise rouge
        cx = random.uniform(xa+1,xb-1); cz = random.uniform(z0+1,z1-1); h = random.uniform(6,16)
        box(cx-0.1,cx+0.1,y,y+h,cz-0.1,cz+0.1,"mat_noir"); sph((cx,y+h+0.2,cz),0.22,"balise")

def building(sd, inner, wd, z0, z1, floors, mat, near_h, special=None, lit=0.28):
    xa, xb = (sd*inner, sd*(inner+wd)); xa,xb = min(xa,xb),max(xa,xb)
    H = GROUND + (floors-1)*FLOOR
    glass_tower = (mat == "verre_miroir")
    # tour principale (éventuellement en retrait au-delà de 60 % de la hauteur)
    split = floors if (random.random() < 0.55 or floors < 9) else int(floors*0.6)
    H1 = GROUND + (split-1)*FLOOR
    box(xa,xb,0,H1,z0,z1,mat)
    facade_street(sd, sd*inner, z0, z1, 2, split+1, lit, glass=not glass_tower)
    shopfront(sd, sd*inner, z0, z1)
    top = H1; tx = (xa,xb); tz = (z0,z1)
    if split < floors:
        s = 3.0                                                              # retrait
        ia = inner+s; tx = ((sd*ia, sd*(inner+wd)) if sd>0 else (sd*(inner+wd), sd*ia)); tx = (min(tx),max(tx))
        tz = (z0+1.0, z1-1.0)
        box(tx[0],tx[1],H1,H,tz[0],tz[1],mat)
        facade_street(sd, sd*ia, tz[0], tz[1], split+1, floors+1, lit, glass=not glass_tower)
        top = H
    # tranche tournée vers la caméra, visible au-dessus de l'immeuble précédent
    first_vis = max(2, int((near_h-GROUND)/FLOOR)+2)
    if first_vis <= split:
        facade_front(xa, xb, z1, first_vis, split+1, lit*0.8)
    if split < floors:
        facade_front(tx[0], tx[1], tz[1], max(first_vis, split+1), floors+1, lit*0.8)
    roof(tx[0],tx[1],top,tz[0],tz[1])
    return H

# --- enseignes en drapeau (perpendiculaires à la façade, tournées vers la caméra)
GLY = {
 "sa": [((-0.35,0.85),(-0.35,0.15)),((0.35,0.85),(0.35,0.15)),((-0.85,0.5),(0.85,0.5)),((0.0,0.5),(0.0,-0.85)),((0.0,-0.85),(-0.55,-0.55))],
 "i":  [((0.15,0.9),(-0.7,0.15)),((0.2,0.5),(0.2,-0.9))],
 "ba": [((-0.1,0.4),(-0.7,-0.85)),((0.1,0.4),(0.7,-0.85)),((0.6,0.95),(0.7,0.65)),((0.85,0.9),(0.95,0.6))],
 "cho":[((-0.85,0.0),(0.85,0.0))],
}
def blade_katakana(sd, x_wall, zc, y0):
    xa, xb = sorted((x_wall, x_wall - sd*2.6)); H = 10.4
    quad((xa,y0,zc),(xb,y0,zc),(xb,y0+H,zc),(xa,y0+H,zc),"panneau",(0,0,1))
    box(min(x_wall,x_wall-sd*0.2),max(x_wall,x_wall-sd*0.2),y0,y0+H,zc-0.3,zc,"mat_noir")
    zn = zc+0.07; cx = (xa+xb)/2
    for (p,q) in [((xa+0.1,y0+0.1),(xb-0.1,y0+0.1)),((xb-0.1,y0+0.1),(xb-0.1,y0+H-0.1)),((xb-0.1,y0+H-0.1),(xa+0.1,y0+H-0.1)),((xa+0.1,y0+H-0.1),(xa+0.1,y0+0.1))]:
        stroke_z(p,q,zn,0.10,"n_rose")
    for i,g in enumerate(["sa","i","ba","cho"]):
        cy = y0+H-1.3-2.6*i
        for (p,q) in GLY[g]: stroke_z((cx+p[0]*0.95,cy+p[1]*1.0),(cx+q[0]*0.95,cy+q[1]*1.0),zn+0.01,0.16,"n_rose")
def blade_bars(sd, x_wall, zc, y0, h, cols):
    xa, xb = sorted((x_wall, x_wall - sd*1.6))
    quad((xa,y0,zc),(xb,y0,zc),(xb,y0+h,zc),(xa,y0+h,zc),"panneau",(0,0,1))
    n = int(h/0.9)
    for i in range(n):
        yy = y0+0.25+i*0.9; c = cols[i%len(cols)]
        quad((xa+0.15,yy,zc+0.05),(xb-0.15,yy,zc+0.05),(xb-0.15,yy+0.5,zc+0.05),(xa+0.15,yy+0.5,zc+0.05),c,(0,0,1))

# --- génération des deux rangées
H_ROWS = {}
sign_info = []
def row(sd):
    z = 8.0; i = 0; prev_h = 0.0
    while z > -205:
        d = random.uniform(14,20)
        if z-d < XS[0] and z > XS[1]+3:                     # trou du carrefour
            z = XS[1]; continue
        if z > XS[0] and z-d < XS[0]: d = z-XS[0]
        inner = 11.0 + (random.choice([0,0,0,1.2]) if i>2 else 0)
        wd = random.uniform(16,26)
        floors = random.randint(9,26) if random.random()>0.15 else random.randint(5,8)
        mat = random.choices(["beton","brique","pierre","creme","verre_miroir"],[3,2,3,1.5,2.2])[0]
        if sd==-1 and i==3: mat, floors = "beton", 20
        if sd==+1 and i==1: mat, floors = "verre_miroir", 24
        if sd==+1 and i==6: mat, floors = "verre_miroir", 28
        H = building(sd, inner, wd, z-d, z, floors, mat, prev_h, lit=random.uniform(0.18,0.38))
        if sd==-1 and i==3:
            blade_katakana(sd, sd*inner, z-d/2, 7.0); sign_info.append((sd*inner, z-d/2))
        if sd==+1 and i==3:
            blade_bars(sd, sd*inner, z-d/2, 6.5, 8.0, ["n_cyan","n_cyan","n_blanc"]); sign_info.append(("cy", sd*inner, z-d/2))
        if sd==-1 and i==6: blade_bars(sd, sd*inner, z-d/2, 8.0, 7.0, ["n_orange","n_jaune"])
        if sd==+1 and i==8: blade_bars(sd, sd*inner, z-d/2, 7.0, 7.0, ["n_violet","n_rose"])
        prev_h = H; z -= d + 0.4; i += 1
row(-1); row(+1)

# ============================================================ MOBILIER URBAIN
def lamp(sd, z, real_light=False):
    x = sd*7.9
    box(x-0.1,x+0.1,0.15,7.0,z-0.1,z+0.1,"mat_noir")
    xh = x - sd*1.9
    box(min(x,xh),max(x,xh),6.9,7.05,z-0.07,z+0.07,"mat_noir")
    box(xh-0.45,xh+0.45,6.8,6.9,z-0.18,z+0.18,"lampe",skip=())          # tête lumineuse
    if real_light: light((xh,6.6,z),(1.0,0.72,0.38),0.42)
for k,z in enumerate(range(-4,-200,-24)):
    lamp(-1, z, real_light=(k in (1,4,7)))
    lamp(+1, z-12, real_light=(k in (2,5)))

def tree(x,z):
    box(x-0.12,x+0.12,0.15,3.2,z-0.12,z+0.12,"mat_noir")
    sph((x,4.6,z),1.9,"feuille"); sph((x+0.7,5.4,z-0.4),1.3,"feuille")
for z in range(-10,-200,-24):
    tree(-9.2,z); tree(9.2,z-12)

def traffic_light(sd, z):
    x = sd*7.9
    box(x-0.1,x+0.1,0.15,5.6,z-0.1,z+0.1,"mat_noir")
    xh = x - sd*3.0
    box(min(x,xh),max(x,xh),5.5,5.65,z-0.07,z+0.07,"mat_noir")
    box(xh-0.22,xh+0.22,4.6,5.5,z-0.25,z+0.05,"mat_noir",skip=())
    sph((xh,5.25,z+0.12),0.11,"feu_rouge"); sph((xh,5.0,z+0.12),0.11,"feu_off"); sph((xh,4.75,z+0.12),0.11,"feu_off")
traffic_light(-1,-60.5); traffic_light(+1,-60.5)
for sd in (-1,1):                                                           # feux piétons / bornes
    pass

def car(cx, cz, front, body_m, cab_m="vitre", lights_on=True):
    """front=+1 : l'avant regarde la caméra (+z) ; -1 : s'éloigne."""
    f = front
    box(cx-0.9,cx+0.9,0.34,0.95,cz-2.2,cz+2.2,body_m)
    box(cx-0.78,cx+0.78,0.95,1.47,cz-1.55-0.0 if f>0 else cz-1.0, cz+1.0 if f>0 else cz+1.55, cab_m)
    for dx in (-0.86,0.86):
        for dz in (-1.4,1.4): sph((cx+dx,0.34,cz+dz),0.34,"pneu")
    zf, zr = cz+f*2.2, cz-f*2.2
    for dx in (-0.6,0.6):
        sph((cx+dx,0.68,zf+f*0.02),0.15,"phare" if lights_on else "v_gris")
        sph((cx+dx,0.72,zr-f*0.02),0.12,"feu_ar")
CARS = [(-1.9,-13,+1,"c_blanc"),(-1.9,-34,+1,"c_noir"),(-1.9,-58,+1,"c_rouge"),(-5.6,-24,+1,"c_bleu"),(-5.6,-70,+1,"c_argent"),
        (-1.9,-98,+1,"c_jaune"),(1.9,-9,-1,"c_noir"),(1.9,-28,-1,"c_argent"),(1.9,-46,-1,"c_blanc"),
        (5.6,-16,-1,"c_rouge"),(5.6,-38,-1,"c_bleu"),(1.9,-92,-1,"c_noir"),(5.6,-110,-1,"c_argent"),(-1.9,-125,+1,"c_blanc")]
for (x,z,f,m) in CARS: car(x,z,f,m)

def person(x,z,umb):
    box(x-0.17,x+0.17,0.15,0.85,z-0.1,z+0.1,random.choice(["v_noir","v_gris"]))
    box(x-0.21,x+0.21,0.85,1.5,z-0.12,z+0.12,random.choice(["v_noir","v_gris","v_beige"]))
    sph((x,1.62,z),0.12,"peau"); box(x-0.02,x+0.02,1.5,2.25,z-0.02,z+0.02,"mat_noir")
    c = (x,2.38,z); R = 0.6; pts = [(x+R*math.cos(a*math.pi/4),2.15,z+R*math.sin(a*math.pi/4)) for a in range(8)]
    for a in range(8): tri(c,pts[a],pts[(a+1)%8],umb,(0,1,0))
for (x,z,u) in [(8.9,-4,"u_rouge"),(9.6,-6.5,"u_noir"),(-8.6,-18,"u_bleu"),(8.8,-31,"u_trans"),(-9.4,-40,"u_vert"),
                (-2.5,-57.8,"u_rose"),(3.0,-58.6,"u_noir"),(-8.8,-52,"u_jaune"),(9.3,-86,"u_noir"),(-7.9,-84,"u_rouge")]:
    person(x,z,u)

# sculpture chrome (trois sphères) sur le trottoir gauche
box(-10.2,-8.0,0.15,0.45,-8.0,-4.4,"bordure")
sph((-9.6,1.35,-5.1),0.9,"chrome"); sph((-9.6,1.35,-7.3),0.9,"chrome"); sph((-9.6,2.85,-6.2),0.9,"chrome")

# ============================================================ CIEL, SOLEIL, SKYLINE
CY = 1.7
def lerpc(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
SKYK = [(0,(0.95,0.36,0.12)),(2,(0.85,0.22,0.12)),(5,(0.55,0.13,0.16)),(10,(0.26,0.07,0.20)),
        (18,(0.08,0.04,0.20)),(30,(0.02,0.03,0.14)),(50,(0.006,0.012,0.07)),(89,(0.002,0.005,0.04))]
def skycol(el):
    for (e0,c0),(e1,c1) in zip(SKYK,SKYK[1:]):
        if el <= e1: return lerpc(c0,c1,(el-e0)/(e1-e0))
    return SKYK[-1][1]
ZB = -440
els = [0,0.6,1.2,2,3,4,5.5,7,9,11,14,17,21,26,32,40,50,62,75,89]
for i in range(len(els)-1):
    e0,e1 = els[i],els[i+1]; nm = "ciel%02d"%i; E(nm, skycol((e0+e1)/2))
    y0 = CY + math.tan(math.radians(e0))*(-ZB+12) ; y1 = CY + math.tan(math.radians(e1))*(-ZB+12)
    if i==0: y0 = 0
    quad((-3000,y0,ZB),(3000,y0,ZB),(3000,y1,ZB),(-3000,y1,ZB),nm,(0,0,1))
SUN_Y = CY + math.tan(math.radians(1.6))*(-(-410)+12)
GLK = [(1.0,(0.60,0.16,0.12)),(0.55,(0.85,0.28,0.12)),(0.30,(1.0,0.46,0.14)),(0.16,(1.0,0.66,0.26)),(0.10,(1.0,0.88,0.55))]
NR = 16
GL = []
for i in range(NR):
    t = i/(NR-1); r = 150*(0.145**t)                  # rayon de 150 à ~22, décroissance géométrique
    for (k0,c0),(k1,c1) in zip(GLK,GLK[1:]):
        if r/150 <= k0 and r/150 >= k1: c = lerpc(c0,c1,(k0-r/150)/(k0-k1)); break
    else: c = GLK[-1][1]
    GL.append((r,c))
for i,(r,c) in enumerate(GL):
    E("glow%d"%i, c); z = ZB+1+i*0.4
    flat_pts = [(r*math.cos(a*2*math.pi/28), r*math.sin(a*2*math.pi/28)) for a in range(28)]
    cc = (0,SUN_Y,z)
    for a in range(28):
        p,q = flat_pts[a], flat_pts[(a+1)%28]
        tri(cc,(p[0],SUN_Y+p[1],z),(q[0],SUN_Y+q[1],z),"glow%d"%i,(0,0,1))
E("soleil",(1.0,0.97,0.80)); sph((0,SUN_Y,-410),16.0,"soleil")
# silhouettes lointaines (plus claires = plus loin, brume)
for i,c in enumerate([(0.020,0.018,0.035),(0.04,0.025,0.05),(0.08,0.040,0.065),(0.14,0.06,0.075)]):
    M("sil%d"%i, c, 1.0, 0.0, 0.0, 1, 0.0)
def skybox(x,z,w,d,h):
    dist = -z; k = min(3, int((dist-200)/70)); box(x-w/2,x+w/2,0,h,z-d/2,z+d/2,"sil%d"%max(0,k))
    if h>80 and random.random()<0.7: sph((x,h+1.0,z+d/2),0.7+dist/300,"balise")
for _ in range(34):                                                         # fond de ville (au bout de l'avenue)
    z = random.uniform(-235,-380); x = random.choice([-1,1])*random.uniform(26,150)
    if abs(x) < 42 and z > -300: continue
    skybox(x, z, random.uniform(14,40), random.uniform(14,30), random.uniform(35,150))
for z,x,h in [(-330,-26,95),(-345,30,120),(-300,-50,70),(-360,48,88),(-390,-14,60),(-310,20,52)]:
    skybox(x,z,random.uniform(10,22),14,h)
for _ in range(26):                                                         # skyline latéral (visible dans le carrefour)
    sd = random.choice([-1,1]); skybox(sd*random.uniform(75,260), random.uniform(-45,-140), random.uniform(20,40), random.uniform(18,34), random.uniform(30,130))

# ============================================================ ÉCLAIRAGE
light((0,35,-300),(1.0,0.50,0.22),1.0)       # soleil couchant
light((-60,200,40),(0.22,0.30,0.55),0.55)    # voûte céleste
light((60,200,40),(0.22,0.30,0.55),0.35)
light((0,5,16),(0.45,0.52,0.75),0.30)        # fill caméra (façades et voitures)
for (x,z) in [(-1,-46),(1,-106)]: pass
# lueur des enseignes
if sign_info:
    for s in sign_info:
        if s[0] != "cy": light((s[0]+3.0, 11.0, s[1]+5.0),(1.0,0.12,0.55),0.45)
        else: light((s[1]-3.0, 10.0, s[2]+5.0),(0.1,0.9,1.0),0.40)
light((9.0,3.0,-95),(0.9,0.5,1.0),0.0) if False else None

# ============================================================ SORTIE
head = ["# Neo-Tokyo 1984 : L'Avenue des Miroirs  (version réaliste)",
        "# Boulevard sous la pluie au crépuscule. Généré par gen_neo_tokyo_realiste.py",
        "# Rendu : ./build/raytracer scenes/generation/neo_tokyo_realiste.scene -o out/neo_tokyo.ppm -w 2560 -h 1440 -s 10 -d 5 -t 14   # Prevoir ~1h avec un R7 9700X",
        "# Rendu : ./build/raytracer scenes/generation/neo_tokyo_realiste.scene -o out/neo_tokyo.ppm -w 800 -h 480 -s 10 -d 5 -t 8   # Rapide",
        "camera 0 1.7 12 0 5.2 -100 55",
        "background 0.01 0.02 0.12", ""]
print("\n".join(head + list(mats.values()) + [""] + lights + [""] + body))
sys.stderr.write("triangles=%d spheres=%d lights=%d\n" % (S["tri"], S["sph"], len(lights)))
