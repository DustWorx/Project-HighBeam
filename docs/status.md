# Status projektu HighBeam

Aktualizacja: 2026-12-26. Właściciel podejmuje decyzje projektowe; projektant przygotowuje warianty, obliczenia i realizację. Publikowanie postępów w Git jest autoryzowane.

[Plan opracowania lampy](plan-opracowania.md) opisuje pełny proces i podział odpowiedzialności. [Przekazanie A1 z 23 grudnia](handoff-a1-2026-12-23.md) opisuje pakiety, źródła ustaleń, zakres aktualizacji dokumentacji i dalszą pracę.

## Bieżący etap

**A1.2 – rekomendacja produkcji wycofana 2026-12-26. Nie zamawiać sterownika na podstawie obecnych Gerberów A1.2.** Właściciel zakwestionował prowadzenie ścieżek, zwężenia, pola miedzi i połączenia oraz zlecił przeprojektowanie PCB według IPC lub równoważnych wytycznych projektowych. Prowadzący potwierdził wstrzymanie i rozpoczął przebudowę. Nie ma jeszcze potwierdzonego wydania zastępczego. A1.1 jest historyczna, nie stanowi wariantu do zamówienia zamiast A1.2; blokada A1 z 23 grudnia pozostaje w mocy.

**Wstrzymanie starego wydania A1 (2026-12-24): nie zamawiać PCB z Gerberów z 23 grudnia i nie podłączać zasilania do sterownika wykonanego według tego wydania.** Po sprawdzeniu oryginalnego modelu TE zidentyfikowano błędną numerację pinów J1 i kolizję ze śrubą H1. Właściciel wybrał wariant A (PCB jeszcze nie zamówiono): korekta numeracji i ścieżek J1 przy zachowaniu ustalonego pinoutu wiązki oraz przesunięcie H1 o 16 mm.

**A1.2: sterownik z J1 Amphenol ATM15-3P-BM04, wydany przez prowadzącego 25 grudnia o 20:28 UTC, następnie wycofany.** Poprzednie wydania A1.1 i A1 oraz większy eksport Fusion są historyczne. Nie mieszać ich CAM, wierceń ani BOM z przebudowywanym projektem. [Karta A1.1](wydanie-a1-1.md) dokumentuje poprzednią rewizję i ówczesną rozbieżność R54; nie potwierdzono jej stanu w A1.2.

| Etap | Stan | Dowód / warunek zakończenia |
| --- | --- | --- |
| Wymagania funkcjonalne i interfejs | Uzgodnione w dużej części | [Wymagania](wymagania.md); szczegóły potwierdzimy na prototypie. |
| A0: architektura i punkt pracy | Historyczna podstawa A1 | [Opis A0](elektronika-a0.md) |
| A1: PWM, ochrona i stopień mocy | Zrealizowane w projekcie CAD; weryfikacja dynamiczna i sprzętowa otwarta | Robocze analizy: [PWM](odbiornik-pwm-a1.md), [termika](termika-a1.md), [stopień mocy](stopien-mocy-a1.md). |
| Schemat i PCB sterownika | Przeprojektowanie layoutu po odrzuceniu A1.2 | Wydanie A1.2 miało raportowane ERC/DRC bez błędów; nie wykazało to jakości layoutu. Weryfikacja nowej rewizji oczekuje. |
| Pakiet produkcyjny prototypu sterownika | **WSTRZYMANY – A1.2 wycofane** | HighBeam_A1-2_KiCad.zip i HighBeam_A1-2_Gerber.zip (25.12, 20:28 UTC) nie są podstawą zamówienia. Brak potwierdzonego zastępczego wydania. |
| Mechanika i modele 3D sterownika | Zatwierdzony obrys A1.2, nowe złącze J1 | Ponowna kontrola STEP, mocowań, uszczelnienia panelu i prześwitów po nowym rozmieszczeniu. Fizyczne dopasowanie otwarte. |
| Osobna płytka LED (Fusion, MCPCB) | Layout właściciela w końcowej weryfikacji | J3 po stronie LED. Brak potwierdzonego aktualnego CAM, DRC i mechaniki do produkcji. |
| Prototyp i pomiary | Niepotwierdzone wykonanie / pomiary | Pierwsze uruchomienie z ograniczeniem prądu, PWM, termika, awarie i pomiary zakłóceń. |
| Wersja końcowa | Niezwolniona | Potwierdzone próby, spójne pliki i karta ECU. |

### Wydanie A1.2 (historyczne, wycofane)

- Właściciel wybrał wejściowe złącze **Amphenol ATM15-3P-BM04** ze względu na uszczelnienie obudowy, zamiast czterostykowego TE DT13-4P i rozważanego JST. Zamierzony pinout A1.2: 1 VBAT (+12 V), 2 GND, 3 PWM_WIRE, zgodnie z raportem projektowym. Brak niezależnej weryfikacji fizycznej wiązki/padów.
- Zatwierdzony obrys 115,6 × 56 mm; raport wydania: FR-4, 4 warstwy, 1,2 mm, miedź zewnętrzna 1 oz, wewnętrzna 0,5 oz, ENIG.
- Archiwa z 25.12 (UTC): HighBeam_A1-2_KiCad.zip (20:28:13), HighBeam_A1-2_Gerber.zip (20:28:16) – wycofane do zamówień. HighBeam_A1-2_DO_AKCEPTACJI.zip (20:13:56) – materiał przeglądowy.
- Prowadzący zgłosił dla A1.2 trasę bramki Q1 o długości 22,4 mm z 4 przelotkami oraz HGATE prawie 23 mm z 4 przelotkami i możliwość automatycznych zwężeń. To zgłoszone ustalenia, nie niezależny audyt ani dowód błędnej netlisty.
 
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
| 2026-12-24 | Wariant A: PCB nie zamówiono. Korekta numeracji i ścieżek J1 przy zachowaniu pinoutu wiązki, przesunięcie H1 o 16 mm. | Wydanie z 23 grudnia wstrzymane; prowadzący wydał poprawioną A1.1. |
| 2026-12-24 | J3 na tej samej stronie aluminiowej płytki co LED; właściciel projektuje płytkę w Fusion. | Osobny moduł LED w trakcie końcowej weryfikacji, nie oznaczać jako gotowy CAM. |
| 2026-12-25 | J1 Amphenol ATM15-3P-BM04 i obrys 115,6 × 56 mm. | Wydanie A1.2; poprzednie rewizje historyczne. |
| 2026-12-26 | Odrzucenie layoutu A1.2, zlecenie ponownego projektu według IPC lub równoważnych wytycznych. | Rekomendacja produkcji wycofana; ponowna weryfikacja i raport wymagane. |

## Najbliższy rezultat prac

1. Dotychczasowy prowadzący przeprojektowuje sterownik z zachowaniem zatwierdzonego obrysu, otworów i położenia złączy. Wymagane sprawdzenie połączeń, jakości trasowania i pól miedzi, udokumentowane krytyczne ścieżki oraz uzasadnione zwężenia według wytycznych IPC lub równoważnych i danych producentów. Czysty ERC/DRC nie wystarcza do potwierdzenia jakości projektu.
2. Przed zamówieniem wymagana nowa, spójna rewizja KiCad, Gerber, wierceń, BOM i STEP z raportem kontroli, w tym fizyczną numeracją J1, mechanicznymi prześwitami oraz stanem R54. Wstrzymane A1 i A1.2 oraz historyczne A1.1 nie są zamiennikami. Dla osobnej płytki LED: aktualny CAM z Fusion, sprawdzenie J2–J3 oraz mechaniki, DRC i technologii MCPCB.
3. Po montażu: uruchomienie stanowiskowe oraz pomiary prądu, PWM, przerwy LED, rozruchu, ograniczania termicznego i restartu; następnie próby z ECU i mechaniką.
4. Uzupełnić wyniki, status i dokumentację wraz z faktyczną wersją plików. Po próbach wydać kartę interfejsu ECU.

## Nadal otwarte

- Krytyczne stany przejściowe i rzeczywista rezerwa prądowa/termiczna. Poprzednie obliczenia i modele nie zastępują pomiarów.
- Próg powrotu po przerwie szeregu LED, szczyt prądu po ponownym dołączeniu i reakcja na krótką przerwę przed wykryciem OVP.
- Gradient temperatury złącze–NTC i rzeczywiste progi ograniczania oraz wyłączenia.
- Rzeczywiste warunki napięciowe na zaciskach lampy; 9–16 V pozostaje roboczą obwiednią studium.
- Obudowa, radiator, montaż, moduł LED oraz końcowe nastawy trzech trybów jasności.
- Właściciel potwierdził 24 grudnia przed korektą, że PCB nie zamówił. Brak późniejszego potwierdzenia zamówienia lub zmontowanego i sprawdzonego prototypu; A1.2 wycofano.

Aktualizacja dokumentacji została wykonana na podstawie raportów z prac projektowych i metadanych przekazanych paczek. Nie oznacza ponownego wykonania ERC/DRC, niezależnej kontroli plików binarnych ani pomiarów.
