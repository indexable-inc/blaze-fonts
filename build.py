"""Draws one weight of Blaze Mono. Letters are strokes on a grid 570 wide, squeezed to 532 at the end.

python build.py              all weights, into fonts/
python build.py Bold DIR     one weight, into DIR (all DIR for all of them)
"""
import os, sys
os.environ['SOURCE_DATE_EPOCH'] = '1766448000'  # the same bytes on every run
WEIGHTS = {'Light': (300, .72), 'Regular': (400, 1), 'Medium': (500, 1.17), 'SemiBold': (600, 1.37), 'Bold': (700, 1.58)}
if len(sys.argv) < 2 or sys.argv[1] == 'all':
    from subprocess import Popen
    sys.exit(max(p.wait() for p in [Popen([sys.executable, __file__, n, *sys.argv[2:]]) for n in WEIGHTS]))
STYLE = sys.argv[1]
CLASS, GRADE = WEIGHTS[STYLE]
from fontTools.fontBuilder import FontBuilder
from shapely.ops import transform
from shapely.affinity import translate
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
from shapely.geometry import LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
class Stroke(BasePen):
 def __init__(self,w):
    super().__init__(None)
    self.parts=[]
    self.w=w
 def _moveTo(self,p): self.pts=[p]
 def _lineTo(self,p): self.pts.append(p)
 def _curveToOne(self,b,c,d):
    a=self.pts[-1]
    for i in range(1,21):
        t=i/20; s=1-t
        self.pts.append(tuple(s*s*s*a[j]+3*s*s*t*b[j]+3*s*t*t*c[j]+t*t*t*d[j] for j in range(2)))
 def _closePath(self):
    self.pts.append(self.pts[0]); self._endPath()
 def _endPath(self):
    self.parts.append(LineString(self.pts).buffer(self.w/2,cap_style='flat',join_style='mitre',mitre_limit=1.5))
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
outlines={};features=[];pairs={};ops={}
font=FontBuilder(1000,isTTF=True)
glyphs={}; metrics={}; cmap={}
# Letters whose strokes lie close together take a smaller part of the change
DENSE = {**dict.fromkeys('mwWM', .8), **dict.fromkeys('@%&#$', .72), **dict.fromkeys('aegsBERS8', .92)}
def weigh(ink, c, w):
    """A heavier or lighter drawing: grow the outline, then bring it back to its heights and into its cell."""
    if GRADE == 1 or ink.is_empty or c == '●' or c and (0x2500 <= ord(c) < 0x25a0 or 0xe0b0 <= ord(c) < 0xe0b4):
        return ink
    d = w * (GRADE - 1) / 2 * DENSE.get(c, 1)
    if c and ord(c) >= 0xe100 and ord(c) < 0xe140: d *= .8 if c == pairs.get('m') or 'm' not in pairs else 1
    left, _, right, _ = ink.bounds
    ink = ink.buffer(d, join_style='mitre', mitre_limit=2)
    tall = 516 if c and (c.islower() or 0xe100 <= ord(c) < 0xe140) else 702
    if c and (c.isalnum() or 0xe100 <= ord(c) <= 0xe140):
        def height(y): return y + d if y < -d else y - d if y > tall + d else (y + d) * tall / (tall + 2*d)
        ink = transform(lambda x, y: ([*map(float, x)], [height(v) for v in y]), ink)
    if right - left < 570:
        a, _, b, _ = ink.bounds
        margin = min(left, 570 - right, 42) - max(0, d) * .55
        room = min(b - a, max(right - left, 2 * (min((left + right) / 2, 570 - (left + right) / 2) - margin)))
        k, mid = room / (b - a), (left + right) / 2
        ink = transform(lambda x, y: ([mid + (v - (a + b) / 2) * k for v in x], [*y]), ink)
    return ink
def add(c,width,path='',rects=(),w=74):
    name='uni%04X'%ord(c) if c else '.notdef'
    if c:cmap[ord(c)]=name
    pen=TTGlyphPen(None)
    st=Stroke(w)
    if c and ord(c)<128:w+=4
    original=width
    advance=width if width in (1000,1140,1710) else 570
    scale=1 if width<=570 or width==advance else 570/width
    dx=(advance-scale*width)*.5
    if path:parse_path(path,TransformPen(st,(scale,0,0,1,dx,0)))
    width=advance
    rects=[(x*scale+dx,y,r*scale+dx,t) for x,y,r,t in rects]
    ink=unary_union(st.parts+[box(*r) for r in rects]).simplify(.8,preserve_topology=True)
    # Protect pairs like WW and KA. Compress the skeleton, then re-stroke it.
    if c and 32<ord(c)<127 and c!='_':
        left,_,right,_=ink.bounds
        margin=42 if c.isalnum() else 30
        if min(left,570-right)<margin:
            factor=min(1,(570-2*margin-w)/(right-left-w))
            dx=285-(left+right)*factor/2
            st=Stroke(w)
            parse_path(path,TransformPen(st,(scale*factor,0,0,1,dx+(570-scale*original)*factor/2,0)))
            ink=unary_union(st.parts+[box(x*factor+dx,y,r*factor+dx,t) for x,y,r,t in rects]).simplify(.8,preserve_topology=True)
    ink = weigh(ink, c, w)
    if not ink.is_empty:
        for poly in getattr(ink,'geoms',[ink]):
            poly=orient(poly,sign=-1)
            for ring in [poly.exterior,*poly.interiors]:
                pts=[(round(x),round(y)) for x,y in ring.coords[:-1]]
                pen.moveTo(pts[0])
                for p in pts[1:]:pen.lineTo(p)
                pen.closePath()
    if c:
        outlines[c]=True
    glyphs[name]=pen.glyph(); metrics[name]=(width,round(ink.bounds[0]) if not ink.is_empty else 0)
def oval(x,y,u,v):
    # Quarter arcs mirror about the stem and waist. Higher tension flattens the sides.
    k=.553 if u==v else .685 if v<300 else .715
    return f'M{x} {y} C{x} {y+v*k} {x+u*(1-k)} {y+v} {x+u} {y+v} S{x+2*u} {y+v*k} {x+2*u} {y} S{x+u*(1+k)} {y-v} {x+u} {y-v} S{x} {y-v*k} {x} {y}Z'
add('',560,'M80 0V700H480V0Z');add(' ',271)
add('o',556,oval(87,254,192,225))
add('a',539,'M106 351C117 438 182 479 280 479C383 479 447 436 447 332V0 M447 315C447 231 76 316 76 148C76 71 136 30 224 30C347 30 447 120 447 223')
for c,p in [('b','M99 744V0'),('p','M99 509V-203')]:add(c,582,p+oval(99,254,198,225))
for c,p in [('d','M483 744V0'),('q','M483 509V-203')]:add(c,582,p+oval(87,254,198,225))
add('c',533,'M455 342Q435 479 275 479Q77 479 77 254Q77 30 275 30Q428 30 457 168')
add('e',550,'M462 132Q422 30 279 30Q83 30 83 254Q83 479 276 479Q468 479 468 259H88')
add('f',335,'M118 0V565Q118 708 262 708H378 M-38 473H338')
add('g',579,'M479 508V10C479 -111 421 -179 286 -179C190 -179 127 -139 106 -72'+oval(87,266,196,213))
for c,h in [('h',744),('n',509)]:add(c,567,f'M99 0V{h} M99 290C99 398 176 479 283 479Q470 479 470 283V0')
add('i',238,'M-61 473H131V36M-69 36H304',[(86,636,176,730)])
add('j',241,'M-20 473H171V-54Q171 -174 46 -174H-49',[(126,636,216,730)])
add('k',522,'M99 744V0 M99 188L441 509 M237 317L462 0')
add('l',238,'M-82 708H87V188Q87 36 242 36H334')
add('m',851,'M110 0V509 M110 330Q110 480 275 480Q428 480 428 320V0M428 320Q428 480 593 480Q741 480 741 320V0',w=66)
add('r',364,'M53 509V0M53 245Q53 475 267 475H374V351')
add('s',491,'M404 365C388 443 326 479 240 479C144 479 84 434 84 365C84 201 414 302 414 142C414 74 349 30 247 30C148 30 88 68 70 151',w=75)
add('t',355,'M103 668V174Q103 36 241 36H372 M-30 473H355')
add('u',567,'M468 509V0 M468 215C468 107 390 30 283 30Q97 30 97 221V509')
add('v',520,'M52 509L241 36H278L468 509')
add('w',570,'M66 509L148 39H166L280 377H290L404 39H422L504 509',w=68)
add('x',499,'M62 509L438 0M436 509L61 0')
add('y',526,'M52 509L256 28 M474 509L244 -85Q211 -174 122 -174H66')
add('z',485,'M49 473H419V460L64 46V36H440',w=73)

caps=[
(675,'M45 0L316 665H359L630 0M135 227H539'),
(646,'M115 0V664H344C481 664 545 605 545 508Q545 363 353 363H117 M353 363C502 363 568 305 568 201Q568 36 358 36H115'),
(715,'M629 477Q601 671 359 671Q97 671 97 350Q97 29 359 29Q601 29 630 229'),
(703,'M115 37V663H306C500 663 610 554 610 350S500 37 306 37Z'),
(602,'M555 664H115V36H555 M116 360H505'),
(582,'M115 0V663H554M116 348H491'),
(751,'M643 492C608 608 512 671 378 671C201 671 94 539 94 350S193 29 372 29Q627 29 652 317H385M652 344V0'),
(722,'M115 700V0M607 700V0M115 359H607'),
(257,'M-70 663H326M128 663V37M-70 37H326'),
(542,'M437 700V220Q437 29 245 29Q55 29 55 232'),
(647,'M115 700V0M115 222L591 700M306 407L604 0'),
(555,'M115 700V37H530'),
(872,'M112 0V661H146L424 42H450L726 661H760V0'),
(735,'M114 0V663H138L597 37H621V700'),
(772,oval(94,350,292,321)),
(640,'M115 0V663H346Q562 663 562 466Q562 266 346 266H115'),
(772,oval(94,350,292,321)+'M440 192L694 -61'),
(660,'M115 0V663H353Q568 663 568 475Q568 286 353 286H115M337 286L574 15H616'),
(633,'M545 495Q523 671 315 671C174 671 94 610 94 504C94 266 551 425 551 204C551 90 466 29 315 29Q101 29 73 228'),
(613,'M21 663H592M306 662V0'),
(712,'M108 700V261Q108 29 356 29Q604 29 604 261V700'),
(664,'M47 700L313 37H351L617 700'),
(980,'M100 700L228 37H262L486 519H494L718 37H752L880 700'),
(655,'M62 700L593 0M593 700L62 0'),
(630,'M41 700L315 300L589 700M315 300V0'),
(624,'M66 663H546V642L72 58V37H566')]
for i,(w,path) in enumerate(caps):add(chr(65+i),w,path,w=66 if chr(65+i) in 'WM' else 75)
digits=[oval(86,350,204,321)+'M287 276V424','M91 514L291 664H310V39M101 37H511','M82 459C82 599 166 671 292 671Q494 671 494 491C494 317 97 217 86 37H505','M93 505Q116 671 290 671Q480 671 480 517Q480 366 297 366H240M297 366Q505 366 505 205Q505 29 291 29Q100 29 77 207','M404 0V665H371L55 212V194H535','M490 663H129L104 355C146 414 216 446 288 446C427 446 500 368 500 239C500 107 420 29 289 29Q114 29 82 187','M484 517C463 618 393 671 306 671C153 671 87 535 87 310Q87 29 299 29Q494 29 494 224Q494 423 299 423C174 423 95 335 95 234','M61 663H506V641L201 0',oval(85,203,205,174)+oval(108,524,182,147),'M95 182C117 79 183 29 277 29C433 29 495 155 495 390Q495 671 284 671Q87 671 87 475Q87 277 283 277C404 277 485 362 485 456']
for i,path in enumerate(digits):add(str(i),580,path,w=73)

add('●',1000,oval(250,500,250,250),w=501)
for c,width,path in [
('-',408,'M54 274H354'),('+',588,'M65 292H523M294 524V60'),('=',582,'M60 398H522M60 180H522'),('×',550,'M98 456L452 102M98 102L452 456'),('/',390,'M22 -110L368 773'),('|',260,'M130 -155V772'),('_',500,'M0 -91H500'),('(',342,'M308 769Q62 631 62 300Q62 -31 308 -169'),(')',342,'M34 769Q280 631 280 300Q280 -31 34 -169'),('[',345,'M304 737H133V-126H304'),(']',345,'M41 737H212V-126H41'),('<',562,'M491 515L74 292L491 69'),('>',562,'M71 515L488 292L71 69'),('↗',724,'M119 89L616 586M171 586H616V141'),('→',806,'M50 304H729M469 564L729 304L469 44'),('"',396,'M107 710V494M289 710V494'),("'",217,'M108 710V494'),('*',470,'M235 717V291M50 611L420 397M50 397L420 611'),('#',641,'M259 705L132 -5M512 705L385 -5M80 458H608M37 243H564'),('~',565,'M65 235C163 453 375 93 498 329'),('$',590,'M488 474Q483 625 294 625Q105 625 105 488C105 296 489 416 489 200Q489 64 294 64Q98 64 87 222M294 774V-80')]:add(c,width,path,w=66)
dot=(66,0,178,112)
add('.',244,rects=[dot]);add(':',244,rects=[dot,(66,392,178,504)])
for c in ',;':add(c,244,'M137 68V-15L83 -130',[dot]+([(74,405,170,504)] if c==';' else []),61)
add('!',275,'M137 700V205',[(91,0,183,99)])
add('?',538,'M65 496Q78 671 273 671Q465 671 465 515C465 367 259 367 259 222V197',[(213,0,305,99)])
# Standard Latin symbols for source text
for c,path in [('\\','M87 773L483 -110'),('%','M58 -8L512 707'+oval(50,548,92,122)+oval(340,151,92,122)),('^','M57 322L285 677L513 322'),('`','M179 753L359 598'),('{','M471 760Q290 760 290 626V427Q290 298 109 298Q290 298 290 163V-37Q290 -170 471 -170'),('}','M99 760Q280 760 280 626V427Q280 298 461 298Q280 298 280 163V-37Q280 -170 99 -170'),('&','M522 -3L168 422Q49 560 168 648Q283 718 372 633Q465 531 246 369Q26 224 99 106C174 -30 456 5 482 374'),('@',oval(172,300,104,150)+'M380 473V218Q380 141 450 161Q530 181 530 344Q530 643 284 643Q41 643 41 285Q41 -50 294 -50H406')]:add(c,570,path,w=62)
for c,path in {
 '->':'M85 289H1022M749 554L1022 289L749 24',
 '<-':'M1055 289H118M391 554L118 289L391 24',
 '=>':'M89 392H899M89 184H899M738 559L1026 288L738 17',
 '==':'M112 400H1028M112 178H1028',
 '!=':'M112 400H1028M112 178H1028M388 -28L752 606',
 '<=':'M982 608L147 389L982 170M147 24H982',
 '>=':'M158 608L993 389L158 170M993 24H158',
 '::':'M420 399V507M420 12V120M720 399V507M720 12V120',
 '..':'M355 0V103M785 0V103',
 '...':'M363 0V103M855 0V103M1347 0V103',
 '..=':'M206 0V103M590 0V103M844 400H1593M844 178H1593',
 '||':'M442 -111V753M698 -111V753',
 '//':'M193 -95L588 754M552 -95L947 754',
 '==>':'M95 392H1469M95 184H1469M1308 559L1596 288L1308 17',
 '<->':'M123 289H1587M396 554L123 289L396 24M1314 554L1587 289L1314 24'
}.items():
    k=chr(0xe000+len(ops));ops[c]=k
    add(k,len(c)*570,path,w=96 if c in ['::','..','...'] else 69)
def names(s):return ' '.join(cmap[ord(c)] for c in s)
for a,b in sorted(ops.items(),key=lambda p:-len(p[0])):features.append(f'sub {names(a)} by {names(b)};')
# Trade ink across the shared cell boundary for crowded and open pairs.
for c,p,w in [('i','M122 472H347V36M116 36H462',73),('l','M123 708H322V169Q322 36 441 36H481',73),('m','M73 0V509M73 312Q73 480 186 480Q300 480 300 312V0M300 312Q300 480 419 480Q538 480 538 312V0',66)]:
    k=chr(0xe100+len(pairs));pairs[c]=k
    add(k,570,p,[(302,636,392,730)] if c=='i' else [],w)

# Editor symbols use the same arithmetic centre (y=290).
for char,shape in {
'−':'M51 290H519','±':'M69 413H501M285 638V188M69 41H501','÷':'M49 290H521M285 577V476M285 104V3',
'≠':'M53 398H517M53 182H517M145 -17L425 597','≤':'M498 615L76 400L498 185M65 38H505','≥':'M72 615L494 400L72 185M505 38H65',
'←':'M53 288H517M249 484L53 288L249 92','↑':'M285 -32V636M69 420L285 636L501 420','↓':'M285 -32V636M69 184L285 -32L501 184',
'↵':'M55 216H483V638M244 405L55 216L244 27','…':'M87 0V95M285 0V95M483 0V95','–':'M37 290H533','—':'M0 290H570',
'‘':'M343 746L219 546','’':'M343 746L219 546','“':'M223 745L102 545M463 745L342 545','”':'M226 745L105 545M466 745L345 545',
'°':oval(152,572,133,133),'•':oval(209,298,76,76),'·':'M285 232V343',
'✓':'M41 263L199 85L532 588','✗':'M75 510L495 67M495 510L75 67',
'π':'M29 473H541M147 473V0M417 473V0','λ':'M54 702H160L498 0M286 453L61 0',
'∞':oval(35,284,125,159)+oval(285,284,125,159),
'√':'M34 331H113L244 12L455 804H559',
'≈':'M49 344C161 557 400 235 521 444M49 123C161 336 400 14 521 223',
'∑':'M491 696H71L344 325L71 -42H491','∆':'M46 32L285 681L524 32Z',
'µ':'M85 -175V499M85 215Q85 32 280 32Q469 32 469 218V499M469 221V0',
'¶':'M308 -96V661H471V-96M308 661Q70 661 70 476Q70 289 308 289',
'€':'M508 528Q485 672 313 672Q99 672 99 350Q99 28 313 28Q488 28 513 177M32 437H385M32 272H385',
'£':'M498 530Q492 668 313 668Q136 668 136 521V203Q136 83 52 35H524M35 326H406',
'ß':'M85 0V496Q85 716 269 716Q445 716 445 580Q445 453 313 377Q492 338 492 186Q492 35 334 35H242',
'ø':oval(92,254,193,225)+'M50 -46L520 554','Ø':oval(85,350,200,321)+'M48 -36L522 736'
}.items():add(char,570,shape,w=154 if char=='•' else 93 if char in '·…' else 65)
add(chr(160),570)
add(chr(0xe140),580,oval(86,350,204,321)+'M132 125L446 575',w=73)
# Compose common Latin accents at design time, one cell per precomposed character.
import unicodedata
for n in range(192,384):
    seq=unicodedata.normalize('NFD',chr(n))
    if len(seq)!=2 or seq[0] not in 'AEIOUYNSZCGaeiouynszcg':continue
    base,mark=seq
    accent={
    '\u0300':'M178 170L355 49','\u0301':'M392 170L215 49',
    '\u0302':'M111 40L285 160L459 40','\u030c':'M111 160L285 40L459 160',
    '\u0303':'M89 62C199 251 365 -54 481 147',
    '\u0308':'M165 59V149M405 59V149','\u0304':'M108 103H462',
    '\u0307':'M285 59V149','\u030a':oval(211,97,74,74),
    '\u0327':'M306 -6L210 -86Q410 -77 341 -178Q278 -224 164 -184'}.get(mark)
    if not accent:continue
    if ord(base) not in cmap:continue
    if base=='i' and ord('ı') not in cmap:add('ı',570,'M105 473H297V36M97 36H470',w=74)
    old=glyphs[cmap[ord('ı' if base=='i' else base)]]
    pen=TTGlyphPen(None)
    old.draw(pen,None)
    st=Stroke((55 if mark!='\u0308' else 82)*(1+(GRADE-1)*.75))
    height=0 if mark=='\u0327' else 726 if base.isupper() else 554
    parse_path(accent,TransformPen(st,(1,0,0,.82 if base.isupper() and height else 1,0,height)))
    for poly in st.parts:
        poly=orient(poly,sign=-1)
        for ring in [poly.exterior,*poly.interiors]:
            pts=[(round(x),round(y)) for x,y in ring.coords[:-1]]
            pen.moveTo(pts[0])
            for pt in pts[1:]:pen.lineTo(pt)
            pen.closePath()
    key='uni%04X'%n
    glyphs[key]=pen.glyph();cmap[n]=key;metrics[key]=(570,min(x for x,y in glyphs[key].coordinates))

def terminal():
    from unicodedata import name
    from shapely.geometry import Polygon

    width, bottom, top = 570, -350, 1000
    # A half-pixel overlap at 10 px covers fractional baseline rounding.
    overhang = 50
    height = top - bottom
    cx, cy = width // 2, (bottom + top) // 2
    cell = box(0, bottom, width, top)
    light, heavy = 32, 62  # half strokes
    rail, half = 64, 26   # double-line offset and half stroke

    # Filled symbols and clipped diagonals need polygons rather than stroked paths.
    def filled(c, shape):
        key = 'uni%04X' % ord(c)
        cmap[ord(c)] = key
        pen = TTGlyphPen(None)
        poly = orient(shape.intersection(cell), sign=-1)
        points = [(round(x), round(y)) for x, y in poly.exterior.coords[:-1]]
        pen.moveTo(points[0])
        for point in points[1:]:
            pen.lineTo(point)
        pen.closePath()
        glyphs[key] = pen.glyph()
        metrics[key] = (width, min(x for x, y in points))

    # Unicode gives a weight for each arm, or a shared prefix for all arms.
    weights = {'LIGHT': light, 'SINGLE': light, 'HEAVY': heavy, 'DOUBLE': rail + half}
    axes = {'HORIZONTAL': ('LEFT', 'RIGHT'), 'VERTICAL': ('DOWN', 'UP')}
    for code in range(0x2500, 0x2580):
        c = chr(code)
        desc = name(c).removeprefix('BOX DRAWINGS ')
        if 'DIAGONAL' in desc:
            lines = []
            for a, b in ((bottom, top), (top, bottom)):
                if c == '╳' or (c == '╱') == (a == bottom):
                    lines.append(LineString([(0, a), (width, b)]).buffer(light))
            filled(c, unary_union(lines))
            continue
        if 'ARC' in desc:
            dx = 1 if 'RIGHT' in desc else -1
            dy = 1 if 'UP' in desc else -1
            radius = 200
            k = round(radius * (1 - .55228475))
            add(c, width, f'M{cx + dx*(cx+15)} {cy} H{cx + dx*radius} '
                f'C{cx + dx*k} {cy} {cx} {cy + dy*k} {cx} {cy + dy*radius} '
                f'V{cy + dy*(height//2+overhang)}', w=light*2)
            continue
        rects = []
        if 'DASH' in desc:
            weight, count, _, axis = desc.split()
            horizontal = axis == 'HORIZONTAL'
            n = {'DOUBLE': 2, 'TRIPLE': 3, 'QUADRUPLE': 4}[count]
            pitch = (width if horizontal else height) / n
            h = weights[weight]
            for i in range(n):
                a, b = round((i + .15)*pitch), round((i + .85)*pitch)
                rects.append((a, cy-h, b, cy+h) if horizontal else
                             (cx-h, bottom+a, cx+h, bottom+b))
        else:
            arms = {}
            default = weights.get(desc.split()[0])
            for part in desc.split(' AND '):
                words = part.split()
                weight = next((weights[w] for w in words if w in weights), default)
                for word in words:
                    if word not in weights:
                        for side in axes.get(word, (word,)):
                            arms[side] = weight
            for horizontal, sides, cross in [(True, axes['HORIZONTAL'], axes['VERTICAL']),
                                             (False, axes['VERTICAL'], axes['HORIZONTAL'])]:
                for sign, side in zip((-1, 1), sides):
                    if side not in arms:
                        continue
                    h = arms[side]
                    reach = max(arms.get(s, 0) for s in cross)
                    for shift in (-rail, rail) if h == rail + half else (0,):
                        stroke = half if shift else h
                        # On double corners, pair each rail with its own turn.
                        end = reach
                        if not shift and all(s in arms for s in sides):
                            end = 0  # Through strokes meet at the centre.
                        elif reach == rail + half:
                            if shift and cross[int(shift > 0)] in arms:
                                end = half - rail
                            elif not shift and all(s in arms for s in cross):
                                end = half - rail
                        a, b = sorted((-sign*end, sign*(cx+15 if horizontal else height//2+overhang)))
                        lo, hi = shift - stroke, shift + stroke
                        rects.append((cx+a, cy+lo, cx+b, cy+hi) if horizontal else
                                     (cx+lo, cy+a, cx+hi, cy+b))
        add(c, width, rects=rects)

    add('▀', width, rects=[(0, cy, width, top)])
    for i in range(1, 9):
        add(chr(0x2580+i), width, rects=[(0, bottom, width, bottom+round(height*i/8))])
    for i in range(1, 8):
        add(chr(0x2590-i), width, rects=[(0, bottom, round(width*i/8), top)])
    add('▐', width, rects=[(cx, bottom, width, top)])
    for i, c in enumerate('░▒▓', 1):
        # Repeating 2x2 ordered dither, with nearly square samples.
        add(c, width, rects=[(round(width*x/8), bottom+round(height*y/16),
                              round(width*(x+1)/8), bottom+round(height*(y+1)/16))
                             for x in range(8) for y in range(16)
                             if ((0, 2), (3, 1))[y%2][x%2] < i])
    add('▔', width, rects=[(0, bottom+round(height*7/8), width, top)])
    add('▕', width, rects=[(round(width*7/8), bottom, width, top)])
    quadrants = [(0, cy, cx, top), (cx, cy, width, top),
                 (0, bottom, cx, cy), (cx, bottom, width, cy)]
    for i, mask in enumerate([4, 8, 1, 13, 9, 7, 11, 2, 6, 14]):
        add(chr(0x2596+i), width, rects=[r for j, r in enumerate(quadrants) if mask & (1 << j)])

    for i, (a, b) in enumerate([(0, width), (width, 0)]):
        points = [(a, top), (b, cy), (a, bottom)]
        filled(chr(0xe0b0 + 2*i), Polygon(points))
        filled(chr(0xe0b1 + 2*i), LineString(points).buffer(light, join_style='mitre'))

terminal()

# Join consecutive rules into one outline. Every caret stays on the cell grid.
rule_carets=[]
for code,ys,h in [(0x2500,[325],32),(0x2501,[325],62),(0x2550,[261,389],26)]:
    for count in range(16,1,-1):
        key=f'rule{code}_{count}'
        pen=TTGlyphPen(None)
        for y in ys:
            pen.moveTo((-15,y-h))
            pen.lineTo((-15,y+h))
            pen.lineTo((570*count+15,y+h))
            pen.lineTo((570*count+15,y-h))
            pen.closePath()
        glyphs[key]=pen.glyph()
        metrics[key]=(570*count,-15)
        features.append('sub '+names(chr(code)*count)+' by '+key+';')
        rule_carets.append('LigatureCaretByPos '+key+' '+' '.join(str(k*532) for k in range(1,count))+';')

# The compact master fits 532 units. Scale x only, preserving vertical metrics.
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
def fit_x(x):return round(x*532/570)
for key,g in glyphs.items():
    if key==cmap[ord('●')]:continue
    width,left=metrics[key]
    if g.numberOfContours:
        g.coordinates=GlyphCoordinates([(fit_x(x),y) for x,y in g.coordinates])
    metrics[key]=(fit_x(width),fit_x(left))
font.setupGlyphOrder(list(glyphs));font.setupCharacterMap(cmap);font.setupGlyf(glyphs)
font.setupHorizontalMetrics(metrics);font.setupHorizontalHeader(ascent=1000,descent=-350)
family, plain = 'Blaze Mono', STYLE in ('Regular', 'Bold')
names_ = dict(familyName=family if plain else f'{family} {STYLE}', styleName=STYLE if plain else 'Regular', uniqueFontIdentifier=f'BlazeMono-{STYLE}-2.0', fullName=f'{family} {STYLE}', version='Version 2.000', psName=f'BlazeMono-{STYLE}')
if not plain: names_ |= dict(typographicFamily=family, typographicSubfamily=STYLE)
font.setupNameTable(names_)
font.setupOS2(sTypoAscender=1000,sTypoDescender=-350,usWinAscent=1000,usWinDescent=350,version=4,sxHeight=510,sCapHeight=700,usWeightClass=CLASS,fsSelection=0xC0 if STYLE=='Regular' else 0xA0 if STYLE=='Bold' else 0x80)
font.font["head"].fontRevision=2.0; font.font["head"].macStyle=int(STYLE=="Bold"); font.setupPost(isFixedPitch=1);font.setupMaxp()
calt=f"""feature calt {{
  sub {names('m')}' [{names('il')}] by {names(pairs['m'])};
  sub {names(pairs['m'])} {names('i')}' by {names(pairs['i'])};
  sub {names(pairs['m'])} {names('l')}' by {names(pairs['l'])};
}} calt;"""
carets='table GDEF { '+' '.join(rule_carets)+' '+' '.join('LigatureCaretByPos '+names(v)+' '+('532 1064' if len(k)==3 else '532')+';' for k,v in ops.items())+' } GDEF;'
addOpenTypeFeaturesFromString(font.font,carets+' feature zero { sub uni0030 by uniE140; } zero; '+calt+' feature liga { '+' '.join(features)+' } liga;')
assert not set(map(chr,range(32,127)))-set(outlines)

def smooth(f):
    """The strokes come out as many short lines. Take out steps of a few units, then let the renderer curve what bends gently."""
    import math
    from array import array
    G=f['glyf']
    def turn(a,b,c):
        u=(b[0]-a[0],b[1]-a[1]); v=(c[0]-b[0],c[1]-b[1]); return math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1]))
    for name in f.getGlyphOrder():
        g=G[name]
        if g.numberOfContours<1: continue
        co,ends,_=g.getCoordinates(G); pts=list(co); out=[]; oe=[]; of=[]; s=0
        for e in ends:
            c=[tuple(p) for p in pts[s:e+1]]; s=e+1
            c=[p for i,p in enumerate(c) if p!=c[i-1]]
            i=0
            while i<len(c):
                n=len(c); a,b,p,q=c[i-1],c[i],c[(i+1)%n],c[(i+2)%n]; d=math.dist(b,p)
                t1,t2=turn(a,b,p),turn(b,p,q)
                if d<=6 and 80<abs(t1)<100 and 80<abs(t2)<100 and t1*t2<0 and math.dist(a,b)>20 and math.dist(p,q)>20:
                    k=1 if b[0]==p[0] else 0; base=p[k]; lo=b[k]
                    for j,w in enumerate(c):
                        if abs(w[k]-lo)<=6 and w!=p:
                            r=list(w); r[k]=base if abs(w[k]-lo)<1 else round(base+(w[k]-lo)*.6); c[j]=tuple(r)
                    for w in (c[i],c[(i+1)%n]):
                        if w in c: c.remove(w)
                    i=0; continue
                i+=1
            n=len(c)
            for i in range(n):
                of.append(1 if abs(turn(c[i-1],c[i],c[(i+1)%n]))>32 else 0); out.append(c[i])
            oe.append(len(out)-1)
        g.coordinates=GlyphCoordinates(out); g.flags=array('B',of); g.endPtsOfContours=oe; g.recalcBounds(G)

smooth(font.font)
OUT=sys.argv[2] if len(sys.argv)>2 else 'fonts'
os.makedirs(OUT,exist_ok=True)
font.font.recalcTimestamp=False
font.font['head'].created=font.font['head'].modified=3849292800
font.font.flavor='woff2';font.save(f'{OUT}/BlazeMono-{STYLE}.woff2')
font.font.flavor=None
# Terminals and editors must not see the private characters that hold the joined operators
for table in font.font['cmap'].tables:
    table.cmap={k:v for k,v in table.cmap.items() if not 0xe000<=k<=0xe01f and not 0xe100<=k<=0xe140 and k!=0x25cf}
font.save(f'{OUT}/BlazeMono-{STYLE}.ttf')
