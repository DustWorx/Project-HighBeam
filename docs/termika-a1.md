# HighBeam A1 - termika modułu LED

Właściciel 2026-11-29 przyjął nominalne progi pierwszego prototypu. [Zmiany połączeń](../hardware/thermal-a1.json) odnoszą się do [sterowania A1](../hardware/control-a1.json). Prąd nominalny w impulsie wynosi 0,907 A. NTC na module LED ma osobny powrót `TS_RET` do masy analogowej przy sterowniku. Prąd LED wraca przewodem `LED_K`.

## Budżet temperatur

Przy górnym scenariuszu Vf 3,6 V i obliczonym prądzie około 0,99 A przyjęto całą moc elektryczną LED za ciepło do wymiarowania. Daje to około 3,6 W na emiter. Typowe 1,3 K/W złącze–pole lutownicze daje około 4,7°C różnicy. Przydzieliłem 15°C łącznie między najgorętszym złączem a NTC. Z tego pozostaje ok. 10°C na rozkład temperatury w płytce, położenie i bezwładność czujnika oraz zapas związany z przyjęciem typowego Rθ. Budżet wymaga pomiaru po złożeniu. Przy celu A0 105°C na złączu górny próg awaryjny NTC ma mieścić się w 90°C. Większy gradient wymaga obniżenia progów lub poprawy chłodzenia.

Punkt odniesienia dla obudowy to opór cieplny podstawy do otoczenia około **1 K/W** z założeń A0 (75°C na podstawie, 40°C otoczenia, 35 W do odprowadzenia). Weryfikację wykonamy też bez wymuszonego przepływu. Czujnik umieszczamy na module po stronie LED, blisko pola lutowniczego emitera w najcieplejszym przewidywanym rejonie okręgu. Najcieplejsze miejsce potwierdzi przegląd rozmieszczenia i pomiar po montażu.

## Połączenia i nastawy prototypu

NTC `NCU18WF104F6SRB` jest wariantem Murata AEC-Q200. R10 = 220 kΩ zasila czujnik. U3A jako wtórnik odłącza od `TS` obciążenie układu histerezy i wzmacniacza. U3B z D3 nadal ogranicza IADJ. U4A wyłącza lampę przez `FAULT_OK` przy przegrzaniu lub zwarciu przewodów czujnika. U4B wykrywa przerwę, porównując surowe `TS` z odniesieniem blisko VREF. Dla −40°C model daje 49 mV minimalnego odstępu sprawnego czujnika od progu przerwy, a dla przerwy 43 mV odstępu po stronie usterki. Założony łączny prąd upływu wejścia i PCB to ±100 nA. Zawilgocenie PCB może go zmienić.

| Temperatura NTC | Oczekiwana reakcja nominalna |
| --- | --- |
| Około 70°C | Początek ograniczania prądu |
| 75°C | Około 0,72 A przed wyłączeniem |
| 80°C | Około 0,57 A przed wyłączeniem |
| 83,5°C | Wyłączenie, zakres modelu 77,9–89,7°C |
| 74,6°C przy stygnięciu | Powrót, zakres modelu 70,1–80,9°C |

Nakładanie zakresów dotyczy różnych kombinacji tolerancji. W tym samym badanym przypadku próg powrotu jest niższy od progu wyłączenia. Blokada przez inny kanał `FAULT_OK` może zmienić próg, przy którym przestaje być aktywny kanał termiczny. Lampa wraca do pracy po ustąpieniu wszystkich przyczyn blokady i jeśli PWM zezwala na świecenie.

Obliczenia używają modelu β z szeroką obwiednią ±5% jako przybliżenia pełnej charakterystyki R/T. Nominalny wariant zakłada spadek D3 równy 0,20 V, a wpływ spadku porównano dla 0,10–0,35 V. Spadek i upływ D3 zależą od temperatury. Przy tych rezystancjach rzeczywisty prąd i temperaturę pierwszego ograniczania zweryfikujemy z prototypem. Do prób użyjemy podstawienia rezystancji NTC, a następnie pomiaru czujnika wraz z termoparami na kilku polach lutowniczych przy pełnej mocy i ograniczonym przepływie. Sprawdzimy krótkie obciążenie na zimnym module, przypadek stopniowego grzania, przerwę, zwarcie i cykle wyłączenie–powrót.

Odtworzenie obliczeń poleceniem `node analysis/a1-thermal.mjs`.

- [Cree XLamp XP-G4, charakterystyka termiczna i pole termiczne](https://downloads.cree-led.com/files/ds/x/XLamp-XPG4.pdf)
- [Murata NCU18 S, NCU18WF104F6SRB](https://www.murata.com/-/media/webrenewal/products/thermistor/ntc/ncu/ncu18-s.ashx?cvid=20240402040000000000&la=en-sg)
- [TI TLV9002-Q1, wzmacniacz i numeracja pinów](https://www.ti.com/lit/ds/symlink/tlv9002-q1.pdf)
- [TI TLV1704-Q1, komparatory i warunki wyjść](https://www.ti.com/lit/ds/symlink/tlv1704-q1.pdf)
