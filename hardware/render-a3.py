"""Render the HighBeam A1 netlist as one connected A3 schematic."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4
INK = HexColor('#151b22')
WIRE = HexColor('#166150')
NOTE = HexColor('#4f5a68')
LIGHT = HexColor('#aeb8be')


def coord(p):
    return tuple(round(x, 4) for x in p)


def read(name):
    return json.loads((ROOT / (name + '.json')).read_text(encoding='utf-8'))


def component(part):
    pins = part.get('pins') or [part['from'], part['to']]
    if isinstance(pins, list):
        pins = dict(zip(('1', '2'), pins))
    return {**part, 'pins': {str(pin): net for pin, net in pins.items()}}


def assembly():
    pwm = read('pwm-a1')
    ctl = {part['ref']: part for part in read('control-a1')['parts']
           if part['ref'] not in pwm['replaces_control_parts']}
    ctl['U2']['pins']['3'] = pwm['u2_pin_3']
    for ref, part in read('thermal-a1')['parts_changed_in_control_a1'].items():
        ctl[ref] = {**ctl[ref], **part}
    power = read('power-a1')
    parts = {ref: component(part) for ref, part in {
        **ctl, **pwm['parts'], **read('retry-a1')['parts'],
        **power['input']['parts'], **power['boost']['parts'],
    }.items()}
    for ref in ('J2', 'J3'):
        parts[ref] = component({'pins': dict(zip(('1', '2', '3', '4'), ('LED_A', 'LED_K', 'TS', 'TS_RET')))})
    led_nodes = ['LED_A'] + [f'LED_LINK_{i}' for i in range(1, 8)] + ['LED_K']
    for i, (a, k) in enumerate(zip(led_nodes, led_nodes[1:]), 1):
        parts[f'LED{i}'] = component({'pins': {'A': a, 'K': k}})
    return parts


def value(part):
    resistance = part.get('ohm', part.get('value') if part.get('kind') in ('R', 'NTC') else None)
    capacitance = part.get('f', part.get('value') if part.get('kind') == 'C' else None)
    if resistance is not None:
        scale, unit = (1e-3, 'mΩ') if resistance < 1 else (1e6, 'MΩ') if resistance >= 1e6 else (1e3, 'kΩ') if resistance >= 1e3 else (1, 'Ω')
        rating = f' / {part["minimum_rated_w"]:g} W min.' if 'minimum_rated_w' in part else ''
        return f'{resistance / scale:g} {unit}{rating}'.replace('.', ',')
    if capacitance is not None:
        scale, unit = (1e-6, 'µF') if capacitance >= 1e-6 else (1e-9, 'nF') if capacitance >= 1e-9 else (1e-12, 'pF')
        rating = f' / {part["volts"]} V' if 'volts' in part else ''
        return f'{capacitance / scale:g} {unit}{rating}'.replace('.', ',') + (' DNP' if part.get('stuff') == 'DNP' else '')
    if 'h' in part:
        return f'{part["h"] * 1e6:g} µH'
    return part.get('mpn', '')


class Schematic:
    def __init__(self, filename):
        self.parts = assembly()
        font = Path('C:/Windows/Fonts')
        pdfmetrics.registerFont(TTFont('Regular', str(font / 'arial.ttf')))
        pdfmetrics.registerFont(TTFont('Bold', str(font / 'arialbd.ttf')))
        self.d = Canvas(str(filename), pagesize=landscape(A3), invariant=True)
        self.d.setTitle('Project HighBeam A1 - schemat elektryczny na jednym arkuszu A3')
        self.d.setAuthor('Project HighBeam')
        self.pins = {}
        self.segments = []
        self.tags = []
        self.text_bounds = []

    @staticmethod
    def xy(point):
        return point[0] * MM, (297 - point[1]) * MM

    def text(self, at, string, size=6.4, bold=False, align='left', color=INK):
        font = 'Bold' if bold else 'Regular'
        string = str(string)
        x, y = at
        width = pdfmetrics.stringWidth(string, font, size) / MM
        if align == 'center':
            x -= width / 2
        elif align == 'right':
            x -= width
        if string.strip():
            self.text_bounds.append((string, x, y - .72 * size / MM, x + width, y + .18 * size / MM))
        self.d.setFillColor(color)
        self.d.setFont(font, size)
        draw = {'left': self.d.drawString, 'center': self.d.drawCentredString, 'right': self.d.drawRightString}[align]
        draw(*self.xy(at), string)

    def stroke(self, points, color=INK, width=0.52):
        self.d.setStrokeColor(color)
        self.d.setLineWidth(width)
        for a, b in zip(points, points[1:]):
            self.d.line(*self.xy(a), *self.xy(b))

    def ring(self, p, radius, fill=False, color=INK):
        self.d.setStrokeColor(color)
        self.d.setFillColor(color)
        self.d.setLineWidth(0.5)
        self.d.circle(*self.xy(p), radius * MM, stroke=1, fill=int(fill))

    def line(self, net, *points):
        points = tuple(map(coord, points))
        for a, b in zip(points, points[1:]):
            if a != b:
                assert a[0] == b[0] or a[1] == b[1], (net, a, b)
                self.segments.append((net, a, b))

    def rectangle(self, x, y, w, h, color=INK):
        self.d.setStrokeColor(color)
        self.d.setLineWidth(0.62)
        self.d.rect(*self.xy((x, y + h)), w * MM, h * MM)

    def pin(self, ref, pin, pos):
        key = ref, str(pin)
        assert key not in self.pins, key
        self.pins[key] = coord(pos)
        return self.parts[ref]['pins'][key[1]]

    def label(self, net, pos, where='right'):
        self.tags.append((net, coord(pos)))
        x, y = pos
        if where == 'top':
            self.text((x, y - 1.4), net, 6.2, True, 'center', WIRE)
        elif where == 'left':
            self.text((x - 0.9, y - 0.9), net, 6.2, True, 'right', WIRE)
        else:
            self.text((x + 0.9, y - 0.9), net, 6.2, True, 'left', WIRE)

    def ground(self, pos, net='GND'):
        self.tags.append((net, coord(pos)))
        x, y = pos
        for offset, half in [(0, 1.65), (0.75, 1.05), (1.5, 0.52)]:
            self.stroke([(x - half, y + offset), (x + half, y + offset)], WIRE, 0.5)

    def no_connect(self, pos):
        x, y = pos
        self.stroke([(x - .65, y - .65), (x + .65, y + .65)])
        self.stroke([(x + .65, y - .65), (x - .65, y + .65)])

    def tail(self, net, *points, side='right'):
        self.line(net, *points)
        if net == 'GND':
            self.ground(points[-1])
        else:
            self.label(net, points[-1], side)

    def pair(self, ref, a, b, symbol, pins=('1', '2'), label=None, side='right', compact=False):
        assert (a[0] == b[0]) != (a[1] == b[1]), (ref, a, b)
        p = self.parts[ref]
        net_a, net_b = (self.pin(ref, pin, pos) for pin, pos in zip(pins, (a, b)))
        x, y = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        dx = (b[0] > a[0]) - (b[0] < a[0])
        dy = (b[1] > a[1]) - (b[1] < a[1])

        def point(u, v=0):
            return x + dx * u - dy * v, y + dy * u + dx * v

        def shape(*coords):
            self.stroke([point(*q) for q in coords])

        half = 2.9 if symbol in ('r', 'ntc') else 3.8 if symbol == 'l' else 2.2 if symbol == 'tvs' else 1.35
        assert (abs(a[0] - b[0]) + abs(a[1] - b[1])) / 2 >= half, ref
        self.line(net_a, a, point(-half))
        self.line(net_b, point(half), b)
        if symbol in ('r', 'ntc'):
            shape((-half,-.95),(half,-.95),(half,.95),(-half,.95),(-half,-.95))
            if symbol == 'ntc':
                shape((-2.3,1.9),(1.6,-1.7),(2.85,-1.7))
        elif symbol == 'c':
            shape((-half,0),(-.55,0))
            shape((half,0),(.55,0))
            for u in (-.55,.55):
                shape((u,-1.45),(u,1.45))
            if p.get('polarized'):
                xx, yy = point(-1.35,-1.5)
                self.text((xx, yy - .3), '+', 5.9, True, 'center')
        elif symbol in ('d', 'led', 'tvs'):
            if symbol == 'tvs':
                shape((-2.2,-1.4),(0,0),(-2.2,1.4),(-2.2,-1.4))
                shape((2.2,-1.4),(0,0),(2.2,1.4),(2.2,-1.4))
                shape((-.65,-1.85),(0,-1.4),(0,1.4),(.65,1.85))
            else:
                shape((-half,-1.45),(half,0),(-half,1.45),(-half,-1.45))
                shape((half,-1.5),(half,1.5))
            if symbol == 'led':
                for offset in (-.8,.95):
                    shape((offset,-1.9),(offset + 1.3,-3.45),(offset + .35,-3.4))
                    shape((offset + 1.3,-3.45),(offset + 1.3,-2.5))
        else:
            for i in range(4):
                xx = x - half + i * (half / 2)
                self.d.setStrokeColor(INK)
                self.d.setLineWidth(0.55)
                self.d.arc(*self.xy((xx,y + .95)), *self.xy((xx + half / 2,y - .95)), 0, 180)
        display = value(p) if label is None else label
        if dx:
            self.text((x, y - 2.0), f'{ref}  {display}' if compact else ref, 6.3, True, 'center')
            if display and not compact:
                self.text((x, y + 3.2), display, 5.85, False, 'center')
        else:
            x += 2.35 if side == 'right' else -2.35
            align = 'left' if side == 'right' else 'right'
            self.text((x, y - .4), ref, 6.3, True, align)
            if display:
                self.text((x, y + 2.2), display, 5.85, False, align)

    def cap(self, ref, a, b, **opts):
        self.pair(ref, a, b, 'c', **opts)

    def res(self, ref, a, b, **opts):
        self.pair(ref, a, b, 'r', **opts)

    def diode(self, ref, a, k):
        pins = self.parts[ref]['pins']
        pin_ids = ('A', 'K') if 'A' in pins else ('1', '3')
        self.pair(ref, a, k, 'd', pin_ids, '')
        for pin, net in pins.items():
            if net == 'NC':
                self.pins[(ref, pin)] = None

    def chip(self, ref, x, y, w, left, right, pitch=5.0, title=None):
        h = (max(len(left), len(right)) + 1) * pitch
        self.rectangle(x, y, w, h)
        self.text((x + w / 2, y - 1.8), title or ref, 7.3, True, 'center')
        result = {}
        for is_left, col in ((True, left), (False, right)):
            for row, (pin, name) in enumerate(col, 1):
                yy = y + row * pitch
                xx = x if is_left else x + w
                pin = str(pin)
                port = (xx - 2.1 if is_left else xx + 2.1, yy)
                net = self.pin(ref, pin, port)
                self.stroke([(xx, yy), port])
                label = f'{pin} {name}' if is_left else f'{name} {pin}'
                self.text((xx + 1 if is_left else xx - 1, yy + .72), label, 5.9, False, 'left' if is_left else 'right')
                result[pin] = port
                if net == 'NC':
                    self.no_connect(port)
        return result

    def triangle(self, ref, unit, x, y, plus, minus, output, oc=False):
        self.stroke([(x,y-4.5),(x,y+4.5),(x+10,y),(x,y-4.5)])
        p = {str(plus):(x-2.1,y-2), str(minus):(x-2.1,y+2), str(output):(x+12.1,y)}
        for pin, endpoint in p.items():
            self.pin(ref, pin, endpoint)
        self.stroke([p[str(plus)],(x,y-2)])
        self.stroke([p[str(minus)],(x,y+2)])
        self.stroke([(x+10,y),p[str(output)]])
        for pos, label in [((x+.8,y-1.55),'+'),((x+.8,y+2.55),'−'),((x+7,y+4),'OC' if oc else '')]:
            self.text(pos,label,5.8)
        for pos, label in [((x-1,y-2.8),plus),((x-1,y+4.15),minus),((x+11,y-1),output)]:
            self.text(pos,label,5.6,False,'center')
        self.text((x+4,y-5.65),ref+unit,6.8,True,'center')
        return tuple(p[str(pin)] for pin in (plus, minus, output))

    def fet(self, ref, x, y, direction='down', channel='N'):
        # Local coordinates put D above S and G on the left.
        def point(u, v):
            dx, dy = {'down':(u,v), 'right':(-v,-u), 'left':(v,-u)}[direction]
            return x+dx,y+dy
        pin_ids = ('1','3','2') if ref == 'Q5' else ('G','D','S')
        ports = [point(-5.5,0),point(2.2,-5.5),point(2.2,5.5)]
        for pin, p in zip(pin_ids, ports):
            self.pin(ref,pin,p)
        for line in [
            [(-5.5,0),(-1.25,0)], [(-1.25,-2.6),(-1.25,2.6)],
            [(0,-2.8),(0,-1.65)],[(0,-.65),(0,.65)],[(0,1.65),(0,2.8)],
            [(0,-2.2),(2.2,-2.2),(2.2,-5.5)],[(0,2.2),(2.2,2.2),(2.2,5.5)],
            [(0,0),(2.2,0),(2.2,2.2)],
            [(.9,-.65),(0,0),(.9,.65)] if channel == 'N' else [(0,-.65),(1.1,0),(0,.65)]
        ]:
            self.stroke([point(*p) for p in line])
        self.ring(point(2.2,2.2),.25,True)
        if direction == 'down':
            self.text((x+4.1,y-.75),ref,6.8,True)
            self.text((x+3.2,y-4.1),'D',5.7)
            self.text((x+3.2,y+4.1),'S',5.7)
        else:
            self.text((x,y-4.6),ref,6.8,True,'center')
            for p, name in zip(ports[1:],('D','S')):
                self.text((p[0],p[1]-1.25),name,5.5,False,'center')
        return ports

    def section(self, x, y, title):
        self.text((x,y),title,8.4,True,color=NOTE)

    def finish(self):
        numbered = {(ref,pin) for ref, part in self.parts.items() for pin in part['pins']}
        assert set(self.pins) == numbered, (sorted(numbered - self.pins.keys()), sorted(self.pins.keys() - numbered))
        by_net = defaultdict(set)
        for ref_pin, pos in self.pins.items():
            ref, pin = ref_pin
            net = self.parts[ref]['pins'][pin]
            if pos is not None and net != 'NC':
                by_net[net].add(pos)
        for net, p in self.tags:
            by_net[net].add(p)
        for net, a, b in self.segments:
            by_net[net].update((a,b))

        def on(p, a, b):
            return min(a[0],b[0]) <= p[0] <= max(a[0],b[0]) and min(a[1],b[1]) <= p[1] <= max(a[1],b[1])

        segments = defaultdict(list)
        point_nets = defaultdict(set)
        for net, points in by_net.items():
            for p in points:
                point_nets[p].add(net)
        conflicts = []
        for net, a, b in self.segments:
            segments[net].append((a,b))
            for p, nets in point_nets.items():
                if on(p,a,b) and nets != {net}:
                    conflicts.append((net,a,b,p,sorted(nets)))
        assert not conflicts, ('wire contacts',conflicts)

        labels = defaultdict(set)
        for net, p in self.tags:
            labels[net].add(p)
        dots, islands = [], []
        for net, points in by_net.items():
            edges = defaultdict(set)
            for a, b in segments[net]:
                contacts = sorted(p for p in points if on(p,a,b))
                for p,q in zip(contacts,contacts[1:]):
                    edges[p].add(q)
                    edges[q].add(p)
            for p in points:
                assert p in edges or p in labels[net], ('dangling',net,p)
                if len(edges[p]) > 2:
                    dots.append(p)
            seen = set()
            for p in points:
                if p in seen:
                    continue
                stack, group = [p], set()
                while stack:
                    q = stack.pop()
                    if q not in group:
                        group.add(q)
                        stack.extend(edges[q] - group)
                seen.update(group)
                if group != points and not group & labels[net]:
                    islands.append((net,sorted(group)))
        assert not islands, ('unlabeled islands',islands)
        covered = []
        for i, (label, l, t, r, b) in enumerate(self.text_bounds):
            assert 5 <= l < r <= 415 and 5 <= t < b <= 292, ('out of frame', label, l, t, r, b)
            for other, ll, tt, rr, bb in self.text_bounds[i+1:]:
                assert min(r,rr) - max(l,ll) <= .15 or min(b,bb) - max(t,tt) <= .15, ('label overlap',label,other)
            for net, a, z in self.segments:
                if a[0] == z[0]:
                    hit = l + .25 < a[0] < r - .25 and min(b,max(a[1],z[1])) - max(t,min(a[1],z[1])) > .35
                else:
                    hit = t + .2 < a[1] < b - .2 and min(r,max(a[0],z[0])) - max(l,min(a[0],z[0])) > .45
                if hit:
                    covered.append((label,net,a,z))
        assert not covered, ('wire crosses label',covered)
        for _, a, b in self.segments:
            self.stroke([a,b],WIRE,.52)
        for pos in dots:
            self.ring(pos,.32,True,WIRE)
        self.d.showPage()
        self.d.save()
        print(f'{len(self.parts)} components, {len(self.pins)} pins and {len(by_net)} nets verified.')


def bypass(s, ref, x, y, bottom, supply):
    s.cap(ref, (x,y), (x,bottom))
    s.label(supply,(x,y),'top')
    s.ground((x,bottom))


def power_unit(s, ref, positive, negative, decoupling, x, y, supply, caption=None):
    pp = (x+7.1,y+5)
    pn = (x+7.1,y+10)
    s.rectangle(x,y+1,5,13)
    s.text((x+2.5,y-.5),caption or ref,6.1,True,'center')
    for pin, port, row in [(positive,pp,5),(negative,pn,10)]:
        s.pin(ref,pin,port)
        s.stroke([(x+5,y+row),port])
        s.text((x+4,y+row+.6),pin,5.35,False,'right')
    s.line(supply,pp,(x+10,y+5),(x+10,y+2),(x+15,y+2))
    s.label(supply,(x+15,y+2),'top')
    s.line('GND',pn,(x+10,y+10),(x+10,y+15),(x+15,y+15))
    s.ground((x+15,y+15))
    s.cap(decoupling,(x+15,y+2),(x+15,y+15))


def draw_power(s):
    W, T, G = s.line, s.tail, s.ground
    s.section(9,24,'ZASILANIE WEJŚCIOWE')
    s.section(129,24,'PRZETWORNICA BOOST I ODŁĄCZENIE LED')
    s.section(346,24,'MODUŁ LED')
    j = s.chip('J1',8,26,10,[],[(1,'+'),(2,'−'),(3,'PWM')],8,' ')
    s.text((13,56),'J1',6.8,True,'center')
    g3,d3,s3=s.fet('Q3',49,36.2,'right')
    g4,d4,s4=s.fet('Q4',76,36.2,'left')
    W('VBAT',j['1'],s3)
    s.label('VBAT',(29,34),'top')
    T('GND',j['2'],(24,42),(24,46))
    T('PWM_WIRE',j['3'],(22,50),(22,67),(23.5,67))
    W('IDEAL_C',d3,d4)
    s.label('IDEAL_C',(63,34),'top')
    W('VIN',s4,(130,34))
    for ref,x,bottom in [('D5',29,61),('C70',38,72),('C71',61,61),('C74',89,61),('C75',104,61),('C76',123,61)]:
        if ref=='D5':
            s.pair(ref,(x,34),(x,bottom),'tvs',label='28 V')
        else:
            s.cap(ref,(x,34),(x,bottom),side='left' if ref=='C70' else 'right',
                  label='100 nF' if ref in ('C70','C71') else None)
        G((x,bottom))
    u=s.chip('U8',52,68,29,[(1,'DGATE'),(2,'A'),(3,'VSNS'),(4,'SW'),(5,'OV'),(6,'EN/UV'),(7,'GND')],
             [(8,'HGATE'),(9,'OUT'),(10,'VS'),(11,'CAP'),(12,'C'),('EP','RTN')],4.3,
             'U8  LM74800-Q1')
    W('DGATE',g3,(49,u['1'][1]),u['1'])
    W('HGATE',g4,(76,63),(86,63),(86,u['8'][1]),u['8'])
    T('VBAT',u['2'],(44,u['2'][1]),side='top')
    x=45
    for n in ['3','4','6']:
        W('IDEAL_C',u[n],(x,u[n][1]))
    W('IDEAL_C',(x,u['3'][1]),(x,104))
    s.label('IDEAL_C',(x,104),'left')
    W('INPUT_OV',u['5'],(39,u['5'][1]))
    s.res('R70',(39,76),(39,u['5'][1]),side='left')
    s.res('R71',(39,u['5'][1]),(39,99),side='left')
    T('IDEAL_C',(39,76),(39,73),(36,73),side='left')
    G((39,99))
    T('GND',u['7'],(49,u['7'][1]),(49,105))
    T('VIN',u['9'],(89,u['9'][1]))
    for n in ['10','12']:
        W('IDEAL_C',u[n],(93,u[n][1]))
    W('IDEAL_C',(93,u['10'][1]),(93,u['12'][1]))
    s.label('IDEAL_C',(93,u['10'][1]),'top')
    W('CP_CAP',u['11'],(105,u['11'][1]),(105,97))
    s.cap('C72',(105,97),(105,107))
    s.label('IDEAL_C',(105,107),'right')
    W('HGATE',(86,63),(115,63),(115,74))
    s.res('R72',(115,74),(115,84))
    s.cap('C73',(115,84),(115,97))
    G((115,97))
    s.text((55,105),'RTN U8: izolowane pole',6.1,color=NOTE)

    s.pair('L1',(130,34),(151,34),'l')
    W('SW_BOOST',(151,34),(180,34))
    s.diode('D4',(180,34),(197,34))
    W('BOOST_OUT',(197,34),(253,34))
    s.label('VIN',(130,34),'top')
    s.label('BOOST_OUT',(221,34),'top')
    s.label('SW_BOOST',(166.2,34),'top')
    for ref,x,b in [('C48',203,58),('C49',219,58),('C50',236,72)]:
        s.cap(ref,(x,34),(x,b),side='left' if ref=='C50' else 'right')
        G((x,b))
    g,d,src=s.fet('Q1',164,59)
    W('SW_BOOST',(166.2,34),d)
    s.res('R49',(137,59),g)
    s.label('GATE',(137,59),'left')
    W('Q1_G',g,(158.5,72))
    s.res('R50',(158.5,72),(158.5,87),side='left')
    W('SW_RETURN',src,(166.2,87),(158.5,87))
    s.res('R47',(166.2,87),(166.2,103),side='left')
    G((166.2,103))
    W('SW_RETURN',(166.2,80),(179,80))
    s.res('R48',(179,80),(194,80))
    W('IS',(194,80),(203,80))
    s.label('IS',(203,80))
    s.cap('C46',(199,80),(199,96))
    G((199,96))
    s.res('R45',(249,34),(249,62),side='left')
    s.res('R46',(249,62),(249,80),side='left')
    G((249,80))
    T('BOOST_OV',(249,62),(256,62))
    s.res('R51',(253,34),(274,34))
    g,d,src=s.fet('Q2',287,36.2,'right','P')
    W('LED_SENSE_N',(274,34),src)
    W('LED_SENSE_N',(274,34),(274,53))
    s.res('R54',g,(287,53),side='left')
    # R54 is gate-to-source; the lower pin routes back to the source line.
    W('LED_SENSE_N',(287,53),(274,53))
    T('PDRV',g,(295,41.7),(295,55),side='left')
    W('BOOST_OUT',(253,34),(253,87),(257,87))
    s.res('R52',(257,87),(268,87))
    W('LED_SENSE_N',(274,53),(274,70),(283,70),(283,79))
    s.res('R53',(283,79),(283,94))
    W('CSP',(268,87),(268,102))
    W('CSN',(283,94),(283,102))
    s.cap('C47',(268,102),(283,102))
    s.label('CSP',(268,87))
    s.label('CSN',(283,94))
    s.text((211,93),'R47, R51: pomiar Kelvina',6.2,color=NOTE)

    for j,x in [('J2',319),('J3',337)]:
        s.text((x,30),j,7,True,'center')
        for pin,yy in enumerate((34,40,46,52),1):
            s.pin(j,pin,(x,yy))
            s.ring((x,yy),.62,False)
            s.text((x,yy-1.35),pin,5.55,False,'center')
    W('LED_A',d,(337,34),(389,34))
    for net,yy in [('LED_K',40),('TS',46),('TS_RET',52)]:
        W(net,(319,yy),(337,yy))
    for name, yy in [('LED_A',34),('LED_K',40),('TS',46),('TS_RET',52)]:
        s.text((328, yy - 1.35), name, 5.6, False, 'center', WIRE)
    W('LED_K',(319,40),(299,40),(299,60))
    G((299,60),'LED_K')
    T('TS',(319,46),(303,46),(303,66),side='left')
    W('TS_RET',(319,52),(304.9,52),(304.9,73))
    G((304.9,73),'TS_RET')
    for i in range(1,9):
        s.pair('LED'+str(i),(389,34+8.2*(i-1)),(389,34+8.2*i),'led',('A','K'),'',side='right')
    W('LED_K',(337,40),(383,40),(383,28),(406,28),(406,99.6),(389,99.6))
    W('TS',(337,46),(365,46),(365,66))
    s.pair('NTC1',(365,66),(365,79),'ntc',label='100 kΩ')
    W('TS_RET',(337,52),(356,52),(356,83),(365,83),(365,79))
    s.text((346,92),'Cree XP-G4, 8 × HME3',6.2,True)
    s.text((346,95),'0,907 A w impulsie',6.0,color=NOTE)
    s.text((346,98),'Pola TH izolowane',6.0,color=NOTE)
    s.text((346,101),'Emitery na okręgu',6.0,color=NOTE)
    s.text((300,84),'Q2: G 1 / S 2 / D 3',6.0,color=NOTE)
    s.text((211,101),'Q1: S 1–3 / G 4 / D 5–8 + EP',6.0,color=NOTE)
    s.text((9,109),'Q3/Q4: S 1–3 / G 4 / pole D',6.0,color=NOTE)
    s.text((68,109),'C70, C71: 100 V',6.0,color=NOTE)


def draw_controller(s):
    W, T, G = s.line, s.tail, s.ground
    s.section(168,111,'STEROWNIK LED')
    u=s.chip('U1',169,118,58,
             [(1,'VIN'),(2,'VREF'),(5,'DM'),(6,'RT'),(11,'RAMP'),(8,'IMON'),(9,'IADJ'),(7,'COMP'),(10,'DIM'),(4,'SS'),(3,'FLT')],
             [(20,'VCC'),(19,'GATE'),(18,'IS'),(16,'SLOPE'),(15,'OV'),(14,'CSP'),(13,'CSN'),(12,'PDRV'),(17,'GND'),('EP','PAD')],
             5.4,'U1  TPS92692-Q1')
    y=u['1'][1]
    s.res('R40',(148,y),u['1'],compact=True)
    s.label('VIN',(148,y),'left')
    W('VIN_IC',u['1'],(166.9,117),(158,117),(158,112))
    s.cap('C40',(158,112),(149,112),compact=True)
    W('GND',(149,112),(149,115))
    G((149,115))
    for n,net in [('2','VREF5'),('9','IADJ'),('4','SS'),('3','RESTART_OK')]:
        pp=u[n]
        T(net,pp,(155 if n in ('4','3') else pp[0]-4,pp[1]),side='left')
    W('GND',u['5'],(163,u['5'][1]),(163,u['5'][1]+2))
    G((163,u['5'][1]+2))
    for n,ref,net,x in [('6','R41','RT_SET',149),('11','R42','RAMP_SET',149),('8','C45','IMON',149)]:
        yy=u[n][1]
        (s.cap if ref=='C45' else s.res)(ref,u[n],(x,yy),compact=True)
        W('GND',(x,yy),(x,yy+2))
        G((x,yy+2))
    yy=u['7'][1]
    W('COMP',u['7'],(160,yy),(160,196))
    s.res('R44',(160,196),(160,206))
    s.cap('C43',(160,206),(160,216))
    G((160,216))
    W('COMP',(160,196),(175,196))
    s.cap('C44',(175,196),(175,216))
    G((175,216))
    for n,net in [('20','VCC7V5'),('19','GATE'),('18','IS'),('15','BOOST_OV'),('14','CSP'),('13','CSN'),('12','PDRV')]:
        pp=u[n]
        T(net,pp,(pp[0]+3,pp[1]))
    yy=u['16'][1]
    s.res('R43',u['16'],(251,yy),compact=True)
    W('GND',(251,yy),(251,yy+2))
    G((251,yy+2))
    for n in ['17','EP']:
        pp=u[n]
        W('GND',pp,(237,pp[1]))
    W('GND',(237,u['17'][1]),(237,181))
    G((237,181))
    bypass(s,'C41',190,193,210,'VREF5')
    bypass(s,'C42',214,193,210,'VCC7V5')
    return u['10']


def draw_pwm(s, dim):
    W, T, G = s.line, s.tail, s.ground
    s.section(9,117,'ODBIORNIK PWM')
    s.diode('D1',(13,127),(26,127))
    s.label('VREF5',(13,127),'left')
    s.res('R1',(26,127),(45,127))
    W('PWM_WIRE',(45,127),(45,133),(16,133),(16,145))
    W('PWM_WIRE',(9,145),(21,145))
    T('PWM_WIRE',(9,145),(9,153))
    s.res('R2',(21,145),(34,145))
    W('PWM_CLAMP',(34,145),(43,145))
    s.res('R5',(43,145),(57,145))
    s.diode('D2',(38,161),(38,145))
    G((38,161))
    W('PWM_SENSE',(57,145),(82,145))
    s.res('R6',(57,145),(57,165),side='left')
    G((57,165))
    s.cap('C15',(69,145),(69,161))
    G((69,161))
    s.res('R8',(63,128),(63,145),side='left')
    s.label('VREF5',(63,128),'top')
    s.res('R7',(108,122),(78,122))
    W('PWM_SENSE',(78,122),(78,145))
    plus,minus,out=s.triangle('U7','',84.1,147,3,1,4,True)
    assert plus == (82.0,145)
    W('PWM_REF',minus,(80,149),(80,174))
    s.res('R36',(68,174),(80,174))
    s.label('VREF5',(68,174),'left')
    s.res('R37',(80,174),(92,174))
    W('GND',(92,174),(92,177))
    G((92,177))
    W('PWM_LOGIC',out,(112,147),(112,122),(108,122))
    s.res('R9',(103,131),(103,147),side='left')
    s.label('VREF5',(103,131),'top')
    power_unit(s,'U7',5,2,'C14',10,165,'VCC7V5')
    u=s.chip('U2',117,142,16,[(3,'A'),(6,'C'),(1,'B'),(2,'GND')],
             [(4,'Y'),(5,'VCC')],5,'U2  AND')
    W('PWM_LOGIC',(112,147),u['3'])
    T('FAULT_OK',u['6'],(108,152),side='left')
    for pin in ['1','2']:
        pp=u[pin]
        W('GND',pp,(112,pp[1]))
    W('GND',(112,157),(112,167))
    G((112,167))
    y=u['4'][1]
    s.res('R3',u['4'],(148,y))
    W('DIM',(148,y),(148,dim[1]),dim)
    vp=u['5']
    W('VREF5',vp,(139,152),(139,165))
    s.label('VREF5',(139,165))
    s.cap('C2',(139,165),(139,180))
    G((139,180))
    s.text((33,170),'D1/D2: A 1 / K 3 / NC 2',6.0,color=NOTE)
    s.text((40,175),'PWM domyślnie 1 kHz',6.0,color=NOTE)


def draw_retry(s):
    W, T, G = s.line, s.tail, s.ground
    s.section(264,111,'POWRÓT PO PRZERWIE SZEREGU')
    s.res('R60',(256,150),(269,150))
    s.label('BOOST_OUT',(256,150),'left')
    s.res('R66',(259,154),(259,172),side='left')
    W('BOOST_OUT',(256,150),(256,154),(259,154))
    G((259,172))
    s.res('R61',(269,150),(269,173))
    G((269,173))
    W('RETRY_SENSE',(269,150),(299,150),(299,146),(305,146))
    s.cap('C60',(282,150),(282,173))
    G((282,173))
    s.res('R62',(273,129),(287,129))
    s.label('VREF5',(273,129),'left')
    W('RETRY_REF',(287,129),(297,129),(297,142),(305,142))
    s.res('R64',(290,129),(290,145),side='left')
    G((290,145))
    s.res('R63',(321,119),(301,119))
    W('RETRY_REF',(301,119),(297,119),(297,129))
    plus,minus,out=s.triangle('U5','',307.1,144,1,3,4,True)
    assert plus == (305.0,142) and minus == (305.0,146)
    power_unit(s,'U5',5,2,'C61',293,168,'VCC7V5')
    W('RESTART_OK',out,(327,144),(327,119),(321,119))
    s.res('R65',(334,126),(334,144))
    s.label('VREF5',(334,126),'top')
    s.label('RESTART_OK',(327,134),'left')
    u=s.chip('U6',345,138,15,[(2,'A'),(1,'NC'),(3,'GND')],[(4,'Y'),(5,'VCC')],5,'U6  INV')
    W('RESTART_OK',(327,144),(339,144),(339,143),u['2'])
    W('GND',u['3'],(339,153),(339,161))
    G((339,161))
    T('VREF5',u['5'],(364,148),(364,166),side='left')
    bypass(s,'C62',348,170,185,'VREF5')
    g,d,src=s.fet('Q5',384,163)
    W('RETRY_HOLD',u['4'],(371,143),(371,163),g)
    s.res('R68',(371,163),(371,181),side='left')
    G((371,181))
    W('GND',src,(386.2,181))
    G((386.2,181))
    W('SS_SINK',d,(386.2,151),(399,151))
    s.res('R67',(400,135),(400,151),side='left')
    W('SS_SINK',(399,151),(400,151))
    W('SS',(400,135),(407,135),(407,153))
    s.label('SS',(400,135),'top')
    s.cap('C63',(407,153),(407,176),side='left')
    G((407,176))


def draw_thermal(s):
    W, T, G = s.line, s.tail, s.ground
    s.section(9,190,'POMIAR TEMPERATURY I OGRANICZENIE PRĄDU')
    s.res('R10',(17,195),(17,203),side='left')
    s.label('VREF5',(17,195),'top')
    W('TS',(17,203),(37,203))
    s.label('TS',(30,203),'top')
    s.cap('C8',(26,203),(26,221))
    G((26,221))
    p,n,o=s.triangle('U3','A',39.1,205,3,2,1)
    W('TS_BUF',o,(57,205),(57,215),(35,215),(35,207),n)
    s.res('R11',(57,205),(78,205))
    p,n,o=s.triangle('U3','B',104.1,207,5,6,7)
    W('OP_PLUS',(78,205),p)
    s.res('R12',(83,205),(83,221))
    G((83,221))

    s.res('R13',(30,229),(30,241),side='left')
    s.label('VREF5',(30,229),'top')
    s.res('R14',(30,241),(30,255),side='left')
    G((30,255))
    s.res('R15',(30,241),(58,241))
    W('OP_MINUS',(58,241),(96,241),(96,209),n)
    s.res('R16',(123,225),(96,225))
    W('SOFT_OUT',o,(123,207),(123,225))
    s.res('R17',(123,207),(136,207))
    s.diode('D3',(150,207),(136,207))
    s.res('R18',(150,184),(150,207),side='left')
    s.label('VREF5',(150,184),'top')
    W('IADJ',(150,207),(150,226),(140,226))
    s.label('IADJ',(140,226),'left')
    s.res('R19',(150,226),(150,246),side='left')
    G((150,246))
    W('IADJ',(150,226),(164,226))
    s.cap('C4',(164,226),(164,246))
    G((164,246))
    s.label('TS_BUF',(57,215),'right')
    power_unit(s,'U3',8,4,'C5',10,253,'VREF5','U3 P')
    power_unit(s,'U4',3,12,'C13',92,253,'VCC7V5','U4 P')
    s.text((38,248),'NTC  ·  ograniczanie ok. 70°C',6.2,color=NOTE)
    s.text((38,252),'Wyłączenie 83,5°C / powrót 74,6°C',6.2,color=NOTE)

    s.section(182,216,'ODCIĘCIE TERMICZNE I CZUJNIK')
    s.res('R20',(176,229),(187,229))
    s.label('TS_BUF',(176,229),'left')
    p,n,o=s.triangle('U4','A',215.1,231,5,4,2,True)
    W('OT_PLUS',(187,229),p)
    s.res('R21',(187,269),(187,229),side='left')
    s.res('R22',(190,220),(202,220))
    s.label('VREF5',(190,220),'left')
    W('OT_REF',(202,220),(202,233),n)
    s.res('R23',(196,233),(196,243),side='left')
    W('OT_REF',(196,233),(202,233))
    G((196,243))
    s.cap('C6',(207,233),(207,245))
    G((207,245))
    W('FAULT_OK',o,(239,231),(239,269))

    s.res('R24',(165,254),(177,254))
    s.label('VREF5',(165,254),'left')
    p,n,o=s.triangle('U4','B',215.1,256,7,6,1,True)
    W('OPEN_REF',(177,254),p)
    s.res('R25',(177,254),(177,267),side='left')
    G((177,267))
    s.cap('C7',(200,254),(200,267),side='left')
    G((200,267))
    T('TS',n,(209,258),side='left')
    W('FAULT_OK',o,(239,256))
    s.res('R4',(250,227),(250,244))
    s.label('VREF5',(250,227),'top')
    W('FAULT_OK',(250,244),(250,269))
    W('FAULT_OK',(250,254),(257,254))
    s.cap('C3',(257,254),(257,265),side='right')
    G((257,265))
    W('FAULT_OK',(187,269),(408,269))
    s.label('FAULT_OK',(224,269),'top')


def draw_monitor(s, x, high):
    W, G = s.line, s.ground
    a,b,f,top,bottom=('R26','R27','R30','R28','R29') if high else ('R31','R32','R33','R34','R35')
    sense,ref=('OV_SENSE','OV_REF') if high else ('UV_SENSE','UV_REF')
    cc,cr=('C9','C10') if high else ('C11','C12')
    s.section(x+1,195,'NADNAPIĘCIE VIN' if high else 'PODNAPIĘCIE VIN')
    s.res(a,(x+3,204),(x+18,204))
    s.label('VIN',(x+3,204),'top')
    s.res(b,(x+18,204),(x+33,204))
    W('GND',(x+33,204),(x+33,207))
    G((x+33,207))
    s.res(top,(x+3,224),(x+18,224))
    s.label('VREF5',(x+3,224),'top')
    s.res(bottom,(x+18,224),(x+33,224))
    W('GND',(x+33,224),(x+33,227))
    G((x+33,227))
    p,n,o=s.triangle('U4','C' if high else 'D',x+53.1,245,9 if high else 11,8 if high else 10,14 if high else 13,True)
    r,sense_pin=(p,n) if high else (n,p)
    W(sense,(x+18,204),(x+18,214),(x+45,214),(x+45,sense_pin[1]),sense_pin)
    s.cap(cc,(x+26,214),(x+26,220))
    G((x+26,220))
    W(ref,(x+18,224),(x+18,r[1]),r)
    s.cap(cr,(x+24,r[1]),(x+24,r[1]+11),side='left')
    G((x+24,r[1]+11))
    fb_net,fb_x,fb_y=(ref,x+38,r[1]) if high else (sense,x+45,sense_pin[1])
    W(fb_net,(fb_x,fb_y),(fb_x,260))
    s.res(f,(x+7,260),(fb_x,260))
    W('FAULT_OK',(x+7,260),(x+7,269))
    W('FAULT_OK',o,(x+69,245),(x+69,269))


def frame(s):
    s.rectangle(5,5,410,287,LIGHT)
    s.text((9,13),'HIGHBEAM  /  A1',13,True)
    s.text((54,13),'Schemat elektryczny lampy LED',10.0)
    s.text((411,13),'WERSJA ROBOCZA  ·  29.11.2026',7.3,True,'right',NOTE)
    s.stroke([(5,17),(415,17)],LIGHT,.55)
    s.stroke([(5,274),(415,274)],LIGHT,.55)
    s.text((9,279),'U1 TPS92692QPWPRQ1  ·  U2 SN74LVC1G97QDBVRQ1  ·  U3 TLV9002QDRQ1  ·  U4 TLV1704QPWRQ1  ·  U5 TLV1701QDBVRQ1',6.0)
    s.text((9,283),'U6 SN74LVC1G14DBVRQ1  ·  U7 TL331BQDBVRQ1  ·  U8 LM74800QDRRRQ1  ·  L1 XAL1080-223MED  ·  D1/D2 BAS116-Q  ·  D3 BAT54,215  ·  D4 STPS5L60S  ·  D5 TPSMC28CA-EVR',6.0)
    s.text((9,287),'Q1 CSD18543Q3A  ·  Q2 DMPH6250SQ-7  ·  Q3/Q4 SQJ402EP-T1_GE3  ·  Q5 BSS138AK-Q  ·  C48/C74 EEH-ZT1J470P  ·  C49/C50/C75/C76 CGA6N3X7R2A225K230AE',6.0)
    s.text((9,290.5),'LED1–LED8 XPGEWT-01-0000-00000HME3  ·  NTC1 NCU18WF104F6SRB  ·  Numery J1–J3 wg schematu, typy złączy do doboru.',6.0)
    s.stroke([(363,274),(363,292)],LIGHT,.55)
    s.text((410,282),'A3  /  ARKUSZ 1 Z 1',8.0,True,'right')
    s.text((410,288),'do odtworzenia w Fusion',6.6,False,'right',NOTE)


def main():
    s=Schematic(Path(sys.argv[1]))
    frame(s)
    draw_power(s)
    dim=draw_controller(s)
    draw_pwm(s,dim)
    draw_retry(s)
    draw_thermal(s)
    draw_monitor(s,264,True)
    draw_monitor(s,339,False)
    s.finish()


if __name__ == '__main__':
    main()
