# Status projektu HighBeam

Aktualizacja: 2026-11-28. Właściciel podejmuje decyzje projektowe; projektant przygotowuje warianty, obliczenia i realizację. Publikowanie postępów w Git jest już autoryzowane.

[Plan opracowania lampy](plan-opracowania.md) opisuje pełny proces, podział odpowiedzialności i warunki zakończenia etapów.

## Bieżący etap

**A0 przyjęty jako podstawa dalszych prac. A1: roboczy projekt odbiornika PWM i lokalnych zabezpieczeń.** Schemat CAD i PCB jeszcze nie powstały.

| Etap | Stan | Dowód / warunek zakończenia |
| --- | --- | --- |
| Wymagania funkcjonalne i interfejs | Zapisane; pozostały parametry szczegółowe | [Wymagania](wymagania.md) |
| A0: architektura i punkt pracy | Przyjęta podstawa prac | [Opis A0](elektronika-a0.md), powtarzalne obliczenia prądu i mocy |
| A1: PWM i ochrona lokalna | W opracowaniu | [Odbiornik z komparatorem](odbiornik-pwm-a1.md), [przegląd A1](sterowanie-a1.md) |
| A1: stopień mocy | W opracowaniu | [Punkt pracy, COUT i OVP](stopien-mocy-a1.md), [kandydat dławika 22 µH](pwm-i-dlawik-a1.md#dławik-i-limit-prądu), [kompensacja i przerwa LED](kompensacja-i-przerwa-led-a1.md) |
| Zamknięcie pełnego schematu elektrycznego | Do wykonania | Odbiornik, termika, ochrona zasilania, FLT/SS/OVP, kompensacja i części mocy muszą tworzyć spójny układ |
| Schemat i biblioteki Fusion Electronics | Nie rozpoczęto | Zweryfikowane symbole, piny i obudowy; ERC; potwierdzony import |
| PCB i pakiet produkcyjny | Nie rozpoczęto | Uzgodnione chłodzenie, obrys, mocowania i połączenia; DRC oraz przegląd produkcyjny |
| Prototyp i pomiary | Nie rozpoczęto | Uruchomienie z ograniczeniem prądu, PWM, termika, awarie i pomiary zakłóceń |

## Decyzje właściciela

| Data | Decyzja | Skutek |
| --- | --- | --- |
| 2026-11-27 | Kontynuacja wariantu A0 i zgoda na publikowanie w Git | A0 jest podstawą prac, nie zwolnieniem do produkcji |
| 2026-11-27 | Przerwa przewodu PWM: pełna jasność | Zachowujemy aktywny wysoki DIM i lokalne podciąganie; ochrona lampy ma pierwszeństwo |
| 2026-11-27 | Przegrzewanie: stopniowe ściemnianie oraz awaryjne wyłączenie z automatycznym powrotem | Zachowujemy regulację IADJ i osobne wymuszenie wyłączenia; temperatury pozostają otwarte |
| 2026-11-28 | Emitery LED na okręgu w widoku od przodu | Rozmieszczenie jest wymaganiem [REQ-016](wymagania.md). Średnicę i odstępy dobierzemy do wybranych emiterów, chłodzenia i dostępnego miejsca. |
| 2026-11-28 | 8 × Cree XP-G4 `XPGEWT-01-0000-00000HME3` | 5000 K, CRI min. 80. Jeden szereg w układzie na okręgu. [Punkt pracy A1](stopien-mocy-a1.md). |
| 2026-11-28 | Przerwa szeregu LED: kontrolowany automatyczny powrót | [REQ-017](wymagania.md). [Projekt blokady rozruchu podczas rozładowania COUT](powrot-po-przerwie-led-a1.md). |

## Najbliższy rezultat prac

Zamknąć projekt elektryczny A1 do przepisania do CAD. Obejmuje to:

1. Zweryfikowanie [kandydata odbiornika PWM](odbiornik-pwm-a1.md) pod kątem opóźnienia, odporności wejścia, rozruchu i współpracy z lokalnym `FAULT_OK`.
2. Wyliczenie termiki na podstawie temperatury złącza LED oraz dobranie progów i reakcji na uszkodzenie czujnika.
3. Zamknięcie ochrony wejścia lampy i powiązania FLT/SS/OVP z szeregowym MOSFET-em.
4. Weryfikacja kandydatów dławika, kondensatorów i kompensacji pętli; bilans strat.

Następnie powstają biblioteki i schemat Fusion/EAGLE. Wymiary odłożone przez właściciela nie blokują obecnego etapu elektrycznego. Nie ma potrzeby ponownego uzgadniania konstrukcji ECU.

## Decyzje i dane jeszcze otwarte

- Próg powrotu po przerwie szeregu LED, zachowanie przy krótkiej przerwie przed wykryciem OVP i szczyt prądu po ponownym dołączeniu.

- Temperatury pracy, charakterystyka ograniczania oraz progi wyłączenia i powrotu.
- Rzeczywiste warunki napięciowe na zaciskach lampy; 9–16 V pozostaje obwiednią studium.
- Konstrukcja cieplna i mechaniczna, końcowy podział płytek oraz sposób montażu elementów z polami spodnimi.
- Nastawy trzech trybów jasności po pomiarach.

Obliczenia DC i próby tolerancji nie zastępują symulacji dynamicznej, ERC/DRC ani pomiarów prototypu. Projekt nie jest zwolniony do zamawiania płytek.
