# HighBeam A1 — automatyczny powrót po przerwie LED

Właściciel zaakceptował automatyczną próbę powrotu po rozładowaniu COUT i z łagodnym rozruchem. [REQ-017](wymagania.md)

## Układ do schematu

W [sieci połączeń](../hardware/retry-a1.json) komparator U5 TLV1701-Q1 i wyjście FLT TPS92692 współdzielą linię otwartego drenu `RESTART_OK`. Rezystor 4,7 kΩ podciąga ją do VREF. Gdy OVP wykryje wzrost napięcia po rozwarciu LED, sterownik wyłącza GATE i PDRV oraz ściąga FLT do masy. Stan niski na `RESTART_OK` obniża próg U5 przez dodatnie sprzężenie zwrotne. U5 podtrzymuje wówczas blokadę aż do spadku napięcia mierzonego bezpośrednio na COUT, przed szeregowym MOSFET-em LED.

Inwerter Schmitta U6 i Q5 BSS138AK-Q realizują w tym czasie oddzielne ściąganie SS do masy przez 100 Ω. Gdy napięcie spadnie poniżej progu U5 i FLT zwolni linię, Q5 wyłączy się. SS uruchomi ponowny soft start, jeśli wejście DIM zezwala na świecenie. Kondensator SS 100 nF daje około 8 ms według wzoru TI. Przy upływności i włączaniu z małym wypełnieniem czas rzeczywisty trzeba zmierzyć. R66 22 kΩ stale rozładowuje COUT. Ma budżet co najmniej 0,25 W, aby uwzględnić temperaturę i tolerancje.

| Warunek | Stan `RESTART_OK` | Skutek |
| --- | --- | --- |
| Brak usterki i rozruch ze wstępnie naładowanym wyjściem poniżej dolnego progu | Wysoki po zwolnieniu FLT | Sterownik pracuje zgodnie z DIM i pozostałymi zabezpieczeniami |
| Zadziałanie natywnego OVP i aktywny FLT | Niski | SS ściągnięte do masy, wstrzymany start i PDRV wyłączony |
| FLT zwolniony, COUT nadal powyżej progu powrotu | Niski wskutek podtrzymania przez U5 | Wyjście dalej się rozładowuje |
| COUT poniżej progu powrotu, FLT zwolniony | Wysoki | Możliwy soft start |

Komparator może sam wymusić blokadę, jeśli napięcie wyjściowe przekroczy jego wyższy próg. Każdy sygnał FLT przy już naładowanym wyjściu może uruchomić tę samą procedurę. To konsekwencja proponowanego połączenia, którą trzeba ocenić także przy ograniczeniu prądu i krótkich impulsach PWM. Obecny sygnał `FAULT_OK` ochrony lokalnej ma odrębny tor do DIM.

## Obliczenia i granice

| Parametr | Wynik modelu |
| --- | ---: |
| Próg zwolnienia blokady po rozładowaniu COUT | 18,28 V nominalnie, 16,78–21,57 V w badanych narożnikach |
| Zapas dolnej granicy progu względem wejścia 16 V przyjętego dla A0 | 0,78 V |
| Dodatkowy próg zadziałania U5 przy normalnie wysokim `RESTART_OK` | 34,91 V nominalnie, 33,26–36,41 V w badanych narożnikach |
| Zapas dolnej granicy tego progu względem wyjścia 29,26 V w obwiedni A0 | 4,00 V |
| Rozładowanie od progu natywnego OVP do zwolnienia blokady | 0,17–0,74 s |
| Moc rezystora 22 kΩ przy najwyższym obliczonym progu natywnego OVP | 53 mW |

Dla U5 przeliczono 4096 kombinacji tolerancji rezystorów, VREF, offsetu i prądów wejściowych. Stan niski `RESTART_OK` przyjęto jako 0–0,9 V, a budżet upływności stanu wysokiego to 10 µA. Obliczone obciążenie wyjść w stanie niskim sięga 1,13 mA. W katalogu U6 wartości odniesienia progów to 1,41 V dla minimalnego progu opadającego w punkcie 4,5 V i 3,33 V dla maksymalnego progu narastającego w punkcie 5,5 V. Model daje co najmniej 4,65 V w stanie wysokim. Należy zweryfikować poziomy podczas narastania zasilania oraz przy małym przesterowaniu U5.

Przy 12,8 µA prądu SS, rezystorze 100 Ω i zapasie 25 Ω na nagrzany klucz model daje ok. 1,6 mV na SS. Po wyłączeniu Q5 ważna jest upływność. Przyjęcie 5 µA z punktu katalogowego Q5 przy 125°C oraz 0,5 µA na kondensator i PCB zostawia 1,5 µA z minimalnych 7 µA źródła SS. Rzeczywiste upływy i czas ładowania SS należy sprawdzić przy końcowych temperaturach i napięciu. Czas 0,17–0,74 s dotyczy wyłącznie obliczonego rozładowania. Do pełnego czasu powrotu dochodzi zachowanie FLT, rozruch i polecenie PWM.

Zakres 16,78–21,57 V jest wynikiem analizy statycznej, przed pomiarem impulsu przy ponownym dołączeniu. Przy wejściu przekraczającym dolny próg ścieżka przez dławik i diodę może zatrzymać rozładowanie powyżej progu. Przerwa ustępująca przed zadziałaniem OVP również wymaga osobnego sprawdzenia. Dlatego próbę ponownego dołączenia wykonamy przed OVP, w czasie blokady i po zwolnieniu. W każdym przypadku trzeba zmierzyć VOUT, prąd LED, prąd klucza, SS i PDRV.

Odtworzenie: `node analysis/calculate.mjs`, następnie `node analysis/a1-retry.mjs`.

- [TI TPS92692, OVP, FLT i SS](https://www.ti.com/lit/ds/symlink/tps92692.pdf)
- [TI TLV1701-Q1, wyjście i wejścia komparatora](https://www.ti.com/lit/ds/symlink/tlv1701-q1.pdf)
- [TI SN74LVC1G14-Q1, progi Schmitta](https://www.ti.com/lit/ds/symlink/sn74lvc1g14-q1.pdf)
- [Nexperia BSS138AK-Q, prąd upływu i rezystancja kanału](https://assets.nexperia.com/documents/data-sheet/BSS138AK-Q.pdf)
