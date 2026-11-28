# HighBeam A1 — punkt pracy dla wybranych LED

Właściciel potwierdził 8 × Cree XLamp XP-G4 `XPGEWT-01-0000-00000HME3` w szeregu. Emitery 5000 K, CRI minimum 80, są rozmieszczone na okręgu. Średnica wynika z dopasowania modułu LED do obudowy i radiatora. Nominalny prąd 0,907 A przy RCS = 0,110 Ω pozostaje nastawą do pierwszych prób.

## Napięcie i moc

Model interpoluje typowe napięcia przewodzenia 2,80 V przy 700 mA i 2,92 V przy 1 A, oba dla 85°C, oraz stosuje typowy współczynnik temperaturowy −1,3 mV/°C. Napięcie wyjścia boost obejmuje szereg LED, rezystor pomiarowy i założony spadek na szeregowym MOSFET. Poniższe temperatury to temperatury złączy LED użyte do porównania. Wiersze zakładają pełny zadany prąd bez aktywnego ograniczania termicznego i sprawność 90%.

| Temperatura złącza LED | Napięcie szeregu 8 LED | Napięcie na wyjściu boost | Szacowany pobór całej lampy |
| --- | ---: | ---: | ---: |
| −20°C | 24,16 V | 24,57 V | 24,55 W |
| 25°C | 23,69 V | 24,10 V | 24,08 W |
| 85°C | 23,06 V | 23,48 V | 23,45 W |
| 105°C | 22,86 V | 23,27 V | 23,24 W |

Do wymiarowania pozostaje obwiednia A0 z założonym Vf 2,7–3,6 V na LED i zasilaniem 9–16 V. Daje ok. **29,26 V** na wyjściu boost, **33,05 W** poboru i **4,32 A** prądu szczytowego dławika w pracy ustalonej. Margines wobec roboczego celu 35 W to **1,95 W** w tym modelu. Szacunek temperatury LED trzeba odnieść do miejsca pomiaru. Nawet przy typowej rezystancji 1,3 K/W między złączem a polem lutowniczym maksymalny punkt modelu daje około 4,7°C różnicy, gdy całe 3,61 W na LED przyjmiemy jako ciepło. Dochodzi do tego nieznana jeszcze różnica od pola lutowniczego do NTC i radiatora.

## Kandydaci do dalszych obliczeń

| Blok | Propozycja | Zapas w modelu i kolejna weryfikacja |
| --- | --- | --- |
| Pojemność wyjściowa | Panasonic `EEH-ZT1J470P`, 47 µF / 63 V, z lokalnymi kondensatorami ceramicznymi przy pętli przełączającej | Dolna granica początkowej tolerancji to 37,6 µF. Szacunek w narożniku A0 po uwzględnieniu tętnień prądu dławika to ok. 1,54 A RMS. Panasonic podaje 2,4 A RMS przy 125°C i 1,5 A RMS przy 135°C, przy 100 kHz. Sprawdzimy ESR, podział prądu z ceramiką i przyrost temperatury w pracy PWM. |
| OVP wyjścia boost | Dzielnik 130 kΩ / 5,10 kΩ, oba 1%, pomiar na kondensatorze przed szeregowym MOSFET-em | Nominalne zadziałanie przy 32,53 V. Obliczone granice 31,05–34,08 V dają co najmniej 1,79 V zapasu względem 29,26 V w pracy ustalonej. Nominalny próg powrotu to 29,93 V. Do sprawdzenia pozostaje wzrost napięcia przy rozwarciu, rozładowanie kondensatora, powrót do pracy oraz współdziałanie OVP, FLT, SS i PDRV. |

Pojemność, dzielnik OVP i wartość RCS są propozycjami do schematu i pomiarów. Dobór kompensacji trzeba zaktualizować dla rzeczywistego COUT, rezystancji dynamicznej szeregu LED i całości zabezpieczeń. Zmierzone prądy impulsowe i napięcia zdecydują o zapasie dławika i kluczy przy rozruchu oraz zmianach PWM.

Odtworzenie obliczeń: `node analysis/calculate.mjs`, następnie `node analysis/a1-power.mjs`.

- [Cree XLamp XP-G4 — dane elektryczne, cieplne i bin HME3](https://downloads.cree-led.com/files/ds/x/XLamp-XPG4.pdf)
- [Panasonic EEH-ZT1J470P — parametry kondensatora](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/lineup/conductive-polymer-hybrid-aluminum-electrolytic/series/135818/model/135862)
- [TI TPS92692 — dobór COUT oraz progi i reakcje OVP](https://www.ti.com/lit/ds/symlink/tps92692.pdf)
