# A1 — odbiornik PWM i dławik przetwornicy

Obliczenia porównawcze do projektu HighBeam. Dotyczą obecnej propozycji wejścia A1 i nastawy A0 dla ośmiu LED w szeregu, około 0,91 A. Dobór elementów pozostaje roboczy.

## Tor PWM

Model obejmuje podciąganie 1 kΩ, rezystor szeregowy 4,7 kΩ, pojemność przewodu i całkowitą pojemność za rezystorem szeregowym. Kondensator na schemacie ma 47 pF. Dioda BZT52H-C5V1 ma w karcie do 300 pF w jej punkcie pomiarowym. Scenariusz 400 pF reprezentuje łączne obciążenie wraz z elementami ochrony i wejściem bramki. Wartość 100 pF pokazuje, ile dałaby zmiana ogranicznika. Model zakłada efektywne poziomy wysokie 3,8 i 4,3 V, poziom niski 0,3 V oraz badawcze progi Schmitta 3,6/1,0 V.

| Polecenie świecenia | Wypełnienie w przykładzie | Wynik w 12 scenariuszach RC | Najdłuższe narastanie i jego wynik |
| --- | --- | --- | --- |
| 2 µs | 1% przy 5 kHz | 9 impulsów nie przekracza progu załączenia | Brak załączenia logiki |
| 10 µs | 1% przy 1 kHz | 12 impulsów przekracza próg | 8,14 µs do progu, 4,83 µs stanu wysokiego na wyjściu logiki |
| 20 µs | 2% przy 1 kHz | 12 impulsów przekracza próg | 8,14 µs do progu, 14,88 µs stanu wysokiego na wyjściu logiki |

Przy przewodzie 1 nF i poziomie wysokim 3,8 V zmniejszenie obciążenia za rezystorem z 400 do 100 pF daje 6,92 µs stanu wysokiego zamiast 4,83 µs dla polecenia 10 µs. Kolejna iteracja powinna zatem zmniejszyć pojemność ogranicznika i poprawić margines stanu wysokiego. Pojemność oraz upływność ogranicznika, spadek napięcia na diodzie podciągania na zimno i odporność na zwarcie przewodu wymagają wspólnego sprawdzenia.

Jako punkt startowy prób proponujemy 1 kHz i pomiary przy 10, 20 i 50 µs. Ustalony minimalny czas ma wynikać z impulsu prądu i strumienia światła. Obecne wyniki opisują wyłącznie odbiornik w modelu o stałych pojemnościach. Stan niski przewodu przy opadaniu jest w nim wymuszany natychmiast. Model nie uwzględnia nieliniowości ograniczników ani rozruchu przetwornicy.

## Dławik i limit prądu

Kandydat **Coilcraft XAL1080-223MED** ma 22 µH ±20% oraz DCR maks. 24,5 mΩ w 25°C. W danych producenta spadek indukcyjności o 20% wypada przy 6,6 A, a o 30% przy 9,0 A, w obu przypadkach w 25°C. Wstępnie pasuje do pracy ustalonej. W modelu A0 prąd szczytowy wynosi do 4,323 A.

Przy rezystorze pomiarowym 43 mΩ ±1% górny próg komparatora IS dla wysokiego DIM, 270 mV, odpowiada 6,34 A. Zapas do punktu spadku indukcyjności o 20% wynosi zaledwie 0,26 A w 25°C, przed uwzględnieniem zwłoki, filtra i temperatury. Karta TPS92692 dokumentuje też drugi próg 665–735 mV i jego udział bezpośrednio po zboczu PWM. Przeliczenie 735 mV na 17,27 A pokazuje różnicę między progami. Prąd rzeczywisty zależy od przebiegu przejściowego, a w ustalonym stanie niskim DIM klucz nie przełącza.

Do pełnego schematu kandydat wymaga oszacowania prądu po zboczu PWM i przy rozruchu oraz oceny indukcyjności w temperaturze. Przed zwolnieniem PCB należy uwzględnić filtr IS, czas blankingu, kompensację zbocza i elementy toru mocy. Do doboru kondensatorów A0 wskazuje także około 1,52 A RMS maksymalnego prądu tętnień na wyjściu w modelu i wymaga co najmniej 20 µF po uwzględnieniu polaryzacji.

## Odtworzenie wyników

Po wygenerowaniu wyników A0 uruchom `node analysis/a1-timing.mjs`. [Wyniki A1](../analysis/a1-timing-results.json) mają 12 przypadków łącznie z progami i założeniami.

- [TI TPS92692, sekcje 7.5, 8.3.7 i 8.3.10](https://www.ti.com/lit/ds/symlink/tps92692.pdf)
- [TI SN74LVC1G97-Q1, progi wejściowe](https://www.ti.com/lit/ds/symlink/sn74lvc1g97-q1.pdf)
- [Nexperia BZT52H, pojemność diody](https://assets.nexperia.com/documents/data-sheet/BZT52H_SER.pdf)
- [Coilcraft XAL1080-223MED, prądy i DCR w 25°C](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal1080/xal1080-223/)
