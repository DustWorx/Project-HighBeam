# HighBeam — kontrola CAM obu płytek, 31 grudnia 2026

Zapis 2027-01-01. Kontrola dokumentacyjna i cyfrowa; brak potwierdzenia zamówienia, montażu i pomiarów. Nie zastępuje walidacji fizycznej ani nie stanowi zwolnienia do produkcji seryjnej.

## Sterownik B2 (KiCad)

Kontrolowano końcowy komplet z 27.12, 13:11 UTC, opisany w [karcie B2](wydanie-b2.md), nie roboczy komplet 12:41 UTC. Archiwum `HighBeam_B2_Gerber.zip` ma SHA-256 `012ed91baa49e4b10c840c109b46963239ee735580e15fd52c54fd990bf9e05b` i jest identyczne z ZIP-em CAM wewnątrz `HighBeam_B2_KiCad.zip`.

- KiCad CLI 10.0.8: DRC z kontrolą zgodności schematu i PCB, 0 naruszeń, 0 niepołączonych elementów, 0 rozbieżności.
- Ponowny eksport czterech warstw miedzi, obu masek, obu nadruków (z odjęciem maski), obrysu oraz wierceń PTH i NPTH: wszystkie 11 plików zgodne linia po linii po pominięciu metadanych generowania.
- Obrys 94 × 49 mm, FR-4, 4 warstwy, 1,2 mm; projektowany stos Cu 35/15,2/15,2/35 µm. Plik `.gbrjob` deklaruje ENIG; jeśli w zamówieniu wybrano OSP, potwierdzić u producenta właściwe wykończenie. Samo DRC nie dowodzi zgodności z IPC, rzeczywistej obciążalności i niezawodności.

## Osobny moduł LED (Fusion, MCPCB)

Porównano pierwsze archiwum `PCB_LED-LIGHT_Manufacturing_Output.zip` z poprawionym `PCB_LED-LIGHT_CAM_Output.zip` (31.12, eksport 14:39 UTC). Właściciel przesunął RT1 poza podstawę optyki i zmienił przypisanie wyjścia J1.

- Skorygowany Gerber TOP sprawdzono względem netlisty i pozycji padów ODB++: 13/13 sieci i 32/32 pady zgodne; w tej kontroli nie stwierdzono zwarć ani przerw. Osiem emiterów w jednym szeregu, osobna sieć pól termicznych i obwód NTC.
- Obrys 124 × 108 mm, 22 otwory NPTH (6 × Ø4 mm, 8 × Ø2,6 mm i 8 × Ø2,1 mm). Obrys i wiercenia nie zmieniły się względem wcześniejszej wersji. Otwory optyki odpowiadają badanej rodzinie Carclo 10 mm.
- RT1 poza obrysami 12,5 × 12,5 mm optyki; minimalny obliczony odstęp korpusu ok. 1,9 mm (pól RT1 ok. 1,65 mm). Potwierdzić fizyczne spasowanie dokładnie wybranych soczewek, zwłaszcza 10774. Zmiana położenia RT1 nie dowodzi poprawności pomiaru temperatury najgorętszej diody.
- Przekazany właścicielowi `HighBeam_LED_CAM_JLCPCB_2026-12-31.zip` zawiera wyłącznie pięć oryginalnych plików: `copper_top.gbr`, `profile.gbr`, `silkscreen_top.gbr`, `soldermask_top.gbr`, `drill_1_64.xln`. Zweryfikowano identyczność bajtów każdego pliku z poprawionym eksportem. Pominięto mylący `.gbrjob` (deklaruje 2 warstwy mimo jednej rzeczywistej warstwy TOP), dodatkowy ODB++ i pozostałe materiały. Nie zmieniano geometrii. Podgląd kontroli: `HighBeam_LED_CAM_kontrola_2026-12-31.png`.
- W JLCPCB potwierdzić aluminium, 1 warstwę miedzi, 1,6 mm, 1 oz, wszystkie otwory NPTH i pliki produkcyjne. [Możliwości MCPCB producenta](https://jlcpcb.com/pcb-fabrication/metal-core-pcb). Pakiet LED jest odrębny od CAM sterownika B2.

### Interfejs dwóch płytek

| Pin | B2 J2 (JST S4B-PH-K-S) | Moduł LED J1 (JST S4B-PH-SM4-TB, dawniej J3) |
| --- | --- | --- |
| 1 | LED_A | LED_A |
| 2 | LED_K | LED_K |
| 3 | TS | TS |
| 4 | TS_RET | TS_RET |

Przypisanie elektryczne w plikach zgodne. Fizyczna wiązka nie była sprawdzana: przed włączeniem potwierdzić ciągłość i kolejność według numeracji styków na obu końcach, a nie orientacji lewo/prawo. RT1: Murata NCU18WF104F6SRB, 100 kΩ.

### Zakupy, montaż i uruchomienie

Poprawiony eksport Fusion nadal opisuje osiem diod jako XP-G3 (`XPGDWT-B1-0000-00ME2`). Uzgodniony emiter: 8 × Cree XP-G4 `XPGEWT-01-0000-00000HME3` (5000 K, CRI min. 80). Zweryfikowana zgodność wymiarów pól 3,30 × 3,30 mm z zaleceniem XP-G4; przy zakupie i montażu potwierdzić właściwy MPN, polaryzację i geometrię pasty według [karty Cree](https://downloads.cree-led.com/files/ds/x/XLamp-XPG4.pdf). Nie zmieniano BOM w plikach CAD i nie potwierdzono zakupów.

Pierwsze uruchomienie na docelowym radiatorze, z ograniczeniem prądu i uzgodnioną obsadą małej mocy zgodnie z końcowym B2. Standardowy MCPCB 1 oz / 1 W/(m·K) wymaga walidacji termicznej przed próbą 20 W. Zmierzyć rzeczywistą moc/prąd, temperaturę otoczenia, RT1 i temperaturę na odsłoniętym polu przy najbardziej nagrzewających się LED, w docelowej obudowie również przy małym przepływie powietrza. Potwierdzić zachowanie zabezpieczeń termicznych i przerwy LED oraz próby PWM. Progi pozostają nominalne aż do pomiarów.

W przyszłej integracji z ECU oddzielić stałe zasilanie lampy od sygnału otwarty dren PWM. Przerwa przewodu PWM przy włączonym zasilaniu żąda pełnego światła (z zachowaniem lokalnych zabezpieczeń); nie zakładać wyłączenia przy resecie ECU. Test stanów OFF, resetu i ponownego rozruchu pozostaje otwarty.

Powiązane: [status](status.md), [plan](plan-opracowania.md), [karta B2](wydanie-b2.md).
