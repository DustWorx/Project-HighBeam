# Wymagania projektu

Stan: 2026-11-28. Poniższe wymagania pochodzą z rozmowy z właścicielem. Propozycje części i parametry przyjęte przez projektanta są oddzielone w opisie A0.

| ID | Ustalenie |
| --- | --- |
| REQ-001 | Zaprojektować elektronikę oraz PCB wkładu lampy do własnej obudowy właściciela, dopasowanej do oryginalnej czaszy Beta 300 RR z 2015 r. |
| REQ-002 | Fabryczna instalacja, przełączniki i sterowanie motocykla nie są podstawą projektu elektrycznego. |
| REQ-003 | Funkcje: pozycja, mijania i drogowe, realizowane jasnością tego samego modułu LED; bez zmiany rozsyłu między trybami. |
| REQ-004 | Brak dodatkowych soczewek i reflektorów. Światło bezpośrednio z LED. |
| REQ-005 | Wyłącznie zastosowanie terenowe; homologacja nie jest celem projektu. |
| REQ-006 | Nominalne zasilanie 12 V, niekluczowane do ściemniania, z wyjścia ECU zabezpieczonego PROFET-em. |
| REQ-007 | Według deklaracji właściciela dostępny budżet zasilania wynosi do 60 W. Docelowy pobór całej lampy ma nie przekraczać około 30–35 W. Do obliczeń przyjęto górny cel 35 W; nie stanowi to jeszcze potwierdzonej granicy pracy. |
| REQ-008 | ECU steruje N-MOSFET-em, który zwiera przewód PWM do masy. Lampa zawiera lokalny pull-up do własnego napięcia logiki. |
| REQ-009 | Domyślna częstotliwość PWM 1 kHz; projektowany zakres wejścia 100 Hz–5 kHz. Minimalny obsługiwany impuls i dokładność przy skrajnych wypełnieniach wymagają osobnego określenia. |
| REQ-010 | Właściciel zamawia wykonanie PCB i sam wykonuje montaż. Dostępna technika lutowania nie została jeszcze określona. |
| REQ-011 | Wymiary są odłożone na etap rozmieszczenia; nie blokują wstępnego projektu elektrycznego. |
| REQ-012 | Projektant dostarcza kompletny schemat elektryczny w PDF z oznaczeniami, wartościami, numerami pinów, sieciami i numerami zamówieniowymi. Właściciel odtwarza schemat w Autodesk Fusion Electronics. Odtworzony schemat stanowi podstawę dalszej pracy nad PCB, BOM i plikami wykonawczymi. |
| REQ-013 | Na zakończenie dostarczyć parametry interfejsu lampy potrzebne do dostosowania ECU. Ochrona ECU, dzielnik ADC, firmware i diagnostyka ECU pozostają po stronie właściciela. |
| REQ-014 | Po przerwaniu przewodu PWM zasilona lampa ma świecić pełną jasnością. Lokalne ograniczenia i zabezpieczenia zachowują pierwszeństwo. Decyzja właściciela: 2026-11-27. |
| REQ-015 | Przy przegrzewaniu modułu LED stopniowo ograniczać prąd, a przy dalszym wzroście temperatury wyłączyć LED. Automatycznie wznowić pracę po ostygnięciu. Progi i charakterystyka pozostają do wyliczenia i uzgodnienia. Decyzja właściciela: 2026-11-27. |
| REQ-016 | Środki emiterów LED mają leżeć na obwodzie okręgu w widoku od przodu lampy. Średnicę, położenie środka i odstępy kątowe uzgodnimy przy rozmieszczaniu LED na PCB. Decyzja właściciela: 2026-11-28. |
| REQ-017 | Po wykryciu przerwy w szeregu LED lampa ma odłączyć szereg, rozładować wyjście przetwornicy do uzgodnionego progu i wykonać kontrolowaną, automatyczną próbę powrotu z łagodnym rozruchem. Powrót nie wymaga cyklu zasilania. Próg, czasy i dopuszczalny prąd przy ponownym dołączeniu wymagają weryfikacji. Decyzja właściciela: 2026-11-28. |

## Parametry jeszcze nieustalone

- Rzeczywisty zakres napięcia i warunki przejściowe na zaciskach lampy. W A0 policzono roboczo pracę ustaloną przy 9–16 V, bez deklarowania odporności na przepięcia.
- Końcowe wypełnienia PWM dla trzech trybów.
- Radiator, temperatura otoczenia, mocowanie, podłoże LED, uszczelnienie i końcowy obrys.
- Temperatury rozpoczęcia ograniczania prądu, awaryjnego wyłączenia i ponownego uruchomienia. Czujnik na płytce nie mierzy bezpośrednio temperatury złącza LED.

Żaden z tych parametrów nie jest zastępowany założeniami dotyczącymi seryjnego motocykla.
