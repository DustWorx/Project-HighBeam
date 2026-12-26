# HighBeam A1.1 — wydanie prototypowe sterownika

**Aktualizacja 2026-12-26:** A1.1 jest rewizją historyczną. Zastąpiła ją A1.2 z Amphenol ATM15-3P-BM04, której rekomendację produkcji następnie wycofano. Nie zamawiać żadnej z tych wersji jako zamiennika przebudowywanego sterownika. [Bieżący status](status.md).

Stan zapisany 2026-12-25 na podstawie przekazania prowadzącego projekt z 24 grudnia (16:54 UTC), metadanych plików oraz schematu i rysunku mocowań A1.1. Jest to **wydanie CAD/CAM do prototypowania według raportu prowadzącego**, nie potwierdzenie zamówienia, zmontowanego sprzętu ani zaliczonych prób. Aktualizacja Git dotyczy tylko dokumentacji; nie zmienia plików CAD/CAM.

## Identyfikacja plików

Nazwy dwóch archiwów nie zmieniły się mimo korekty rewizji. Rozróżnienie po wersji i czasie zapisu jest obowiązkowe.

| Plik | A1.1 – wydanie historyczne z 24 grudnia (UTC) | A1 – wydanie wstrzymane z 23 grudnia (UTC) |
| --- | --- | --- |
| HighBeam_A1_KiCad.zip | **v4, 16:53:16** – projekt KiCad, modele 3D i STEP | v3, 22:20:27 |
| HighBeam_A1_Gerber.zip | **v3, 16:53:11** – pliki produkcyjne sterownika | v2, 22:07:32 |
| HighBeam_A1-1_mocowania.pdf | 16:53:19 – rysunek wymiarowy rewizji A1.1 | — |
| HighBeam_A1-1_schemat_elektryczny_A2.pdf | 18:27:18 – 14 arkuszy A2, 8–20 W | — |
| HighBeam_A1_J1_TE_przeglad_3D.zip | 09:21 – materiał przeglądowy sprzed korekty A1.1, **nie do produkcji** | — |

Wersje v3 KiCad i v2 Gerber z 23 grudnia pozostają wstrzymane: błędna numeracja J1 i kolizja H1. Pobierając paczki z projektu HighBeam, nie opierać się wyłącznie na nazwie. W tabeli pozostawiono identyfikację historycznych archiwów; nie używać ich do obecnego zamówienia. Nie mieszać ze starszym eksportem Fusion.

## Zmiany wariantu A

Według raportu prowadzącego: oryginalny model STEP J1, skorygowany footprint i ścieżki J1 z zachowaniem pinoutu wiązki, H1 przesunięty o 16 mm w prawo. Wymiary PCB i pozostałe elementy zachowane. Rysunek mocowań A1.1 podaje 107,1 × 56,0 mm, 1,2 mm grubości, 4 × Ø4,5 mm NPTH, H1 X = 21,6 mm i Y = 5,6 mm (od lewego górnego narożnika, widok od góry), nominalny odstęp strefy łba/podkładki od obrysu J1 1,37 mm. Do oceny dopasowania obudowy służy STEP; rzeczywisty montaż wymaga potwierdzenia.

Raport z wydania A1.1: ERC i DRC bez błędów, 501 przypisań połączeń zgodnych, brak wykrytych kolizji złącza i mocowań. To wyniki zgłoszone przez prowadzącego; nie przeprowadzono ponownej niezależnej kontroli zawartości ZIP ani fizycznej próby.

## Interfejsy według schematu A1.1

J1 (TE DEUTSCH DT13-4P) — arkusz 1 oraz rysunek mocowań:

| Pin J1 | Funkcja |
| --- | --- |
| 1 | +12 V |
| 2 | GND |
| 3 | PWM |
| 4 | NC |

J2 (sterownik, JST S4B-PH-K-S (LF)(SN)) ↔ J3 (osobny moduł LED) — arkusz 8:

| Pin J2 | Sieć | Pin J3 |
| --- | --- | --- |
| 1 | LED_A | 1 |
| 2 | LED_K | 2 |
| 3 | TS | 3 |
| 4 | TS_RET | 4 |

Numery określają zamierzony interfejs, potwierdzony w PDF; nie stanowią samodzielnej weryfikacji fizycznej wiązki, orientacji złącza lub miedzi PCB.

## Znana rozbieżność opisowa R54

Schemat A1.1 z 18:27 UTC, arkusz 10: **R54 = 2,2 MΩ**. Prowadzący poinformował, że w ówczesnym archiwum KiCad pozostaje stary napis 100 kΩ przy symbolu, mimo zgodnej wartości 2,2 MΩ w danych komponentu i BOM. Nie potwierdzono niezależnie zawartości archiwum/BOM. Przed montażem sprawdzić dane i usunąć rozbieżność opisu w kolejnej spójnej wersji dokumentacji; nie utożsamiać samego napisu z faktyczną obsadą.

## Osobny moduł LED

Właściciel projektuje aluminiową płytkę LED w Fusion. Decyzja z 24 grudnia: J3 po tej samej stronie PCB co LED (złącze SMD według przeglądu prowadzącego); wcześniejszy wariant z wyprowadzeniem złącza od tyłu odrzucony. Layout zaakceptowano do końcowej weryfikacji, nie do produkcji. Do potwierdzenia aktualny CAM, numeracja i orientacja J3, izolacja pola termicznego, otwory mocujące, DRC, wybrana technologia MCPCB oraz chłodzenie. Wydanie A1.1 sterownika nie stanowi wydania produkcyjnego modułu LED.

Aktualizacja: [status projektu](status.md) · [plan](plan-opracowania.md) · [historyczne przekazanie z 23 grudnia](handoff-a1-2026-12-23.md).
