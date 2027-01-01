# Wymagania projektu

Stan: 2027-01-01 (doprecyzowanie oznaczenia złącza modułu LED na podstawie eksportu z 31 grudnia). Poniższe wymagania pochodzą z rozmowy z właścicielem. Propozycje części i parametry przyjęte przez projektanta są oddzielone w opisie A0.

| ID | Ustalenie |
| --- | --- |
| REQ-001 | Zaprojektować elektronikę oraz PCB wkładu lampy do własnej obudowy właściciela, dopasowanej do oryginalnej czaszy Beta 300 RR z 2015 r. |
| REQ-002 | Fabryczna instalacja, przełączniki i sterowanie motocykla nie są podstawą projektu elektrycznego. |
| REQ-003 | Funkcje: pozycja, mijania i drogowe, realizowane jasnością tego samego modułu LED; bez zmiany rozsyłu między trybami. |
| REQ-004 | Pierwotnie brak dodatkowych soczewek i reflektorów, światło bezpośrednio z LED. 27 grudnia właściciel rozpoczął rozważanie maskownicy i ukierunkowania wiązki; wariant optyczny niezatwierdzony, szeroki rozsył pozostaje odniesieniem. |
| REQ-005 | Wyłącznie zastosowanie terenowe; homologacja nie jest celem projektu. |
| REQ-006 | Nominalne zasilanie 12 V, niekluczowane do ściemniania, z wyjścia ECU zabezpieczonego PROFET-em. |
| REQ-007 | Według deklaracji właściciela dostępny budżet zasilania wynosi do 60 W. Docelowy pobór całej lampy ma nie przekraczać około 30–35 W. Do obliczeń przyjęto górny cel 35 W; nie stanowi to jeszcze potwierdzonej granicy pracy. |
| REQ-008 | ECU steruje N-MOSFET-em, który zwiera przewód PWM do masy. Lampa zawiera lokalny pull-up do własnego napięcia logiki. |
| REQ-009 | Domyślna częstotliwość PWM 1 kHz; projektowany zakres wejścia 100 Hz–5 kHz. Minimalny obsługiwany impuls i dokładność przy skrajnych wypełnieniach wymagają osobnego określenia. |
| REQ-010 | Właściciel zamawia wykonanie PCB i sam wykonuje montaż. Dostępna technika lutowania nie została jeszcze określona. |
| REQ-011 | Wymiary odłożono na etap rozmieszczenia. Pierwotnie sterownik A1 miał 107,1 × 56,0 mm. 25 grudnia właściciel zatwierdził obrys A1.2 115,6 × 56 mm, później niedopasowany do obudowy. 27 grudnia zaakceptował przymiarkę B2 94 × 49 mm; fizyczne dopasowanie pozostaje do sprawdzenia. |
| REQ-012 | Projektant dostarcza kompletny schemat elektryczny w PDF z oznaczeniami, wartościami, numerami pinów, sieciami i numerami zamówieniowymi. Pierwotnie właściciel odtwarzał schemat w Autodesk Fusion Electronics. W dniu 2026-12-23 zażądał edytowalnego projektu PCB w KiCad, uwzględniającego zmienione komponenty i warstwy. Bieżący projekt KiCad stanowi podstawę dalszych prac; import do Fusion jest możliwą ścieżką, której wynik wymaga kontroli. |
| REQ-013 | Na zakończenie dostarczyć parametry interfejsu lampy potrzebne do dostosowania ECU. Ochrona ECU, dzielnik ADC, firmware i diagnostyka ECU pozostają po stronie właściciela. |
| REQ-014 | Po przerwaniu przewodu PWM zasilona lampa ma świecić pełną jasnością. Lokalne ograniczenia i zabezpieczenia zachowują pierwszeństwo. Decyzja właściciela: 2026-11-27. |
| REQ-015 | Przy przegrzewaniu modułu LED stopniowo ograniczać prąd, a przy dalszym wzroście temperatury wyłączyć LED. Automatycznie wznowić pracę po ostygnięciu. Na prototyp uzgodniono nominalne progi NTC: 70°C ograniczanie, 83,5°C wyłączenie, 74,6°C powrót. Wymagają potwierdzenia pomiarami. Decyzja właściciela: 2026-11-27. |
| REQ-016 | Środki emiterów LED mają leżeć na obwodzie okręgu w widoku od przodu lampy. Średnicę, położenie środka i odstępy kątowe uzgodnimy przy rozmieszczaniu LED na PCB. Decyzja właściciela: 2026-11-28. |
| REQ-017 | Po wykryciu przerwy w szeregu LED lampa ma odłączyć szereg, rozładować wyjście przetwornicy do uzgodnionego progu i wykonać kontrolowaną, automatyczną próbę powrotu z łagodnym rozruchem. Powrót nie wymaga cyklu zasilania. Próg, czasy i dopuszczalny prąd przy ponownym dołączeniu wymagają weryfikacji. Decyzja właściciela: 2026-11-28. |
| REQ-018 | Aktualny sterownik ma mieć możliwie kompaktowy obrys, otwory mocujące, wejściowe J1 Amphenol ATM15-3P-BM04 (decyzja 2026-12-25, zastępuje wcześniejszy TE DT13-4P) i wyjściowe J2 JST S4B-PH-K-S (LF)(SN). Decyzje 2026-12-23 i 2026-12-25. |
| REQ-019 | Górny nadruk: HIGHBEAM bez A1 oraz logo DustWorx; dolna strona bez napisów. Złożenie 3D ma zawierać wszystkie montowane komponenty; modele geometryczne mają odpowiadać rzeczywistym obudowom w zakresie niezbędnym do oceny dopasowania mechanicznego. Decyzje 2026-12-23. |
| REQ-020 | Właściciel projektuje osobny aluminiowy moduł LED w Fusion ze złączem na tej samej stronie co LED (decyzja 2026-12-24; historycznie J3, w aktualnym eksporcie modułu 31.12 oznaczone J1). |
| REQ-021 | Ponownie opracować PCB sterownika według IPC lub równoważnych wytycznych inżynierskich; weryfikować jakość ścieżek, zwężenia, pola miedzi i zgodność połączeń. Udokumentować wyniki i zachować uzgodniony obrys, otwory i położenie złączy. Decyzja 2026-12-26 po odrzuceniu A1.2. |
| REQ-022 | Sterownik B2 ma mieć możliwie mały obrys (zaakceptowane 94 × 49 mm), J1 pionowo możliwie centralnie na górze i J2 na dłuższej krawędzi. Decyzja 2026-12-27. |
| REQ-023 | Elektronika sterownika w KiCad, do Fusion mechaniczny STEP, interaktywny HTML warstw do przeglądu layoutu. Konwersja skanu 3D odłożona. Decyzje 2026-12-26 i 2026-12-27. |

## Parametry jeszcze nieustalone

- Rzeczywisty zakres napięcia i warunki przejściowe na zaciskach lampy. W A0 policzono roboczo pracę ustaloną przy 9–16 V, bez deklarowania odporności na przepięcia.
- Końcowe wypełnienia PWM dla trzech trybów.
- Radiator, temperatura otoczenia, mocowanie, podłoże LED, uszczelnienie i dopasowanie końcowego obrysu.
- Rzeczywiste temperatury rozpoczęcia ograniczania prądu, awaryjnego wyłączenia i ponownego uruchomienia. Nominalne progi prototypu są uzgodnione; czujnik na płytce nie mierzy bezpośrednio temperatury złącza LED.

Żaden z tych parametrów nie jest zastępowany założeniami dotyczącymi seryjnego motocykla.
