# Sterowanie i zabezpieczenia A1 — przegląd roboczy

Data: 2026-11-27. **Propozycja połączeń wymagająca korekt, nie zatwierdzony schemat CAD.** Wartości części i temperatury z modelu nie są decyzjami właściciela.

## Zakres i przyjęte zachowanie

Lampa ma lokalne podciąganie przewodu PWM, odbiornik z histerezą, stopniowe ograniczanie prądu zależne od temperatury modułu LED oraz osobne wymuszenie wyłączenia. ECU nadal wyłącznie zwiera PWM do masy. Przy przerwaniu PWM żądaniem jest pełna jasność; lokalne zabezpieczenia mają pierwszeństwo. Właściciel potwierdził oba zachowania 2026-11-27.

| Stan przewodu PWM względem masy lampy | Żądanie, gdy zabezpieczenia pozwalają świecić |
| --- | --- |
| ECU zwiera do masy | LED wyłączone |
| ECU zwalnia przewód | LED włączone z lokalnie dopuszczalnym prądem |
| Przerwa przewodu | Pełna jasność, ograniczana w razie potrzeby przez termikę |

Udział czasu zwolnienia przewodu wyznacza żądane wypełnienie świecenia. Nie jest to dodatkowy protokół ani transmisja trzech trybów do lampy: tryby pozostają nastawami PWM w ECU.

## Proponowane połączenia

Źródło połączeń: [control-a1.json](../hardware/control-a1.json). Oznaczenia elementów są lokalne dla tego bloku; zostaną uzgodnione z pełnym schematem przed CAD. Plik nie zawiera stopnia mocy ani kompletnej ochrony zasilania.

| Blok | Kandydat / wartości | Rola |
| --- | --- | --- |
| Podciąganie | VREF kontrolera, BAS116, R1 1 kΩ | Lokalny poziom wysoki i ograniczenie zasilania wstecznego od PWM |
| Wejście | R2 4,7 kΩ, C1 47 pF, BAT54, BZT52H-C5V1 | Ograniczanie prądu wejścia, filtracja i proponowane ograniczniki napięcia |
| Odbiornik | SN74LVC1G97-Q1, B=0, A=PWM, C=FAULT_OK | Funkcja AND z wejściami Schmitta; Y do DIM/PWM kontrolera |
| Pomiar temperatury | NTC 100 kΩ NCU18WF104F60RB, polaryzacja przez 100 kΩ | Czujnik na module LED z osobnym powrotem sygnałowym |
| Ograniczanie prądu | TLV9001-Q1, sieć rezystorów i dioda do IADJ | Stopniowe obniżanie prądu bez zwiększania nastawy A0 |
| Awaryjne wyłączenie | TLV1704-Q1, wspólna lokalna linia FAULT_OK | Przegrzanie, przerwa NTC, nadmierne i zbyt niskie napięcie wejścia |

TLV1704 jest zasilany z VCC kontrolera, a nie z VREF. Jego wyjścia otwartego kolektora pracują ze wspólnym podciąganiem do VREF. Histereza korzysta z lokalnej linii FAULT_OK, niezależnej od przewodu PWM. Wszystkie dzielniki wraz z obciążeniem tej linii są rozwiązywane łącznie.

Do normalnego ściągania PWM w modelu należy rezerwować około 5,16 mA, przed uwzględnieniem rzeczywistego spadku diody. To wstępny budżet obciążenia lampy, nie końcowa specyfikacja dla ECU.

## Co rzeczywiście policzono

[Model Python](../analysis/control-a1.py) odczytuje wartości i tolerancje z sieci połączeń. Wymaga `numpy`; uruchomienie: `python analysis/control-a1.py`. [Wyniki](../analysis/control-a1-results.json) zawierają 44 deterministyczne sprawdzenia DC i 250 przypadków Monte Carlo z ustalonym ziarnem losowania.

Sprawdzono pracę ustaloną przy 9/12/16 V, VREF 4,77/4,96/5,15 V i temperaturach −20/25/60/90°C oraz detekcję przerwy i zwarcia czujnika. Monte Carlo obejmuje tolerancje rezystorów, uproszczonego NTC, offset i prądy wejściowe komparatorów oraz parametry modelu ograniczania IADJ. Nie jest to dowód najgorszego przypadku.

Roboczy model nominalny daje około 0,907 A do 75°C, 0,702 A przy 80°C i 0,234 A przy 90°C. To prąd w czasie świecenia, przed mnożeniem przez wypełnienie PWM i przed awaryjnym wyłączeniem. Wartości zależą m.in. od uproszczonego spadku diody i krzywej NTC.

Robocze progi wynikające z obecnej sieci to około 110/100°C dla wyłączenia/powrotu, 18,6/17,1 V dla nadnapięcia i 7,7/8,3 V dla podnapięcia. **Nie przyjmujemy ich jako parametrów lampy.** Służą do oceny układu i zostaną dobrane ponownie po zamknięciu poniższych punktów.

## Wynik przeglądu: co poprawić przed CAD

| Punkt | Ustalenie | Dalsza czynność |
| --- | --- | --- |
| Temperatury | Czujnik mierzy płytkę, a A0 zakłada roboczy cel złącza LED poniżej 105°C w pracy ciągłej. Próg 110°C na płytce sam tego nie zapewnia. | Wyliczyć różnicę złącze–czujnik i bezwładność; dobrać charakterystykę oraz próg awaryjny. Rozdzielić cel trwałości od awaryjnej granicy. |
| NTC na zimno | Przy −40°C nominalny model zgłasza fałszywą przerwę czujnika. To wykryty brak projektu, nie test zaliczony. | Ustalić minimalną temperaturę pracy i skorygować detekcję z pełną krzywą R/T producenta. |
| Pojemność wejścia PWM | Karta BZT52H-C5V1 podaje do 300 pF w swoim punkcie testowym. Samo C1=47 pF nie opisuje rzeczywistego obciążenia. | Uwzględnić pojemności ograniczników, odbiornika i wiązki oraz ich zależność od napięcia; przeliczyć zbocza. |
| Poziom wysoki PWM | Dioda szeregowa i upływności zmniejszają napięcie wysokie. Margines przy zimnej diodzie nie jest potwierdzony. | Sprawdzić narożniki napięcia i temperatury; w razie potrzeby zmienić odbiornik lub podciąganie. |
| FAULT_OK | Margines między maksymalnym niskim wyjściem komparatora a minimalnym progiem opadającym bramki jest mały. | Zweryfikować poziom przy rzeczywistym obciążeniu, zasilaniu i temperaturze; poprawić współpracę układów, jeżeli margines jest niewystarczający. |
| Błędy na PWM | Nie dobrano jeszcze mocy R1 i energii dopuszczalnej dla ograniczników. | Zamknąć ochronę lampy bez deklarowania niezweryfikowanej odporności na zwarcia i impulsy. |
| Rozruch i wyłączanie | Model DC zakłada ustalone VCC i VREF. Nie dowodzi braku błysku ani poprawności działania podczas zaniku zasilania. | Sprawdzić sekwencję zasilania i rzeczywistą reakcję DIM/PDRV/FLT/SS. |
| Impulsy | Cel 10 µs przy 1 kHz pozostaje celem, nie potwierdzoną minimalną szerokością. | Zweryfikować prąd LED i tor wejściowy dynamicznie, a następnie oscyloskopem i fotodiodą. |

Zakres wejściowy 100 Hz–5 kHz nie oznacza 1% jasności przy 5 kHz. Docelowe parametry ECU zostaną podane po zamknięciu tego bloku.

## Dokumentacja producentów

- [TI TPS92692](https://www.ti.com/lit/ds/symlink/tps92692.pdf): lokalne zasilania, DIM, IADJ i reakcje ochronne.
- [TI SN74LVC1G97-Q1, Rev. E](https://www.ti.com/lit/ds/symlink/sn74lvc1g97-q1.pdf): piny, funkcja logiczna i progi Schmitta.
- [TI TLV9001-Q1](https://www.ti.com/lit/ds/symlink/tlv9001-q1.pdf): wzmacniacz do ograniczania IADJ.
- [TI TLV1704-Q1](https://www.ti.com/lit/ds/symlink/tlv1704-q1.pdf): komparatory i poziomy wyjść.
- [Murata NCU18](https://www.murata.com/-/media/webrenewal/products/thermistor/ntc/ncu/ncu18.ashx?cvid=20240402040000000000&la=en): dane NTC; przed zamknięciem wymagana dokładna krzywa R/T.
- [Nexperia BAS116](https://assets.nexperia.com/documents/data-sheet/BAS116.pdf).
- [Nexperia BZT52H](https://assets.nexperia.com/documents/data-sheet/BZT52H_SER.pdf): napięcie, upływność i pojemność ogranicznika.
