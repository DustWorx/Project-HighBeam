import json
import math
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


repo, pdf = map(Path, sys.argv[1:])
pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
control = json.loads((repo / 'hardware/control-a1.json').read_text(encoding='utf8'))
thermal = json.loads((repo / 'hardware/thermal-a1.json').read_text(encoding='utf8'))
pwm = json.loads((repo / 'hardware/pwm-a1.json').read_text(encoding='utf8'))
retry = json.loads((repo / 'hardware/retry-a1.json').read_text(encoding='utf8'))
power = json.loads((repo / 'hardware/power-a1.json').read_text(encoding='utf8'))
input_stage = power['input']
boost = power['boost']
values = {p['ref']: p.get('value') for p in control['parts']}
values.update({name: component['ohm'] for name, component in thermal['parts_changed_in_control_a1'].items() if 'ohm' in component})
for block in (pwm, retry, input_stage, boost):
    values.update({name: component['ohm'] for name, component in block['parts'].items() if 'ohm' in component})
d = canvas.Canvas(str(pdf), pagesize=landscape(A3))
d.setTitle('Project HighBeam A1 - schemat elektryczny')
d.setAuthor('Project HighBeam')
scale = 72 / 25.4
ink, muted, net, rule = map(HexColor, ['#17252d', '#4c606e', '#145f54', '#bac9cf'])


def mm(value):
    return value * scale


def yy(value):
    return mm(297 - value)


def text(x, y, label, size=10, color=ink, bold=False, align='left'):
    d.setFillColor(color)
    d.setFont('Arial-Bold' if bold else 'Arial', size)
    draw = {'left': d.drawString, 'right': d.drawRightString, 'center': d.drawCentredString}[align]
    draw(mm(x), yy(y), label)


def wire(*points, color=ink):
    d.setStrokeColor(color)
    d.setLineWidth(0.85)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        d.line(mm(x1), yy(y1), mm(x2), yy(y2))


def box(x, y, width, height, color=rule):
    d.setStrokeColor(color)
    d.setLineWidth(0.65)
    d.rect(mm(x), yy(y + height), mm(width), mm(height))


def circle(x, y, radius, color=ink, fill=False):
    d.setStrokeColor(color)
    d.setFillColor(color)
    d.setLineWidth(0.75)
    d.circle(mm(x), yy(y), mm(radius), stroke=1, fill=int(fill))


def terminal(x, y, label, side='right'):
    circle(x, y, 0.85, net)
    shift = -2.5 if side == 'left' else 2.5
    text(x + shift, y + 1.15, label, 9, net, True, 'right' if side == 'left' else 'left')


def value(ref):
    v = values[ref]
    if v < 1:
        return f'{v * 1000:g} mΩ'
    pretty = (v / 1e6, 'MΩ') if v >= 1e6 else (v / 1e3, 'kΩ') if v >= 1e3 else (v, 'Ω')
    return f'{pretty[0]:g}'.replace('.', ',') + ' ' + pretty[1]


def resistor(x1, x2, y, ref, label=None):
    center = (x1 + x2) / 2
    wire((x1, y), (center - 5, y))
    box(center - 5, y - 1.6, 10, 3.2, ink)
    wire((center + 5, y), (x2, y))
    text(center, y - 3.1, ref, 9, bold=True, align='center')
    text(center, y + 5.4, label or value(ref), 9, align='center')


def diode(x1, x2, y, ref, light=False, reverse=False):
    center = (x1 + x2) / 2
    x = -1 if reverse else 1
    wire((x1, y), (center - 3, y))
    wire((center + 3, y), (x2, y))
    wire((center - x * 3, y - 2.8), (center + x * 2.5, y), (center - x * 3, y + 2.8), (center - x * 3, y - 2.8))
    wire((center + x * 3, y - 3), (center + x * 3, y + 3))
    if light:
        for shift in [-2, 2]:
            xx = center + shift
            wire((xx, y - 4.4), (xx + 4, y - 8.4), (xx + 1.7, y - 8.4))
            wire((xx + 4, y - 8.4), (xx + 4, y - 6.1))
    text(center, y + 8, ref, 10, bold=True, align='center')
    text(center - 5.5, y - 2.4, 'K' if reverse else 'A', 8, muted, align='center')
    text(center + 5.5, y - 2.4, 'A' if reverse else 'K', 8, muted, align='center')


def link_resistor(x, y, ref, left, right):
    terminal(x + 36, y, left, 'left')
    resistor(x + 36, x + 71, y, ref)
    terminal(x + 71, y, right)


def link_cap(x, y, ref, label, left, right, polarized=False):
    terminal(x + 36, y, left, 'left')
    wire((x + 36, y), (x + 51, y))
    wire((x + 51, y - 2.5), (x + 51, y + 2.5))
    wire((x + 55, y - 2.5), (x + 55, y + 2.5))
    wire((x + 55, y), (x + 71, y))
    terminal(x + 71, y, right)
    text(x + 53, y - 3.8, ref, 9, bold=True, align='center')
    text(x + 53, y + 5.6, label, 9, align='center')
    if polarized:
        text(x + 48, y - 1.8, '+', 8, align='right')


def amp(x, y, ref, name, pin_plus, pin_minus, pin_out, plus, minus, output, oc=False):
    wire((x, y - 10), (x, y + 10), (x + 22, y), (x, y - 10))
    for sign, dy, pin, node in [('+', -5, pin_plus, plus), ('−', 5, pin_minus, minus)]:
        terminal(x - 16, y + dy, node, 'left')
        wire((x - 16, y + dy), (x, y + dy))
        text(x - 2.5, y + dy - 0.8, pin, 8, align='right')
        text(x + 2, y + dy + 1, sign, 9)
    wire((x + 22, y), (x + 33, y))
    terminal(x + 33, y, output)
    text(x + 26, y - 1.6, pin_out, 8)
    text(x + 10, y - 12.5, ref, 10, bold=True, align='center')
    text(x + 10, y + 15, name + (' · OC' if oc else ''), 8.5, muted, align='center')


def heading(page, title, description):
    text(12, 13, 'HIGHBEAM  /  A1', 11, net, True)
    text(408, 13, 'WERSJA ROBOCZA  /  2026-11-29', 9, muted, True, 'right')
    text(12, 26, title, 24, bold=True)
    text(12, 34, description, 10, muted)
    wire((12, 38), (408, 38), color=rule)
    wire((12, 280), (408, 280), color=rule)
    text(12, 287, 'Schemat referencyjny do Fusion Electronics', 9, muted)
    text(408, 287, f'Arkusz {page}/8  ·  A3', 9, muted, align='right')


def panel(x, y, w, h, title):
    box(x, y, w, h)
    text(x + 5, y + 8, title, 12, bold=True)


heading(1, 'Moduł LED', '8 × Cree XLamp XP-G4  ·  XPGEWT-01-0000-00000HME3  ·  5000 K  ·  CRI ≥ 80')
panel(12, 44, 396, 68, 'Szereg LED1–LED8')
terminal(45, 77, 'LED_A', 'left')
terminal(371, 77, 'LED_K')
for i in range(8):
    x1 = 45 + i * 40.75
    diode(x1, x1 + 40.75, 77, f'LED{i + 1}', light=True)
text(17, 102, 'Prąd nominalny w impulsie 0,907 A. Pole termiczne każdego emitera jest elektrycznie neutralne.', 10, muted)

panel(12, 120, 192, 106, 'Połączenie modułu z driverem')
text(18, 139, 'J2 (driver) ↔ J3 (moduł LED)', 11, net, True)
for i, (signal, role) in enumerate([('LED_A', 'Anoda szeregu'), ('LED_K', 'Katoda szeregu'), ('TS', 'Sygnał czujnika'), ('TS_RET', 'Osobny powrót czujnika')], 1):
    y = 141 + 11 * i
    wire((18, y + 3), (198, y + 3), color=rule)
    text(20, y, str(i), 10, bold=True)
    text(37, y, signal, 10, net, True)
    text(90, y, role, 10)
text(18, 202, 'Numery funkcjonalne. Typ złącza do doboru.', 10, muted)
text(18, 211, 'TS_RET połącz z GND przy wejściu analogowym drivera.', 10, muted)

panel(212, 120, 196, 106, 'Czujnik i rozmieszczenie')
terminal(256, 156, 'TS', 'left')
resistor(256, 307, 156, 'NTC1', '100 kΩ @ 25°C')
wire((276, 159), (282, 153), (285, 153))
terminal(307, 156, 'TS_RET')
text(218, 178, 'Murata NCU18WF104F6SRB', 10, bold=True)
text(218, 188, 'NTC po stronie LED, blisko pola', 10, muted)
text(218, 194, 'lutowniczego w najcieplejszym rejonie.', 10, muted)
circle(368, 170, 23, rule)
for i in range(8):
    a = 2 * math.pi * i / 8
    circle(368 + 23 * math.sin(a), 170 - 23 * math.cos(a), 2.1, net, True)
text(369, 207, 'Widok od przodu', 9, muted, align='center')
text(369, 214, 'Średnica do ustalenia', 9, muted, align='center')

text(12, 243, 'Uwagi do odtworzenia', 12, bold=True)
text(12, 251, 'W bibliotece LED użyj oznaczeń A, K i osobnego pola TH. Wzór pól przyjmij z aktualnej karty Cree XP-G4.', 10)
text(12, 258, 'Prowadź powrót TS_RET osobno od LED_K także na module LED. Łączenie z GND odbywa się na driverze.', 10)
text(12, 265, 'Okrąg przedstawia wymaganie rozmieszczenia emiterów. Pokazany rozstaw jest poglądowy.', 10, muted)
d.showPage()

heading(2, 'Ograniczanie termiczne i awaryjne wyłączenie', 'Termika A1. Wejście PWM: arkusz 3. Pozostałe kanały U4: arkusz 8.')
panel(12, 44, 194, 64, 'Pomiar NTC i bufor')
link_resistor(15, 69, 'R10', 'VREF5', 'TS')
link_cap(15, 88, 'C8', '10 nF', 'TS', 'GND')
amp(133, 75, 'U3A', 'TLV9002-Q1', '3', '2', '1', 'TS', 'TS_BUF', 'TS_BUF')

panel(212, 44, 196, 64, 'Wzmacniacz ograniczania prądu')
for x, y, ref, left, right in [(215, 64, 'R11', 'TS_BUF', 'OP_PLUS'), (215, 82, 'R12', 'OP_PLUS', 'GND'), (215, 100, 'R15', 'SOFT_REF', 'OP_MINUS')]:
    link_resistor(x, y, ref, left, right)
amp(341, 76, 'U3B', 'TLV9002-Q1', '5', '6', '7', 'OP_PLUS', 'OP_MINUS', 'SOFT_OUT')
link_resistor(303, 100, 'R16', 'OP_MINUS', 'SOFT_OUT')

panel(12, 113, 194, 64, 'Odniesienie i ogranicznik IADJ')
for x, y, ref, left, right in [(15, 135, 'R13', 'VREF5', 'SOFT_REF'), (15, 153, 'R14', 'SOFT_REF', 'GND'), (112, 135, 'R18', 'VREF5', 'IADJ'), (112, 153, 'R19', 'IADJ', 'GND')]:
    link_resistor(x, y, ref, left, right)
terminal(49, 167, 'SOFT_OUT', 'left')
resistor(49, 75, 167, 'R17')
diode(75, 103, 167, 'D3', reverse=True)
terminal(103, 167, 'IADJ')
link_cap(112, 169, 'C4', '10 nF', 'IADJ', 'GND')

panel(212, 113, 196, 64, 'Wyłączenie przy przegrzaniu lub zwarciu TS')
for x, y, ref, left, right in [(215, 133, 'R20', 'TS_BUF', 'OT_PLUS'), (215, 151, 'R21', 'FAULT_OK', 'OT_PLUS'), (215, 169, 'R22', 'VREF5', 'OT_REF'), (305, 169, 'R23', 'OT_REF', 'GND')]:
    link_resistor(x, y, ref, left, right)
amp(341, 134, 'U4A', 'TLV1704-Q1', '5', '4', '2', 'OT_PLUS', 'OT_REF', 'FAULT_OK', oc=True)
link_cap(305, 156, 'C6', '1 nF', 'OT_REF', 'GND')

panel(12, 182, 194, 64, 'Wykrycie przerwy czujnika')
link_resistor(15, 207, 'R24', 'VREF5', 'OPEN_REF')
link_resistor(15, 225, 'R25', 'OPEN_REF', 'GND')
amp(133, 216, 'U4B', 'TLV1704-Q1', '7', '6', '1', 'OPEN_REF', 'TS', 'FAULT_OK', oc=True)
link_cap(15, 238, 'C7', '1 nF', 'OPEN_REF', 'GND')

panel(212, 182, 196, 64, 'Zasilanie układów i wspólna linia FAULT_OK')
link_cap(215, 205, 'C5', '100 nF', 'VREF5', 'GND')
link_cap(215, 223, 'C13', '100 nF', 'VCC7V5', 'GND')
text(218, 237, 'U3 pin 8 → VREF5, pin 4 → GND', 9, muted)
text(218, 242, 'U4 pin 3 → VCC7V5, pin 12 → GND', 9, muted)
link_resistor(304, 205, 'R4', 'VREF5', 'FAULT_OK')
link_cap(304, 224, 'C3', '100 pF', 'FAULT_OK', 'GND')
text(307, 237, 'OC oznacza wyjście otwartego kolektora.', 9, muted)
text(307, 242, 'Piny U4C/U4D są częścią ochrony zasilania.', 9, muted)

text(12, 257, 'Nastawy prototypu  ·  początek ograniczania ok. 70°C  ·  wyłączenie 83,5°C  ·  powrót 74,6°C', 11, bold=True)
text(12, 265, 'Temperatury nominalne czujnika NTC. Na prototypie zmierz temperatury czujnika i pól lutowniczych LED.', 10, muted)
text(12, 272, 'U3: TLV9002QDRQ1. U4: TLV1704QPWRQ1. D3: BAT54,215. Rezystory toru pomiarowego 0,1%.', 9, muted)
d.showPage()


def network(x, y, block, ref):
    part = block['parts'][ref]
    if 'ohm' in part:
        rating = part.get('minimum_rated_w')
        if rating is None:
            link_resistor(x, y, ref, part['from'], part['to'])
            return
        a, b = x + 36, x + 71
        terminal(a, y, part['from'], 'left')
        resistor(a, b, y, ref, value(ref) + f' / ≥{rating:g} W'.replace('.', ','))
        terminal(b, y, part['to'])
    else:
        cap = part['f']
        label = f'{cap * 1e6:g} µF' if cap >= 1e-6 else f'{cap * 1e9:g} nF' if cap >= 1e-9 else f'{cap * 1e12:g} pF'
        if 'volts' in part:
            label += f' / {part["volts"]} V'
        if part.get('stuff') == 'DNP':
            label += ' (DNP)'
        link_cap(x, y, ref, label.replace('.', ','), part['from'], part['to'], part.get('polarized', False))


def single_diode(x, y, ref):
    p = pwm['parts'][ref]['pins']
    terminal(x + 36, y, p['1'], 'left')
    diode(x + 36, x + 71, y, ref)
    terminal(x + 71, y, p['3'])


def gate_pin(x, y, pin, signal, side):
    if side == 'left':
        wire((x - 16, y), (x, y))
        text(x + 2, y + 1.2, pin, 9)
        terminal(x - 16, y, signal, 'left')
    else:
        wire((x, y), (x + 12, y))
        text(x - 2, y + 1.2, pin, 9, align='right')
        terminal(x + 12, y, signal)


def tvs(x1, x2, y, ref, left, right):
    center = (x1 + x2) / 2
    terminal(x1, y, left, 'left')
    terminal(x2, y, right)
    wire((x1, y), (center - 6, y))
    wire((center + 6, y), (x2, y))
    wire((center - 6, y - 2.5), (center, y), (center - 6, y + 2.5), (center - 6, y - 2.5))
    wire((center + 6, y - 2.5), (center, y), (center + 6, y + 2.5), (center + 6, y - 2.5))
    wire((center - 1.5, y - 4), (center, y - 3), (center, y + 3), (center + 1.5, y + 4))
    text(center, y - 6, ref, 9, bold=True, align='center')


heading(3, 'Wejście PWM i priorytet zabezpieczeń', 'Sterowanie otwartym drenem. Podciąganie po stronie lampy. Wyjście DIM pracuje w logice aktywnej wysokim stanem.')
panel(12, 44, 194, 68, 'Podciąganie przewodu i ograniczenie prądu wejścia')
single_diode(15, 68, 'D1')
network(15, 92, pwm, 'R1')
network(108, 68, pwm, 'R2')
network(108, 92, pwm, 'R5')
text(17, 104, 'PWM_WIRE prowadzi do styku PWM złącza zewnętrznego.', 9, muted)

panel(212, 44, 196, 68, 'Polaryzacja, filtr i histereza')
network(215, 64, pwm, 'R6')
network(215, 83, pwm, 'C15')
single_diode(215, 101, 'D2')
network(304, 64, pwm, 'R7')
network(304, 83, pwm, 'R8')
text(320, 102, 'D1, D2: BAS116-Q · A = 1, K = 3, pin 2 NC.', 9, muted)

panel(12, 119, 194, 73, 'Komparator odbiornika')
network(15, 139, pwm, 'R36')
network(15, 162, pwm, 'R37')
network(15, 182, pwm, 'R9')
p = pwm['parts']['U7']['pins']
amp(132, 151, 'U7', 'TL331B-Q1', '3', '1', '4', p['3'], p['1'], p['4'], oc=True)
text(116, 176, 'U7 pin 5 → VCC7V5, pin 2 → GND', 9, muted)
text(116, 182, 'MPN TL331BQDBVRQ1', 9, muted)

panel(212, 119, 196, 73, 'Bramka zezwolenia na świecenie')
box(303, 138, 42, 36, ink)
text(324, 135, 'U2  ·  AND', 10, bold=True, align='center')
gate_pin(303, 145, '3  A', 'PWM_LOGIC', 'left')
gate_pin(303, 156, '6  C', 'FAULT_OK', 'left')
gate_pin(303, 167, '1  B', 'GND', 'left')
wire((345, 155), (351, 155))
text(343, 156.2, 'Y  4', 9, align='right')
circle(351, 155, 0.85, net)
text(361, 164.5, 'DIM_OUT', 8.5, net, True, 'center')
resistor(351, 385, 155, 'R3')
terminal(385, 155, 'DIM')
text(218, 182, 'U2 pin 5 → VREF5, pin 2 → GND  ·  MPN SN74LVC1G97QDBVRQ1', 9, muted)
text(218, 187, 'DIM → TPS92692-Q1 pin 10. Tryb PWM z rezystorem RAMP 249 kΩ na arkuszu drivera.', 9, muted)

panel(12, 199, 194, 63, 'Odsprzęganie lokalne')
link_cap(15, 219, 'C2', '100 nF', 'VREF5', 'GND')
network(15, 239, pwm, 'C14')
text(110, 220, 'C2 przy U2', 9, muted)
text(110, 240, 'C14 przy U7', 9, muted)
text(17, 253, 'Linia FAULT_OK ma podciąganie R4 na arkuszu 2.', 9, muted)

panel(212, 199, 196, 63, 'Polecenia na zacisku lampy')
for y, left, right in [(220, 'ECU zwiera PWM do masy', 'LED wyłączone'), (231, 'ECU zwalnia linię', 'LED włączone'), (242, 'Przerwa przewodu PWM', 'Żądanie pełnej jasności'), (253, 'FAULT_OK w stanie niskim', 'LED wyłączone niezależnie od PWM')]:
    text(218, y, left, 9, muted)
    text(315, y, right, 9, bold=True)
text(12, 272, 'Sprawdzenie na prototypie obejmuje czasy impulsów LED, stan po rozruchu i wymuszenie FAULT_OK przy zwolnionym PWM.', 9, muted)
d.showPage()

heading(4, 'Powrót po przerwie szeregu LED', 'Blokada rozruchu podczas rozładowywania kondensatora wyjściowego. Dzielnik OVP: arkusz 6.')
panel(12, 44, 194, 68, 'Pomiar i rozładowanie BOOST_OUT')
network(15, 64, retry, 'R60')
network(15, 82, retry, 'R61')
network(15, 100, retry, 'C60')
network(110, 64, retry, 'R66')
text(114, 83, 'Punkt pomiaru bezpośrednio przy COUT,', 9, muted)
text(114, 89, 'przed szeregowym MOSFET-em LED.', 9, muted)

panel(212, 44, 196, 68, 'Odniesienie, histereza i podciąganie')
network(215, 67, retry, 'R62')
network(215, 92, retry, 'R63')
network(306, 67, retry, 'R64')
network(306, 92, retry, 'R65')
text(217, 105, 'RESTART_OK jest linią otwartego drenu wspólną dla U5 i wyjścia FLT sterownika.', 9, muted)

panel(12, 119, 194, 73, 'Podtrzymanie blokady przez U5')
p = retry['parts']['U5']['pins']
amp(123, 151, 'U5', 'TLV1701-Q1', '1', '3', '4', p['1'], p['3'], p['4'], oc=True)
network(15, 180, retry, 'C61')
text(108, 177, 'U5 pin 5 → VCC7V5, pin 2 → GND', 9, muted)
text(108, 183, 'RESTART_OK → TPS92692-Q1 pin 3 (FLT)', 9, muted)

panel(212, 119, 196, 73, 'Odwrócenie sygnału blokady')
p = retry['parts']['U6']['pins']
wire((306, 140), (306, 161), (326, 150.5), (306, 140))
circle(327.5, 150.5, 1.5)
wire((290, 150.5), (306, 150.5))
wire((329, 150.5), (346, 150.5))
terminal(290, 150.5, p['2'], 'left')
terminal(346, 150.5, p['4'])
text(303, 148.7, '2', 8, align='right')
text(337, 148.6, '4', 8)
text(316, 135, 'U6', 10, bold=True, align='center')
network(215, 179, retry, 'C62')
text(315, 176, 'U6 pin 5 → VREF5, pin 3 → GND', 9, muted)
text(315, 182, 'U6 pin 1 → NC', 9, muted)

panel(12, 199, 194, 63, 'Klucz rozładowujący kondensator soft startu')
network(15, 222, retry, 'R68')
text(17, 247, 'Q5: BSS138AK-Q', 9, muted)
p = retry['parts']['Q5']['pins']
wire((115, 235), (133, 235))
wire((133, 229), (133, 241))
for yy0, yy1 in [(227, 231), (233, 237), (239, 243)]:
    wire((137, yy0), (137, yy1))
wire((137, 229), (145, 229), (145, 218), (159, 218))
wire((137, 241), (145, 241), (145, 251), (159, 251))
wire((137, 235), (145, 235), (145, 241))
wire((139, 233.3), (137, 235), (139, 236.7))
circle(145, 241, 0.55, ink, True)
terminal(115, 235, p['1'], 'left')
terminal(159, 218, p['3'])
terminal(159, 251, p['2'])
text(119, 233, '1 G', 8)
text(151, 216.1, '3 D', 8)
text(151, 249.1, '2 S', 8)
text(145, 214, 'Q5', 10, bold=True, align='center')

panel(212, 199, 196, 63, 'Połączenie z wejściem SS sterownika')
network(215, 220, retry, 'R67')
network(215, 240, retry, 'C63')
text(310, 220, 'SS → TPS92692-Q1 pin 4', 10, net, True)
text(310, 234, 'Próg zwolnienia ok. 18,3 V nominalnie.', 9, muted)
text(310, 241, 'Model rozładowania COUT: 0,17–0,74 s.', 9, muted)
text(310, 248, 'Czas pełnego powrotu do pomiaru.', 9, muted)
text(12, 272, 'U5: TLV1701QDBVRQ1. U6: SN74LVC1G14DBVRQ1. Na prototypie zmierz prąd przy ponownym dołączeniu LED.', 9, muted)
d.showPage()


def bank(x, y, w, ref, block, names, numbers, spacing=9):
    part = block['parts'][ref]
    rows = len(numbers)
    box(x, y, w, spacing * (rows + 1), ink)
    text(x + w / 2, y - 3, ref + '  ·  ' + part['mpn'], 10, bold=True, align='center')
    for row, number in enumerate(numbers, 1):
        gate_pin(x, y + spacing * row, f'{number}  {names[number]}', part['pins'][number], 'left')


def mosfet(x, y, ref, part, channel='N'):
    p = part['pins']
    wire((x - 25, y), (x - 4, y))
    wire((x - 4, y - 6), (x - 4, y + 6))
    for dy in (-6, 0, 6):
        wire((x, y + dy - 2), (x, y + dy + 2))
    wire((x, y - 6), (x + 8, y - 6), (x + 8, y - 15), (x + 23, y - 15))
    wire((x, y + 6), (x + 8, y + 6), (x + 8, y + 15), (x + 23, y + 15))
    wire((x, y), (x + 8, y), (x + 8, y + 6))
    circle(x + 8, y + 6, 0.6, ink, True)
    dx = 0 if channel == 'N' else 5
    other = 5 - dx
    wire((x + other, y - 1.7), (x + dx, y), (x + other, y + 1.7))
    terminal(x - 25, y, p['G'], 'left')
    terminal(x + 23, y - 15, p['D'])
    terminal(x + 23, y + 15, p['S'])
    text(x - 8, y - 2, 'G', 8)
    text(x + 13, y - 17, 'D', 8)
    text(x + 13, y + 13, 'S', 8)
    text(x - 18, y - 14, ref + '  ·  ' + channel, 10, bold=True)


heading(5, 'Ochrona zasilania i złącze lampy', 'Niezależne odcięcie toru mocy za złączem. Założenie robocze na zaciskach lampy 9–16 V DC.')
panel(12, 44, 194, 79, 'Złącze J1 i wejściowy TVS')
for pin, name in input_stage['parts']['J1']['pins'].items():
    row = 63 + int(pin) * 10
    text(20, row, pin, 10, bold=True)
    terminal(35, row - 1, name)
    text(78, row, {'1': 'Plus zasilania', '2': 'Masa lampy', '3': 'Sterowanie PWM'}[pin], 9, muted)
text(20, 112, 'Numery funkcjonalne. Obudowa złącza do doboru.', 9, muted)
network(104, 72, input_stage, 'C70')
tvs(136, 181, 93, 'D5', 'VBAT', 'GND')
text(135, 102, 'TPSMC28CA-EVR · dwukierunkowy', 9, muted)

panel(212, 44, 196, 79, 'Q3 i Q4 ze wspólnym drenem IDEAL_C')
mosfet(268, 85, 'Q3', input_stage['parts']['Q3'])
mosfet(350, 85, 'Q4', input_stage['parts']['Q4'])
text(218, 114, 'Oba SQJ402EP-T1_GE3 · S 1–3, G 4, pole D', 9, muted)

panel(12, 130, 194, 125, 'Sterownik zabezpieczenia')
pin_names = {'1': 'DGATE', '2': 'A', '3': 'VSNS', '4': 'SW', '5': 'OV', '6': 'EN/UVLO', '7': 'GND', '8': 'HGATE', '9': 'OUT', '10': 'VS', '11': 'CAP', '12': 'C', 'EP': 'RTN'}
bank(75, 155, 34, 'U8', input_stage, pin_names, ('1','2','3','4','5','6','7'), 10)
bank(165, 155, 34, 'U8', input_stage, pin_names, ('8','9','10','11','12','EP'), 10)
text(20, 244, 'Pole EP/RTN przylutuj do odizolowanego pola PCB.', 9, muted)
text(20, 250, 'Pozostaw EP/RTN bez połączenia elektrycznego.', 9, muted)

panel(212, 130, 196, 125, 'Próg, rozruch i kondensatory')
for x, refs in [(215, ('R70','R71','R72','C73','C71')), (310, ('C72','C74','C75','C76'))]:
    for row, ref in enumerate(refs):
        network(x, 155 + 18 * row, input_stage, ref)
text(222, 245, 'Odcięcie 18,87 V, powrót 17,32 V nominalnie na IDEAL_C.', 9, muted)
text(12, 267, 'C74: EEH-ZT1J470P. C75/C76: CGA6N3X7R2A225K230AE. VIN oznacza wyjście zabezpieczenia do boost.', 9, muted)
text(12, 273, 'Sprawdź przepięcie na VIN oraz prąd ładowania C74 i C48 po wpięciu i ponownym załączeniu Q4.', 9, muted)
d.showPage()

heading(6, 'Przetwornica boost i wyjście LED', 'Osiem emiterów w szeregu. Wartości wyjściowe do prób: około 0,91 A i 390 kHz częstotliwości przełączania.')
panel(12, 44, 194, 93, 'Dławik, prostownik i klucz główny')
terminal(43, 68, 'VIN', 'left')
wire((43, 68), (54, 68))
d.setStrokeColor(ink)
d.setLineWidth(0.85)
for i in range(4):
    x = 54 + 4 * i
    d.arc(mm(x), yy(70), mm(x + 4), yy(66), 0, 180)
wire((70, 68), (99, 68))
wire((85, 68), (85, 58))
circle(85, 68, 0.6, ink, True)
terminal(85, 58, 'SW_BOOST')
diode(99, 139, 68, 'D4')
terminal(139, 68, 'BOOST_OUT')
text(62, 61, 'L1', 9, bold=True, align='center')
text(62, 76, '22 µH', 9, align='center')
mosfet(111, 106, 'Q1', boost['parts']['Q1'])
text(17, 131, 'L1 XAL1080-223MED · D4 STPS5L60S · Q1 CSD18543Q3A', 9, muted)

panel(212, 44, 196, 93, 'Pomiar prądu klucza i sterowanie bramką')
for x, y, ref in [(214, 65, 'R47'), (214, 88, 'R48'), (214, 111, 'C46'), (307, 65, 'R49'), (307, 88, 'R50')]:
    network(x, y, boost, ref)
text(310, 112, 'R47 → pomiar Kelvina IS/GND.', 9, muted)
text(310, 120, 'Q1 S 1–3, G 4, D 5–8 + pole.', 9, muted)
text(310, 128, 'R47 i R51: 1%, obudowa wg mocy.', 9, muted)

panel(12, 144, 194, 110, 'Pomiar prądu LED i szeregowy klucz PWM')
for x, y, ref in [(16, 168, 'R51'), (16, 187, 'R52'), (16, 206, 'R53'), (16, 225, 'C47'), (103, 236, 'R54')]:
    network(x, y, boost, ref)
mosfet(135, 195, 'Q2', boost['parts']['Q2'], 'P')
text(20, 246, 'Q2 DMPH6250SQ-7 · G 1, S 2, D 3', 9, muted)
text(113, 246, 'R51 → pomiar Kelvina CSP/CSN.', 9, muted)

panel(212, 144, 196, 110, 'Kondensator wyjściowy i OVP')
for x, y, ref in [(215, 169, 'C48'), (215, 189, 'C49'), (215, 209, 'C50'), (309, 169, 'R45'), (309, 189, 'R46')]:
    network(x, y, boost, ref)
text(222, 227, 'C48: EEH-ZT1J470P. C49/C50: CGA6N3X7R2A225K230AE.', 9, muted)
text(222, 234, 'BOOST_OV → U1 pin 15. R66 i pomiar dla powrotu: arkusz 4.', 9, muted)
text(222, 241, 'LED_K wraca do masy mocy. TS_RET do masy analogowej.', 9, muted)
text(12, 268, 'Do sprawdzenia przed zwolnieniem: prąd dławika przy zboczach PWM oraz energia COUT przy zwarciu i powrocie LED.', 9, muted)
text(12, 274, 'C47 DNP przy pierwszej obsadzie. Pętle Q1–D4–C49/C50 prowadź możliwie krótko.', 9, muted)
d.showPage()

heading(7, 'Kontroler prądu LED TPS92692-Q1', 'Przypisanie pinów i elementy konfigurujące. Piny powtarzające nazwę sieci łączą się z tak samo opisanymi węzłami pozostałych arkuszy.')
panel(12, 44, 194, 163, 'U1 · obudowa PWP / HTSSOP-20')
pin_names = dict(zip(map(str, range(1, 21)), (
    'VIN','VREF','FLT','SS','DM','RT','COMP','IMON','IADJ','DIM/PWM','RAMP','PDRV',
    'CSN','CSP','OV','SLOPE','GND','IS','GATE','VCC')))
pin_names['EP'] = 'PowerPAD'
bank(58, 71, 40, 'U1', boost, pin_names, tuple(map(str, range(1,11))), 10)
bank(158, 71, 42, 'U1', boost, pin_names, tuple(map(str, range(11,21))) + ('EP',), 10)
text(17, 197, 'PowerPAD połącz z GND i płaszczyzną masy zgodnie z kartą TI.', 9, muted)

panel(212, 44, 196, 163, 'Zasilanie, częstotliwość i kompensacja')
for x, refs in [(215, ('R40','C40','C41','C42','R41','R42')), (306, ('R43','R44','C43','C44','C45'))]:
    for row, ref in enumerate(refs):
        network(x, 65 + 20 * row, boost, ref)
text(307, 172, 'DM do GND: SSFM wyłączone.', 9, muted)
text(307, 180, 'C41/C42 bezpośrednio przy U1.', 9, muted)
text(218, 194, 'R44 + C43 szeregowo, równolegle C44. Oznaczenia odpowiadają sieci COMP.', 9, muted)

panel(12, 216, 396, 45, 'Połączenia z innymi arkuszami')
text(18, 238, 'IADJ → termika, ark. 2   ·   DIM → odbiornik PWM, ark. 3   ·   RESTART_OK i SS → powrót, ark. 4', 10, net, True)
text(18, 249, 'CSP / CSN / GATE / IS / PDRV / BOOST_OV → stopień mocy, ark. 6   ·   VCC7V5 i VREF5 → zasilanie lokalnej logiki', 9, muted)
text(12, 272, 'Wartości elementów COMP i SLOPE z modelu. Przebiegi w PWM i po ograniczeniu termicznym wymagają weryfikacji.', 9, muted)
d.showPage()


def control_passive(x, y, ref):
    part = next(part for part in control['parts'] if part['ref'] == ref)
    nodes = part['pins']
    if part['kind'] == 'R':
        link_resistor(x, y, ref, nodes['1'], nodes['2'])
    else:
        cap = part['value']
        cap_label = f'{cap * 1e9:g} nF' if cap >= 1e-9 else f'{cap * 1e12:g} pF'
        link_cap(x, y, ref, cap_label, nodes['1'], nodes['2'])


heading(8, 'Lokalna kontrola napięcia zasilania', 'Kanały U4C i U4D monitorują VIN za odcięciem U8. Zasilanie obudowy U4 i podciąganie FAULT_OK są na arkuszu 2.')
panel(12, 44, 194, 166, 'U4C · górny próg zasilania')
panel(212, 44, 196, 166, 'U4D · dolny próg zasilania')
channels = [
    (15, ('R26','R27','C9'), ('R28','R29','R30','C10'), ('U4C','9','8','14','OV_REF','OV_SENSE')),
    (215, ('R31','R32','R33','C11'), ('R34','R35','C12'), ('U4D','11','10','13','UV_SENSE','UV_REF'))
]
for x, left, right, (name, plus_pin, minus_pin, out_pin, plus, minus) in channels:
    for dx, refs in [(0, left), (91, right)]:
        for row, ref in enumerate(refs):
            control_passive(x + dx, 68 + 20 * row, ref)
    amp(x + 73, 171, name, 'TLV1704-Q1', plus_pin, minus_pin, out_pin, plus, minus, 'FAULT_OK', oc=True)

panel(12, 218, 396, 42, 'Zależności między zabezpieczeniami')
text(18, 238, 'U4C/U4D wymuszają niski DIM przez U2. U8 odcina VIN po przekroczeniu własnego progu na IDEAL_C.', 10)
text(18, 249, 'Odbudowę VIN, przejścia FAULT_OK i zanik PDRV sprawdzimy razem podczas prób zasilania.', 9, muted)
text(12, 272, 'Rezystory R26–R35 0,1%. Wersja A1 do przeglądu połączeń i prób stanowiskowych.', 9, muted)
d.showPage()
d.save()
