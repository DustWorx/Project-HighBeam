# Project HighBeam

Projekt wkładu LED do lampy motocykla Beta 300 RR (2015). Zasilanie i sterowanie pochodzą z własnego ECU właściciela. Lampa jest przeznaczona do jazdy terenowej, bez homologacji i dodatkowej optyki.

## Stan projektu

**Stan 2026-12-23: A1 – prototypowa wersja sterownika PCB w KiCad 10, przygotowany Gerber i BOM.** PCB: 107,1 × 56,0 mm, 4 warstwy FR-4, 1,2 mm, 4 otwory Ø4,5 mm NPTH. Sprawdzenia ERC/DRC według raportów projektowych: 0 naruszeń. Dopasowanie mechaniczne (w szczególności J1/H1) i próby na zmontowanym prototypie pozostają otwarte. Nie jest to zwolnienie do produkcji seryjnej.

| Materiał | Zawartość |
| --- | --- |
| [Plan opracowania lampy](docs/plan-opracowania.md) | Etapy od wymagań do sprawdzonego prototypu, podział pracy i kryteria zakończenia |
| [Status i kolejne etapy](docs/status.md) | Faktyczny postęp, decyzje właściciela i najbliższy rezultat prac |
| [Przekazanie A1 – 23 grudnia](docs/handoff-a1-2026-12-23.md) | Aktualne pakiety, rozróżnienie rewizji, zakres zmian dokumentacji i wskazówki do kontynuacji |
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

Obliczenia: `node analysis/calculate.mjs`. Powyższe analizy A0 i wczesnego A1 mają charakter historyczny. Bieżący projekt CAD jest wydawany w paczkach HighBeam_A1_KiCad.zip i HighBeam_A1_Gerber.zip; nie są one częścią tej aktualizacji Git. Przed zamówieniem i montażem prototypu sprawdzić zgodność bieżącego pakietu, mechanikę, obsadę i podgląd produkcyjny.
