# HighBeam A1 — kompensacja i przerwa szeregu LED

Baza: osiem Cree XP-G4 HME3 w szeregu, 0,91 A nominalnie, przetwornica boost z TPS92692-Q1. [Punkt pracy i proponowany dzielnik OVP](stopien-mocy-a1.md)

## Kompensacja

Zastosowałem model małosygnałowy boost w CCM z tabeli 2 oraz równania 32–34 karty TI. Pętla obejmuje biegun obciążenia z COUT, zero w prawej półpłaszczyźnie oraz impedancję sieci COMP. Dodałem opóźnienie jednego okresu przełączania jako założenie do oceny wrażliwości. Zakres obliczania marginesów kończy się przy jednej dziesiątej częstotliwości przełączania.

Przeliczyłem 5184 punkty pracy przy prądzie pełnej jasności, dodatkowo zmieniając tolerancję elementów COMP. Obwiednia używa wejścia 9–16 V, napięcia wyjściowego 21,7–29,26 V, indukcyjności 14,08–26,4 µH, efektywnego COUT 30–65 µF, rezystancji dynamicznej całego obciążenia 2–7 Ω, częstotliwości 341–439 kHz i transkonduktancji z budżetem ±20% wokół wartości typowej TI. Zakresy COUT, rezystancji dynamicznej i transkonduktancji są założeniami. Wartość odniesienia rezystancji dynamicznej pochodzi z nachylenia typowej charakterystyki ośmiu XP-G4 i roboczych spadków szeregowych.

| Sieć COMP | Zakres przecięcia 0 dB | Najmniejszy zapas fazy | Najmniejszy zapas wzmocnienia w paśmie modelu |
| --- | ---: | ---: | ---: |
| 47 nF do masy | 1,01–5,87 kHz | 7,4° | 6,4 dB |
| PI: 220 nF, 1 kΩ, 2,2 nF | 0,45–9,79 kHz | 68,3° | 9,6 dB |
| **PI: 330 nF, 680 Ω, 3,3 nF** | **0,32–6,33 kHz** | **69,4°** | **13,0 dB** |
| PI: 470 nF, 680 Ω, 4,7 nF | 0,25–6,29 kHz | 79,5° | 13,0 dB |

**Wariant startowy do schematu:** między COMP i GND szeregowo 680 Ω z 330 nF, równolegle do tej gałęzi 3,3 nF. Spełnia cele modelowe 60° i 10 dB, a maksymalna częstotliwość przecięcia wynosi 13,2% częstotliwości zera w prawej półpłaszczyźnie. Wartość 470 nF można zachować do strojenia, jeśli rozruch i przebiegi wykażą potrzebę zwiększenia zapasu. W przypadkach bez przecięcia −180° zapas wzmocnienia nie został wyznaczony. Model raportuje wtedy wzmocnienie na górnej granicy obliczeń.

Dla 22 µH i RIS 43 mΩ wzór TI daje RSLP 140,4 kΩ. Kandydat to 140 kΩ. To osobna kompensacja zbocza prądu klucza. Układ COMP sprawdzimy pomiarem charakterystyki pętli lub odpowiedzi prądu LED na skok napięcia i zmiany PWM. Model pomija ESR i zjawiska przełączania. Przy ograniczaniu termicznym 20 ze 108 sprawdzonych punktów wypada poza CCM, więc tych warunków nie można zatwierdzić na podstawie powyższych marginesów.

## Przerwa szeregu LED

Kiedy szereg LED zostaje otwarty przy aktywnym sterowaniu, napięcie boost może rosnąć aż do progu OVP. TPS92692 zatrzymuje klucz i odłącza szereg przez PDRV. Jego własny próg powrotu dla proponowanego dzielnika mieści się w modelu w zakresie **27,5–32,5 V**. To może pozostawić na COUT większe napięcie niż napięcie świecącego szeregu, szacowane typowo na 22,9–24,2 V. Soft start steruje narastaniem energii z przetwornicy. Ładunek zgromadzony w COUT wymaga osobnego sprawdzenia przy ponownym dołączeniu LED. W scenariuszu 65 µF i 34,08 V kondensator może przechowywać ok. 38 mJ przed uwzględnieniem przepięcia po zadziałaniu OVP.

| Stały rezystor rozładowujący COUT | Od zadziałania do progu powrotu OVP | Do przykładowych 19 V przy zewnętrznej blokadzie | Moc rezystora przy 34,08 V |
| --- | ---: | ---: | ---: |
| Tylko istniejący dzielnik OVP | 190–1079 ms | 1,97–5,18 s | — |
| Dodatkowy 47 kΩ | 49–276 ms | 0,51–1,33 s | 25 mW |
| Dodatkowy 22 kΩ | 27–149 ms | 0,28–0,72 s | 53 mW |

Obliczenia obejmują rozładowanie przez dzielnik i opcjonalny rezystor oraz prąd histerezy OVP do progu powrotu. Przy dalszym rozładowaniu zakładają utrzymanie blokady klucza i PDRV. Przykładowe 19 V jest punktem do oceny czasu, a docelowy próg musi wynikać z przebiegu prądu przy ponownym dołączeniu LED. Czasy nie obejmują rozruchu ani kolejnego cyklu zabezpieczenia. Po zatrzymaniu przetwornicy ścieżka przez dławik i diodę może podtrzymywać wyjście napięciem zbliżonym do wejściowego. Trzeba to sprawdzić przy wyznaczeniu progu.

**Decyzja do uzgodnienia:** po przerwaniu szeregu możemy zastosować automatyczny powrót po rozładowaniu COUT oraz ponowny soft start albo utrzymać wyłączenie do cyklu zasilania. Rekomenduję kontrolowaną próbę automatycznego powrotu, żeby chwilowa przerwa złącza nie gasiła lampy do ręcznego resetu. Punktem wyjścia jest rezystor 22 kΩ i rozpatrzenie osobnego wstrzymania startu przy zdarzeniu OVP. Trzeba zweryfikować wykrycie OVP, blokadę PDRV i prąd klucza podczas rozruchu. Zwykłe przerwanie sygnału PWM nadal ma własne, uzgodnione zachowanie zgodnie z REQ-014.

## Próby potrzebne do domknięcia

- Przy działającej lampie przerwać szereg i zmierzyć VOUT, prąd klucza oraz GATE, PDRV, FLT i SS. Ustalić przepięcie ponad próg OVP i przebieg rozładowania.
- Wznowić połączenie przed i po zwolnieniu blokady. Zmierzyć prąd szczytowy LED i ewentualny błysk. Powtórzyć próbę dla ciągłego żądania pełnej jasności i krótkich impulsów PWM.
- Przy trwałej przerwie sprawdzić zachowanie w całej przewidzianej serii prób powrotu albo skuteczność blokady do resetu, zależnie od decyzji.
- Przy ograniczonym prądzie po nagrzaniu oraz po skoku zasilania sprawdzić odpowiedź pętli i dostroić COMP na uzgodnionym zestawie COUT.

Obliczenia można odtworzyć przez `node analysis/calculate.mjs` i `node analysis/a1-loop-opening.mjs`. [TI TPS92692, sekcje 8.3.14, 8.3.17 i 9.1.9–9.1.12](https://www.ti.com/lit/ds/symlink/tps92692.pdf)
