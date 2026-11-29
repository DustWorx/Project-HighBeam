# HighBeam A1 - zasilanie i stopień mocy

[Sieć połączeń](../hardware/power-a1.json) uzupełnia warianty PWM, termiki i automatycznego powrotu. Założenie do pierwszych prób to **9–16 V DC na J1**. Zakres i energia impulsów w rzeczywistej wiązce pozostają do pomiaru.

## Wejście

J1 ma trzy funkcje: 1 VBAT, 2 GND, 3 PWM_WIRE. Oznaczenia pinów są funkcjonalne do czasu doboru obudowy złącza. D5 jest TVS-em dwukierunkowym na zaciskach. U8 LM74800-Q1 steruje Q3 i Q4 połączonymi wspólnym drenem. Q3 zapewnia drogę o niskim spadku podczas normalnej pracy i odcina przepływ przy odwróceniu biegunów. Q4 odcina zasilanie części boost po przekroczeniu progu U8. U4C/U4D nadal monitorują **VIN za Q4** i wymuszają niski DIM przez U2 przy swojej usterce napięciowej.

| Parametr | Wartość w modelu |
| --- | --- |
| Odcięcie U8 na IDEAL_C | 18,87 V nominalnie, 17,96–19,80 V w obwiedni |
| Powrót U8 na IDEAL_C | 17,32 V nominalnie, 16,40–18,12 V w obwiedni |
| Prąd ładowania pojemności z C73 = 10 nF | 0,55 A nominalnie, 0,27–1,03 A w modelu samego ładowania |
| Budżet spadku na Q3 i Q4 przy 4 A | 0,18 V przy założonych 45 mΩ łącznie na gorąco |

U8 mierzy punkt IDEAL_C. Aby odnieść progi do J1, uwzględnij spadek i dynamikę Q3. Model prądu ładowania uwzględnia pojemność wejścia boost i COUT ładowany przez L1/D4, prąd źródła HGATE i tolerancję C73. Prąd obciążenia po załączeniu sterownika może się nałożyć na ładowanie. Dlatego start przy 9 V, przejście przez UVLO, SOA Q4 i zakłócenia przy wpinaniu przewodu wymagają prób. EP/RTN U8 lutujemy do izolowanego pola, bez łączenia z masą. PowerPAD U1 łączymy z GND.

D5 TPSMC28CA-EVR ma punkt katalogowy 45,4 V przy impulsie 33 A. O rzeczywistym przepięciu decydują impedancja źródła, energia impulsu i indukcyjności połączeń. Wartość wystarcza do wstępnego porównania części. Przy walidacji mierzymy równocześnie VBAT, VIN, BOOST_OUT oraz napięcia kluczy. Odporność na impuls zasilania zostanie przyjęta po uzgodnieniu obwiedni i próbach.

## Stopień boost i odcięcie LED

Prąd z VIN płynie do BOOST_OUT przez L1/D4 również przy wyłączonym Q1. Q2 jest szeregowym P-MOSFET-em między shuntem LED i anodą szeregu. Jego źródło łączy się z dolnym zaciskiem R51, a dren z LED_A. Tak zorientowana dioda podłożowa blokuje kierunek od COUT do LED przy wyłączonym Q2. TPS92692 wyłącza Q2 przez PDRV przy niskim DIM i w trybie blokady przez SS. U8 oraz Q3/Q4 odcinają energię po stronie wejścia niezależnie od stanu klucza boost.

R47 i R51 prowadź Kelvinem odpowiednio do IS/GND i CSP/CSN. C47 pozostaje DNP na pierwszą próbę, żeby nie opóźniać dodatkowo detekcji skoku prądu LED. C48 to 47 µF/63 V, C49–C50 są ceramiką 2,2 µF/100 V nominalnie. R45/R46 ustalają próg OVP, a U5/U6/Q5 z arkusza powrotu utrzymują blokadę do rozładowania COUT. Napięcie VCC przy GATE oraz czasy pracy PDRV zależą od rzeczywistej obsady i temperatury.

**Natychmiastowy impuls przy zwarciu LED jest nadal otwartym punktem projektu.** COUT = 65 µF przy 34,08 V przechowuje około 38 mJ. Część tej energii może przepłynąć przez Q2 i R51 zanim FLT/SS odłączy obciążenie. Weryfikację zaczynamy od obciążenia z kontrolowaną rezystancją i pomiaru VDS, prądu i czasu do rozłączenia. Z wyników dobierzemy zapas SOA Q2 i R51, a w razie potrzeby dodatkowe szybkie odcięcie. Osobna weryfikacja dotyczy szczytu prądu dławika przy przejściu z DIM niskiego do wysokiego. Te punkty blokują zwolnienie płytek.

## Odtworzenie

Model uruchomisz poleceniem `node analysis/a1-input-guard.mjs`. Schemat z ośmioma arkuszami A3 generuje polecenie `python hardware/render-a3.py HighBeam_A1_schemat_arkusze_A3.pdf` (Python z ReportLab i fontami Arial). Porty o tej samej nazwie oznaczają tę samą sieć. Numery pod portem wskazują pozostałe arkusze tej sieci i działają jako odsyłacze w PDF. Kropka wskazuje elektryczne połączenie przewodów.

| Arkusz | Obwód |
| --- | --- |
| 1 | Wejście 12 V i zabezpieczenia |
| 2 | Przetwornica boost i wyjście LED |
| 3 | Sterownik TPS92692-Q1 |
| 4 | Odbiornik PWM |
| 5 | Ochrona termiczna |
| 6 | Nadzór napięcia VIN |
| 7 | Powrót po przerwie szeregu LED |
| 8 | Moduł LED i czujnik NTC |

Przed PCB porównamy sieci odtworzone w Fusion z PDF i wykonamy ERC. Typy złączy, obudowa i wymiar okręgu LED pozostają do doboru.

- [TI LM7480-Q1, piny, progi i układ ze wspólnym drenem](https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf)
- [TI TPS92692-Q1, rysunek aplikacyjny boost i zabezpieczenia](https://www.ti.com/lit/ds/symlink/tps92692.pdf)
- [Vishay SQJ402EP, MOSFET-y Q3/Q4](https://www.vishay.com/docs/67997/sqj402ep.pdf)
- [Littelfuse TPSMC-EVR, charakterystyka D5](https://www.littelfuse.com/assetdocs/tvs-diode-tpsmc-evr-datasheet?assetguid=d93b0b43-49c2-48b5-acf8-b4c9837f5500)
