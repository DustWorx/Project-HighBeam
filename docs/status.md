# Status projektu HighBeam

Aktualizacja: 2026-11-29. Właściciel podejmuje decyzje projektowe; projektant przygotowuje warianty, obliczenia i realizację. Publikowanie postępów w Git jest już autoryzowane.

[Plan opracowania lampy](plan-opracowania.md) opisuje pełny proces, podział odpowiedzialności i warunki zakończenia etapów.

## Bieżący etap

**A1: roboczy schemat elektryczny na ośmiu arkuszach A3.** Obwody lokalne są narysowane przewodami. Przejścia między arkuszami oznaczono portami z nazwą sieci i numerami arkuszy. Weryfikacja krytycznych stanów przejściowych pozostaje otwarta.

| Etap | Stan | Dowód / warunek zakończenia |
| --- | --- | --- |
| Wymagania funkcjonalne i interfejs | Zapisane; pozostały parametry szczegółowe | [Wymagania](wymagania.md) |
| A0: architektura i punkt pracy | Przyjęta podstawa prac | [Opis A0](elektronika-a0.md), powtarzalne obliczenia prądu i mocy |
| A1: PWM i ochrona lokalna | W opracowaniu | [Odbiornik z komparatorem](odbiornik-pwm-a1.md), [kandydat toru termicznego](termika-a1.md), [przegląd A1](sterowanie-a1.md) |
| A1: stopień mocy | W opracowaniu | [Punkt pracy, COUT i OVP](stopien-mocy-a1.md), [kandydat dławika 22 µH](pwm-i-dlawik-a1.md#dławik-i-limit-prądu), [kompensacja i przerwa LED](kompensacja-i-przerwa-led-a1.md) |
| Zamknięcie pełnego schematu elektrycznego | Kandydat A1 do przeglądu | [Ochrona zasilania, sieci stopnia mocy i punkty walidacji](zasilanie-i-schemat-a1.md) |
| Schemat referencyjny PDF i odtworzenie w Fusion Electronics | Osiem arkuszy A3 z portami międzyarkuszowymi | Właściciel odtwarza układ w Fusion. Sprawdzamy zgodność połączeń, elementy, footprints i ERC przed PCB. |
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
| 2026-11-28 | Przekazanie schematu w PDF. Odtworzenie w Fusion przez właściciela | [REQ-012](wymagania.md). PDF zawiera oznaczenia, sieci, wartości i numery pinów. |
| 2026-11-29 | Nastawy termiczne prototypu: ograniczanie około 70°C, wyłączenie 83,5°C, powrót 74,6°C | Temperatury nominalne na czujniku NTC. [Model tolerancji i pomiary](termika-a1.md). |

## Najbliższy rezultat prac

Zweryfikować schemat A1 przed zwolnieniem do projektu płytki. Obejmuje to:

1. Zweryfikowanie [kandydata odbiornika PWM](odbiornik-pwm-a1.md) pod kątem opóźnienia, odporności wejścia, rozruchu i współpracy z lokalnym `FAULT_OK`.
2. Weryfikacja zaakceptowanej [charakterystyki termicznej](termika-a1.md) po ocenie różnicy złącze–NTC i pełnej tabeli R/T.
3. Zweryfikowanie prądu ładowania, SOA Q4 i progu odcięcia VIN, a na wyjściu impulsu z COUT przy zwarciu i zadziałania FLT/SS/PDRV.
4. Weryfikacja kandydatów dławika, kondensatorów i kompensacji pętli; bilans strat.

Po wydaniu kompletnego PDF właściciel odtwarza schemat w Fusion Electronics. Przegląd po odtworzeniu obejmie biblioteki, zgodność połączeń z PDF oraz ERC. Wymiary odłożone przez właściciela nie blokują obecnego etapu elektrycznego.

## Decyzje i dane jeszcze otwarte

- Próg powrotu po przerwie szeregu LED, zachowanie przy krótkiej przerwie przed wykryciem OVP i szczyt prądu po ponownym dołączeniu.

- Pomiar gradientu złącze–NTC i potwierdzenie osiąganych progów.
- Rzeczywiste warunki napięciowe na zaciskach lampy; 9–16 V pozostaje obwiednią studium.
- Konstrukcja cieplna i mechaniczna, końcowy podział płytek oraz sposób montażu elementów z polami spodnimi.
- Nastawy trzech trybów jasności po pomiarach.

Obliczenia DC i próby tolerancji nie zastępują symulacji dynamicznej, ERC/DRC ani pomiarów prototypu. Projekt nie jest zwolniony do zamawiania płytek.
