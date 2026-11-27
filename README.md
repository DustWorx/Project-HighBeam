# Project HighBeam

Projekt wk�adu LED do lampy motocykla Beta 300 RR (2015). Zasilanie i sterowanie pochodz� z w�asnego ECU w�a�ciciela. Lampa jest przeznaczona do jazdy terenowej, bez homologacji i dodatkowej optyki.

## Stan projektu

**A0 - dob�r architektury i obliczenia wst�pne, 2026-11-27.** Nie jest to projekt zwolniony do produkcji. Nie wykonano jeszcze schematu CAD, PCB ani pomiar�w sprz�tu.

| Materia� | Zawarto�� |
| --- | --- |
| [Wymagania](docs/wymagania.md) | Ustalenia w�a�ciciela i granice projektu |
| [Wariant elektryczny A0](docs/elektronika-a0.md) | Architektura, warto�ci robocze, wyniki i otwarte punkty techniczne |
| [BOM kandydat�w](hardware/bom-a0.csv) | Cz��ci rozwa�ane do schematu; nie jest to lista zakupowa do monta�u |
| [Za�o�enia oblicze�](analysis/inputs.json) | Jawne parametry i ograniczenia modelu |
| [Obliczenia](analysis/calculate.mjs) | Powtarzalne obliczenia Node.js, bez dodatkowych pakiet�w |
| [Wyniki oblicze�](analysis/results.json) | Wyniki modelu A0 |

Obliczenia: `node analysis/calculate.mjs`. Przed zam�wieniem p�ytek potrzebne b�d� zamkni�ty schemat, sprawdzenie bibliotek, ERC/DRC, uzgodnienie ch�odzenia i potwierdzenie importu do Fusion Electronics.
