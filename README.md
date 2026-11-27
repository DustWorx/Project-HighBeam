# Project HighBeam

Projekt wkładu LED do lampy motocykla Beta 300 RR (2015). Zasilanie i sterowanie pochodzą z własnego ECU właściciela. Lampa jest przeznaczona do jazdy terenowej, bez homologacji i dodatkowej optyki.

## Stan projektu

**A0 przyjęty jako podstawa dalszych prac; A1 — roboczy projekt sterowania i zabezpieczeń, 2026-11-27.** A1 wymaga korekt opisanych w przeglądzie. Nie wykonano jeszcze schematu CAD, PCB ani pomiarów sprzętu.

| Materiał | Zawartość |
| --- | --- |
| [Plan opracowania lampy](docs/plan-opracowania.md) | Etapy od wymagań do sprawdzonego prototypu, podział pracy i kryteria zakończenia |
| [Status i kolejne etapy](docs/status.md) | Faktyczny postęp, decyzje właściciela i najbliższy rezultat prac |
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

Obliczenia: `node analysis/calculate.mjs`. Przed zamówieniem płytek potrzebne będą zamknięty schemat, sprawdzenie bibliotek, ERC/DRC, uzgodnienie chłodzenia i potwierdzenie importu do Fusion Electronics.
