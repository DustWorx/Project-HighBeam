# Status projektu HighBeam

Aktualizacja: 2026-12-23. Właściciel podejmuje decyzje projektowe; projektant przygotowuje warianty, obliczenia i realizację. Publikowanie postępów w Git jest autoryzowane.

[Plan opracowania lampy](plan-opracowania.md) opisuje pełny proces i podział odpowiedzialności. [Przekazanie A1 z 23 grudnia](handoff-a1-2026-12-23.md) opisuje pakiety, źródła ustaleń, zakres aktualizacji dokumentacji i dalszą pracę.

## Bieżący etap

**A1: przygotowana iteracja prototypowa sterownika PCB w KiCad 10; pliki wykonawcze dostępne. Weryfikacja sprzętowa, dopasowanie mechaniczne i ostateczne zwolnienie do produkcji pozostają otwarte.** Poprzedni eksport z Fusion był osobną, większą wersją płytki. Nie należy mieszać jego CAM, wierceń ani BOM z aktualnym wydaniem KiCad.

| Etap | Stan | Dowód / warunek zakończenia |
| --- | --- | --- |
| Wymagania funkcjonalne i interfejs | Uzgodnione w dużej części | [Wymagania](wymagania.md); szczegóły potwierdzimy na prototypie. |
| A0: architektura i punkt pracy | Historyczna podstawa A1 | [Opis A0](elektronika-a0.md) |
| A1: PWM, ochrona i stopień mocy | Zrealizowane w projekcie CAD; weryfikacja dynamiczna i sprzętowa otwarta | Robocze analizy: [PWM](odbiornik-pwm-a1.md), [termika](termika-a1.md), [stopień mocy](stopien-mocy-a1.md). |
| Schemat i PCB | Gotowy kandydat KiCad 10 (14 arkuszy) | Raportowany wynik ERC/DRC: 0 naruszeń, 0 otwartych połączeń, 0 rozbieżności ze schematem. |
| Pakiet produkcyjny prototypu | Wydano oddzielny Gerber i projekt KiCad z BOM | Pliki: HighBeam_A1_KiCad.zip, HighBeam_A1_Gerber.zip. Dobór wersji obsady, technologia i montaż wymagają przeglądu przed zamówieniem. |
| Mechanika i modele 3D | Eksport STEP z 172 elementami; część modeli uproszczona | Do dopracowania model J1 i dostęp do H1, weryfikacja obudowy, chłodzenia oraz montażu. |
| Prototyp i pomiary | Niepotwierdzone wykonanie / pomiary | Pierwsze uruchomienie z ograniczeniem prądu, PWM, termika, awarie i pomiary zakłóceń. |
| Wersja końcowa | Niezwolniona | Potwierdzone próby, spójne pliki i karta ECU. |

Parametry aktualnej płytki sterownika: **107,1 × 56,0 mm, 4 warstwy FR-4, 1,2 mm, 4 narożne otwory Ø4,5 mm NPTH**. J1: TE DEUTSCH DT13-4P; J2: JST S4B-PH-K-S (LF)(SN). D9 i R93 na spodzie. Na górze napis HIGHBEAM i logo DustWorx, na spodzie brak napisów. Wydanie zawiera obsadę startową HS1 oraz alternatywną parę R100/R76 dla konfiguracji około 20 W. Nie są to jeszcze potwierdzone parametry pracy rzeczywistej.
 
## Decyzje właściciela

| Data | Decyzja | Skutek |
| --- | --- | --- |
| 2026-11-27 | Kontynuacja wariantu A0 i zgoda na publikowanie w Git | A0 jest podstawą prac, nie zwolnieniem do produkcji |
| 2026-11-27 | Przerwa przewodu PWM: pełna jasność | Zachowujemy aktywny wysoki DIM i lokalne podciąganie; ochrona lampy ma pierwszeństwo |
| 2026-11-27 | Przegrzewanie: stopniowe ściemnianie oraz awaryjne wyłączenie z automatycznym powrotem | Zachowujemy regulację IADJ i osobne wymuszenie wyłączenia; temperatury pozostają otwarte |
| 2026-11-28 | Emitery LED na okręgu w widoku od przodu | Rozmieszczenie jest wymaganiem [REQ-016](wymagania.md). Średnicę i odstępy dobierzemy do wybranych emiterów, chłodzenia i dostępnego miejsca. |
| 2026-11-28 | 8 × Cree XP-G4 `XPGEWT-01-0000-00000HME3` | 5000 K, CRI min. 80. Jeden szereg w układzie na okręgu. [Punkt pracy A1](stopien-mocy-a1.md). |
| 2026-11-28 | Przerwa szeregu LED: kontrolowany automatyczny powrót | [REQ-017](wymagania.md). [Projekt blokady rozruchu podczas rozładowania COUT](powrot-po-przerwie-led-a1.md). |
| 2026-11-28 | Przekazanie schematu w PDF. Odtworzenie w Fusion przez właściciela | [REQ-012](wymagania.md). PDF zawiera oznaczenia, sieci, wartości i numery pinów. |
| 2026-11-29 | Nastawy termiczne prototypu: ograniczanie około 70°C, wyłączenie 83,5°C, powrót 74,6°C | Temperatury nominalne na czujniku NTC. [Model tolerancji i pomiary](termika-a1.md). |
| 2026-12-23 | Kompaktowy projekt PCB w KiCad, złącze wyjściowe JST S4B-PH-K-S (LF)(SN) | Aktualna baza do wykonania prototypu; nie używać starszego eksportu Fusion jako zamiennika. |
| 2026-12-23 | Na górze HIGHBEAM i znak DustWorx, spód bez napisów; pełna obsada modeli 3D | Ostatni eksport Gerber po zmianie nadruku; wymagane dopracowanie modeli geometrycznych, zwłaszcza J1. |

## Najbliższy rezultat prac

1. Zweryfikować model producenta złącza J1 i jego ustawienie względem padów, sprawdzić dostęp do H1 oraz montaż złącza z obudową i wtyczką. Samo dodanie modelu 3D nie powinno zmieniać plików produkcyjnych.
2. Przed zamówieniem prototypu upewnić się, że używana jest spójna wersja KiCad, Gerber, BOM i obsady HS1; sprawdzić technologię i podgląd producenta, w tym 4 otwory Ø4,5 mm NPTH.
3. Po montażu: uruchomienie stanowiskowe oraz pomiary prądu, PWM, przerwy LED, rozruchu, ograniczania termicznego i restartu; następnie próby z ECU i mechaniką.
4. Uzupełnić wyniki, status i dokumentację wraz z faktyczną wersją plików. Po próbach wydać kartę interfejsu ECU.

## Nadal otwarte

- Krytyczne stany przejściowe i rzeczywista rezerwa prądowa/termiczna. Poprzednie obliczenia i modele nie zastępują pomiarów.
- Próg powrotu po przerwie szeregu LED, szczyt prądu po ponownym dołączeniu i reakcja na krótką przerwę przed wykryciem OVP.
- Gradient temperatury złącze–NTC i rzeczywiste progi ograniczania oraz wyłączenia.
- Rzeczywiste warunki napięciowe na zaciskach lampy; 9–16 V pozostaje roboczą obwiednią studium.
- Obudowa, radiator, montaż, moduł LED oraz końcowe nastawy trzech trybów jasności.
- Brak potwierdzenia zamówienia i sprawdzonego zmontowanego prototypu.

Aktualizacja dokumentacji została wykonana na podstawie raportów z prac projektowych i metadanych przekazanych paczek. Nie oznacza ponownego wykonania ERC/DRC, niezależnej kontroli plików binarnych ani pomiarów.
