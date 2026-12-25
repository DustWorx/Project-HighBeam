# Status projektu HighBeam

Aktualizacja: 2026-12-25. Właściciel podejmuje decyzje projektowe; projektant przygotowuje warianty, obliczenia i realizację. Publikowanie postępów w Git jest autoryzowane.

[Plan opracowania lampy](plan-opracowania.md) opisuje pełny proces i podział odpowiedzialności. [Przekazanie A1 z 23 grudnia](handoff-a1-2026-12-23.md) opisuje pakiety, źródła ustaleń, zakres aktualizacji dokumentacji i dalszą pracę.

## Bieżący etap

**Wstrzymanie starego wydania A1 (2026-12-24): nie zamawiać PCB z Gerberów z 23 grudnia i nie podłączać zasilania do sterownika wykonanego według tego wydania.** Po sprawdzeniu oryginalnego modelu TE zidentyfikowano błędną numerację pinów J1 i kolizję ze śrubą H1. Właściciel wybrał wariant A (PCB jeszcze nie zamówiono): korekta numeracji i ścieżek J1 przy zachowaniu ustalonego pinoutu wiązki oraz przesunięcie H1 o 16 mm.

**A1.1: prowadzący wydał 24 grudnia o 16:54 UTC poprawioną wersję prototypową sterownika.** Aktualne archiwa mają te same nazwy co poprzednie: KiCad v4 i Gerber v3, zapis 24 grudnia o 16:53 UTC. [Wydanie A1.1](wydanie-a1-1.md) zawiera dokładne wersje, pinout J1 oraz J2–J3 i znaną rozbieżność opisu R54. Raportowane kontrole CAD zakończone; nie potwierdzono zamówienia, fizycznego montażu ani działania. Poprzedni eksport z Fusion był osobną, większą wersją płytki. Nie należy mieszać jego CAM, wierceń ani BOM z wydaniami KiCad.

| Etap | Stan | Dowód / warunek zakończenia |
| --- | --- | --- |
| Wymagania funkcjonalne i interfejs | Uzgodnione w dużej części | [Wymagania](wymagania.md); szczegóły potwierdzimy na prototypie. |
| A0: architektura i punkt pracy | Historyczna podstawa A1 | [Opis A0](elektronika-a0.md) |
| A1: PWM, ochrona i stopień mocy | Zrealizowane w projekcie CAD; weryfikacja dynamiczna i sprzętowa otwarta | Robocze analizy: [PWM](odbiornik-pwm-a1.md), [termika](termika-a1.md), [stopień mocy](stopien-mocy-a1.md). |
| Schemat i PCB sterownika | A1.1 wydane według raportu prowadzącego | Skorygowano J1 i H1. ERC/DRC bez błędów, 501 przypisań zgodnych; schemat PDF A1.1 z 18:27 UTC. |
| Pakiet produkcyjny prototypu sterownika | A1.1 – nowa wersja według raportu prowadzącego | HighBeam_A1_KiCad.zip v4 i HighBeam_A1_Gerber.zip v3 z 24.12, 16:53 UTC. Starsze v3 KiCad/v2 Gerber z 23.12 wstrzymane; nie mieszać archiwów. |
| Mechanika i modele 3D sterownika | STEP J1 producenta i przesunięcie H1 | Rysunek A1.1: H1 przesunięty 16 mm w prawo, nominalna rezerwa 1,37 mm; prowadzący raportuje brak kolizji. Fizyczne dopasowanie otwarte. |
| Osobna płytka LED (Fusion, MCPCB) | Layout właściciela w końcowej weryfikacji | J3 po stronie LED. Brak potwierdzonego aktualnego CAM, DRC i mechaniki do produkcji. |
| Prototyp i pomiary | Niepotwierdzone wykonanie / pomiary | Pierwsze uruchomienie z ograniczeniem prądu, PWM, termika, awarie i pomiary zakłóceń. |
| Wersja końcowa | Niezwolniona | Potwierdzone próby, spójne pliki i karta ECU. |

Parametry sterownika zachowane według raportu A1.1 (z wyjątkiem położenia H1): **107,1 × 56,0 mm, 4 warstwy FR-4, 1,2 mm, 4 otwory Ø4,5 mm NPTH**. J1: TE DEUTSCH DT13-4P; J2: JST S4B-PH-K-S (LF)(SN). D9 i R93 na spodzie. Na górze napis HIGHBEAM i logo DustWorx, na spodzie brak napisów. Wydanie zawiera obsadę startową HS1 oraz alternatywną parę R100/R76 dla konfiguracji około 20 W. Nie są to jeszcze potwierdzone parametry pracy rzeczywistej.
 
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

## Najbliższy rezultat prac

1. Zachować rozróżnienie A1.1 i wstrzymanego A1 według wersji archiwów. [Karta wydania](wydanie-a1-1.md) odnotowuje raport, wymiary, pinout i niezweryfikowane fizyczne dopasowanie. Wyjaśnić rozbieżność opisu R54 (PDF: 2,2 MΩ; stara adnotacja KiCad: 100 kΩ według prowadzącego).
2. Przed zamówieniem sterownika potwierdzić lokalne archiwa A1.1 i spójność plików KiCad, Gerber, wierceń, BOM i STEP. Nie używać plików z 23 grudnia. Dla osobnej płytki LED: aktualny CAM z Fusion, sprawdzenie J2–J3 oraz mechaniki, DRC i wybranej technologii MCPCB.
3. Po montażu: uruchomienie stanowiskowe oraz pomiary prądu, PWM, przerwy LED, rozruchu, ograniczania termicznego i restartu; następnie próby z ECU i mechaniką.
4. Uzupełnić wyniki, status i dokumentację wraz z faktyczną wersją plików. Po próbach wydać kartę interfejsu ECU.

## Nadal otwarte

- Krytyczne stany przejściowe i rzeczywista rezerwa prądowa/termiczna. Poprzednie obliczenia i modele nie zastępują pomiarów.
- Próg powrotu po przerwie szeregu LED, szczyt prądu po ponownym dołączeniu i reakcja na krótką przerwę przed wykryciem OVP.
- Gradient temperatury złącze–NTC i rzeczywiste progi ograniczania oraz wyłączenia.
- Rzeczywiste warunki napięciowe na zaciskach lampy; 9–16 V pozostaje roboczą obwiednią studium.
- Obudowa, radiator, montaż, moduł LED oraz końcowe nastawy trzech trybów jasności.
- Właściciel potwierdził 24 grudnia przed korektą, że PCB nie zamówił. Brak późniejszego potwierdzenia zamówienia lub zmontowanego i sprawdzonego prototypu.

Aktualizacja dokumentacji została wykonana na podstawie raportów z prac projektowych i metadanych przekazanych paczek. Nie oznacza ponownego wykonania ERC/DRC, niezależnej kontroli plików binarnych ani pomiarów.
