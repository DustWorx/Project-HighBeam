# Project HighBeam

Projekt wkładu LED do lampy motocykla Beta 300 RR (2015). Zasilanie i sterowanie pochodzą z własnego ECU właściciela. Lampa jest przeznaczona do jazdy terenowej, bez homologacji i dodatkowej optyki.

## Stan projektu

**A1.2 – rekomendacja produkcji wycofana 2026-12-26. Nie zamawiać sterownika na podstawie obecnych Gerberów A1.2.** Właściciel zakwestionował prowadzenie ścieżek, zwężenia, pola miedzi i połączenia oraz zlecił przeprojektowanie PCB według IPC lub równoważnych wytycznych projektowych. Prowadzący potwierdził wstrzymanie i rozpoczął przebudowę. Nie ma jeszcze potwierdzonego wydania zastępczego. A1.1 jest historyczna, nie stanowi wariantu do zamówienia zamiast A1.2; blokada A1 z 23 grudnia pozostaje w mocy.

**A1.2 (25 grudnia) – wydanie historyczne, wycofane:** zatwierdzone przez właściciela J1 Amphenol ATM15-3P-BM04 i obrys 115,6 × 56 mm. [Status projektu](docs/status.md) opisuje zakres przebudowy i identyfikację archiwów. [A1.1](docs/wydanie-a1-1.md) zachowano historycznie, razem z rozbieżnością opisu R54. Osobna płytka LED nadal jest opracowywana przez właściciela.

**Wstrzymanie starego wydania (2026-12-24): nie zamawiać PCB z Gerberów z 23 grudnia i nie podłączać zasilania do sterownika wykonanego według tego wydania.** Po sprawdzeniu oryginalnego modelu TE zidentyfikowano błędną numerację pinów J1 i kolizję ze śrubą H1. Właściciel wybrał wariant A (PCB jeszcze nie zamówiono): korekta numeracji i ścieżek J1 przy zachowaniu ustalonego pinoutu wiązki oraz przesunięcie H1 o 16 mm. [Bieżący status](docs/status.md).

**Wydanie historyczne 2026-12-23 (wstrzymane): A1 – prototypowa wersja sterownika PCB w KiCad 10, przygotowany Gerber i BOM.** PCB: 107,1 × 56,0 mm, 4 warstwy FR-4, 1,2 mm, 4 otwory Ø4,5 mm NPTH. Sprawdzenia ERC/DRC według raportów projektowych: 0 naruszeń. Dopasowanie mechaniczne (w szczególności J1/H1) i próby na zmontowanym prototypie pozostają otwarte. Nie jest to zwolnienie do produkcji seryjnej.

| Materiał | Zawartość |
| --- | --- |
| [Plan opracowania lampy](docs/plan-opracowania.md) | Etapy od wymagań do sprawdzonego prototypu, podział pracy i kryteria zakończenia |
| [Status i kolejne etapy](docs/status.md) | Faktyczny postęp, decyzje właściciela i najbliższy rezultat prac |
| [Historyczne wydanie A1.1 – 24 grudnia](docs/wydanie-a1-1.md) | Identyfikacja plików, zmiany J1/H1, interfejsy i otwarte kwestie |
| [Przekazanie A1 – 23 grudnia](docs/handoff-a1-2026-12-23.md) | Historyczne pakiety, rozróżnienie rewizji, zakres zmian dokumentacji i wskazówki do kontynuacji |
| [Wymagania](docs/wymagania.md) | Ustalenia właściciela i granice projektu |
| [Przegląd sterowania A1](docs/sterowanie-a1.md) | Propozycja PWM i zabezpieczeń, wyniki oraz braki do usunięcia przed CAD |
| [Połączenia sterowania A1](hardware/control-a1.json) | Robocza sieć połączeń bloku, bez stopnia mocy |
| [Model A1](analysis/control-a1.py) | Obliczenia sieci DC i analiza tolerancji; wymaga numpy |
| [Wyniki A1](analysis/control-a1-results.json) | Sprawdzenia DC, próby tolerancji i wykryte ograniczenia |
| [Wariant elektryczny A0](docs/elektronika-a0.md) | Architektura, wartości robocze, wyniki i otwarte punkty techniczne |
| [BOM kandydatów](hardware/bom-a0.csv) | Części rozważane do schematu; nie jest to lista zakupowa do montażu |
| [Założenia obliczeń](analysis/inputs.json) | Jawne parametry i ograniczenia modelu |
| [Obliczenia](analysis/calculate.mjs) | Powtarzalne obliczenia Node.js, bez dodatkowych pakietów |
| [Wyniki obliczeń](analysis/results.json) | Wyniki modelu A0 |

Obliczenia: `node analysis/calculate.mjs`. Powyższe analizy A0 i wczesnego A1 mają charakter historyczny. Paczki HighBeam_A1_KiCad.zip i HighBeam_A1_Gerber.zip z 23 grudnia są wstrzymane. HighBeam_A1_J1_TE_przeglad_3D.zip z 24 grudnia stanowi wyłącznie materiał przeglądowy 3D, nie pakiet do produkcji. A1.1 (KiCad v4 i Gerber v3 z 24 grudnia) jest historyczna. A1.2 (HighBeam_A1-2_KiCad.zip i HighBeam_A1-2_Gerber.zip z 25 grudnia) ma wycofaną rekomendację produkcji. Do zamówienia potrzebne będzie nowe, zweryfikowane wydanie.
