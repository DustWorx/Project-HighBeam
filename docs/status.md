# Status projektu HighBeam

Aktualizacja: 2027-01-01 (wyniki kontroli z 31 grudnia 2026). Właściciel podejmuje decyzje projektowe; projektant przygotowuje warianty, obliczenia i realizację. Publikowanie postępów w Git jest autoryzowane.

[Plan opracowania lampy](plan-opracowania.md) opisuje pełny proces i podział odpowiedzialności. [Przekazanie A1 z 23 grudnia](handoff-a1-2026-12-23.md) opisuje pakiety, źródła ustaleń, zakres aktualizacji dokumentacji i dalszą pracę.

## Bieżący etap

**B2: aktualne wydanie prototypowe według prowadzącego, 27 grudnia o 13:11 UTC.** Właściciel zaakceptował przymiarkę STEP 94 × 49 mm o 12:52 UTC. J1 pionowo na środku górnej strony, J2 na dłuższej krawędzi; L1/L2 pod płytką wymagają ok. 9 mm przestrzeni plus luz. Raportowane ERC/DRC bez błędów, 0 otwartych połączeń, 105/105 sieci ciągłych. [Karta B2](wydanie-b2.md) rozróżnia finalne pliki od roboczych z 12:41 UTC. B1 po zaakceptowaniu layoutu okazała się zbyt duża do obudowy i jest historyczna. 31 grudnia niezależnie odtworzono CAM z końcowego projektu B2 i sprawdzono jego zgodność z przekazanym ZIP-em. Osobny moduł LED po poprawkach przeszedł kontrolę z netlistą ODB++; [raport i identyfikacja pakietów](kontrola-cam-2026-12-31.md). Brak potwierdzenia zamówienia lub prób sprzętowych.

**A1.2 – rekomendacja produkcji wycofana 2026-12-26. Nie zamawiać sterownika na podstawie obecnych Gerberów A1.2.** Właściciel zakwestionował prowadzenie ścieżek, zwężenia, pola miedzi i połączenia oraz zlecił przeprojektowanie PCB według IPC lub równoważnych wytycznych projektowych. Prowadzący potwierdził wstrzymanie i przebudował sterownik (B1, następnie B2). A1.1 jest historyczna, nie stanowi wariantu do zamówienia zamiast A1.2; blokada A1 z 23 grudnia pozostaje w mocy.

**Wstrzymanie starego wydania A1 (2026-12-24): nie zamawiać PCB z Gerberów z 23 grudnia i nie podłączać zasilania do sterownika wykonanego według tego wydania.** Po sprawdzeniu oryginalnego modelu TE zidentyfikowano błędną numerację pinów J1 i kolizję ze śrubą H1. Właściciel wybrał wariant A (PCB jeszcze nie zamówiono): korekta numeracji i ścieżek J1 przy zachowaniu ustalonego pinoutu wiązki oraz przesunięcie H1 o 16 mm.

**A1.2: sterownik z J1 Amphenol ATM15-3P-BM04, wydany przez prowadzącego 25 grudnia o 20:28 UTC, następnie wycofany.** Poprzednie wydania A1.1 i A1 oraz większy eksport Fusion są historyczne. Nie mieszać ich CAM, wierceń ani BOM z B2. [Karta A1.1](wydanie-a1-1.md) dokumentuje poprzednią rewizję i ówczesną rozbieżność R54; nie potwierdzono jej stanu w A1.2.

| Etap | Stan | Dowód / warunek zakończenia |
| --- | --- | --- |
| Wymagania funkcjonalne i interfejs | Uzgodnione w dużej części | [Wymagania](wymagania.md); szczegóły potwierdzimy na prototypie. |
| A0: architektura i punkt pracy | Historyczna podstawa A1 | [Opis A0](elektronika-a0.md) |
| A1: PWM, ochrona i stopień mocy | Zrealizowane w projekcie CAD; weryfikacja dynamiczna i sprzętowa otwarta | Robocze analizy: [PWM](odbiornik-pwm-a1.md), [termika](termika-a1.md), [stopień mocy](stopien-mocy-a1.md). |
| Schemat i PCB sterownika | B2 – projekt miniaturyzowany po B1 | Według prowadzącego schemat i komponenty zachowane; finalna kontrola ERC/DRC, 0 otwartych połączeń i 105/105 sieci. |
| Pakiet produkcyjny prototypu sterownika | B2 – CAM zweryfikowany niezależnie 31.12 | HighBeam_B2_KiCad.zip i HighBeam_B2_Gerber.zip, 27.12 o 13:11 UTC; zgodność 11 plików warstw i wierceń po ponownym eksporcie, DRC 0. Robocze B2 (12:41 UTC) zawiera 9 otwartych połączeń; nie zamawiać. |
| Mechanika i modele 3D sterownika | Przymiarka modelu B2 zaakceptowana | 94 × 49 mm, rozstaw otworów 82,7 × 37,7 mm. Fizyczny montaż, prześwity i uszczelnienie pozostają do potwierdzenia. |
| Osobna płytka LED (Fusion, MCPCB) | Skorygowany CAM zweryfikowany 31.12, kandydat do prototypu | HighBeam_LED_CAM_JLCPCB_2026-12-31.zip; 13/13 sieci, 32/32 pady, 22 otwory NPTH; RT1 poza optyką. J1 modułu LED (historycznie J3) zgodne elektrycznie z J2 B2. BOM XP-G3 wymaga uzgodnienia z wybranym XP-G4; fizyczna wiązka, dopasowanie i testy otwarte. |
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
| 2026-12-24 | Złącze modułu na tej samej stronie aluminiowej płytki co LED; właściciel projektuje płytkę w Fusion. | Wczesne oznaczenie J3; aktualny eksport 31.12 nazywa złącze modułu J1. |
| 2026-12-25 | J1 Amphenol ATM15-3P-BM04 i obrys 115,6 × 56 mm. | Wydanie A1.2; poprzednie rewizje historyczne. |
| 2026-12-26 | Odrzucenie layoutu A1.2, zlecenie ponownego projektu według IPC lub równoważnych wytycznych. | Rekomendacja produkcji wycofana; ponowna weryfikacja i raport wymagane. |
| 2026-12-26 | Akceptacja layoutu B1; podgląd HTML jako standard dokumentacji. | B1 historyczna po stwierdzeniu niedopasowania obrysu. |
| 2026-12-27 | Minimalny obrys, J1 pionowo centralnie u góry, J2 na długiej krawędzi. Akceptacja STEP 94 × 49 mm. | B2 do prototypowania według raportu prowadzącego; pomiary i montaż niepotwierdzone. |
| 2026-12-27 | Sterownik w KiCad, mechanika przez STEP w Fusion, podgląd HTML; konwersja skanu odłożona. | Nie wznawiać konwersji skanu bez decyzji właściciela. |
| 2026-12-31 | Właściciel poprawił moduł LED po uwagach o RT1 i połączeniu złącza. | Zweryfikowany odrębny CAM prototypowy; [kontrola i warunki uruchomienia](kontrola-cam-2026-12-31.md). |

## Najbliższy rezultat prac

1. Korzystać wyłącznie z końcowej B2 (27.12, 13:11 UTC) oraz osobnego skorygowanego CAM LED (31.12). Kontrola zgodności plików wykonana; przed zwolnieniem produkcji potwierdzić rzeczywiste parametry zamówienia, aktualny BOM, fizyczne piny i prześwity złączy oraz L1/L2. Wstrzymane A1 i A1.2 oraz historyczne A1.1/B1 nie są zamiennikami.
2. Moduł LED: w JLCPCB potwierdzić aluminium, 1 warstwę miedzi, 1,6 mm, 1 oz, a w zakupach właściwy XP-G4. Skontrolować fizyczną wiązkę J2 sterownika–J1 modułu, dopasowanie soczewek Carclo 10 mm i działanie termiki przed próbą 20 W. [Kontrola CAM](kontrola-cam-2026-12-31.md). Finalny zestaw i rozsył optyki pozostają do prób.
3. Po montażu: uruchomienie stanowiskowe oraz pomiary prądu, PWM, przerwy LED, rozruchu, ograniczania termicznego i restartu; następnie próby z ECU i mechaniką.
4. Uzupełnić wyniki, status i dokumentację wraz z faktyczną wersją plików. Po próbach wydać kartę interfejsu ECU.

## Nadal otwarte

- Krytyczne stany przejściowe i rzeczywista rezerwa prądowa/termiczna. Poprzednie obliczenia i modele nie zastępują pomiarów.
- Próg powrotu po przerwie szeregu LED, szczyt prądu po ponownym dołączeniu i reakcja na krótką przerwę przed wykryciem OVP.
- Gradient temperatury złącze–NTC i rzeczywiste progi ograniczania oraz wyłączenia.
- Rzeczywiste warunki napięciowe na zaciskach lampy; 9–16 V pozostaje roboczą obwiednią studium.
- Obudowa, radiator, montaż, moduł LED oraz końcowe nastawy trzech trybów jasności.
- Właściciel potwierdził 24 grudnia przed korektą, że PCB nie zamówił. Brak późniejszego potwierdzenia zamówienia lub zmontowanego i sprawdzonego prototypu; A1.2 wycofano, B2 wydano.

Wydania historyczne opisano na podstawie raportów i metadanych. Kontrolę 31 grudnia wykonano niezależnie na końcowych plikach B2 i skorygowanym eksporcie LED; jej dokładny zakres znajduje się w [raporcie](kontrola-cam-2026-12-31.md). Nie oznacza to walidacji fizycznej ani pomiarów sprzętowych.
