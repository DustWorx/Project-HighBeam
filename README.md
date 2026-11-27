# Project HighBeam

Projekt wkładu LED do lampy motocykla Beta 300 RR (2015). Zasilanie i sterowanie pochodzą z własnego ECU właściciela. Lampa jest przeznaczona do jazdy terenowej, bez homologacji i dodatkowej optyki.

## Stan projektu

**A0 — dobór architektury i obliczenia wstępne, 2026-11-27.** Nie jest to projekt zwolniony do produkcji. Nie wykonano jeszcze schematu CAD, PCB ani pomiarów sprzętu.

| Materiał | Zawartość |
| --- | --- |
| [Wymagania](docs/wymagania.md) | Ustalenia właściciela i granice projektu |
| [Wariant elektryczny A0](docs/elektronika-a0.md) | Architektura, wartości robocze, wyniki i otwarte punkty techniczne |
| [BOM kandydatów](hardware/bom-a0.csv) | Części rozważane do schematu; nie jest to lista zakupowa do montażu |
| [Założenia obliczeń](analysis/inputs.json) | Jawne parametry i ograniczenia modelu |
| [Obliczenia](analysis/calculate.mjs) | Powtarzalne obliczenia Node.js, bez dodatkowych pakietów |
| [Wyniki obliczeń](analysis/results.json) | Wyniki modelu A0 |

Obliczenia: `node analysis/calculate.mjs`. Przed zamówieniem płytek potrzebne będą zamknięty schemat, sprawdzenie bibliotek, ERC/DRC, uzgodnienie chłodzenia i potwierdzenie importu do Fusion Electronics.
