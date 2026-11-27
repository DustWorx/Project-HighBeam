# Wariant elektryczny A0

Data: 2026-11-27. Status: **wariant do dalszego projektu schematu, bez zwolnienia do zamawiania PCB lub montażu**.

## 1. Architektura

Jeden szereg ośmiu białych LED, jedna przetwornica stałoprądowa boost, ściemnianie szeregowym P-MOSFET-em. Bez procesora w lampie. Pozycja/mijania/drogowe są nastawami jasności w ECU. LED nie zmieniają rozsyłu między trybami.

Proponowane dwie płytki:

- moduł LED na podłożu metalowym, połączony z radiatorem i wyposażony w czujnik temperatury;
- driver na FR-4 z wejściem zasilania i wejściem PWM. Liczba warstw i wymiary pozostają do wyboru podczas layoutu.

Podział jest propozycją konstrukcyjną projektanta; nie był jeszcze przedmiotem oddzielnego zatwierdzenia właściciela. Celem jest ograniczenie oporu cieplnego modułu LED i ułatwienie uruchamiania drivera.

```mermaid
flowchart TD
    P["12 V / GND"] --> IN["Ochrona i filtr wejścia lampy"]
    IN --> BOOST["Stopień boost: L1, Q1, D1, COUT"]
    BOOST --> CS["RCS: pomiar prądu LED"]
    CS --> DIMFET["Q2: szeregowy P-MOSFET"]
    DIMFET --> LED["8 LED w szeregu na module metalowym"]
    CS --> CTRL["TPS92692-Q1"]
    CTRL --> BOOST
    CTRL --> DIMFET
    PWM["PWM open-drain z ECU"] --> RX["Lokalny pull-up i odbiornik PWM"]
    RX --> CTRL
    NTC["Temperatura modułu LED"] --> CTRL
```

To schemat funkcjonalny, nie schemat połączeń elektrycznych.

## 2. Dobór części głównych

| Funkcja | Kandydat | Powód wyboru / warunek |
| --- | --- | --- |
| LED | Cree XLamp XP-G4 Standard, 8 sztuk szeregowo | Jedna gałąź i równy prąd wszystkich LED. 5000 K / minimum 70 CRI to propozycja, nie wymaganie właściciela. Dokładny kod zakupu pozostaje otwarty. |
| Kontroler | TI TPS92692-Q1 | Zewnętrzny stopień boost, analogowe ograniczanie prądu oraz bezpośrednie PWM. Lokalny VREF służy jako kandydat źródła podciągania. |
| Główny MOSFET boost | TI CSD18543Q3A | 60 V i niewielki ładunek bramki; wymaga sprawdzenia strat na gorąco oraz pól lutowniczych VSON. |
| Szeregowe ściemnianie | Diodes DMPH6250SQ-7 | P-MOSFET 60 V o mniejszym ładunku bramki niż duży tranzystor o bardzo niskim RDS(on). Sprawdzenie temperatury SOT-23 i czasów impulsów pozostaje wymagane. |
| Prostownik boost | ST STPS5L60S | Schottky 60 V / 5 A w SMC. Sprawdzić upływność przy temperaturze i straty na PCB. |
| Dławik | 22 µH, ekranowany; dokładny MPN otwarty | Obowiązuje zapas wobec prądu granicznego i impulsów, również na gorąco. Dobór wyłącznie z wartości Isat przy 25°C jest niewystarczający. |

AEC elementu nie oznacza zgodności kompletnej lampy z normą ani homologacji.

## 3. Punkt pracy i moc

Do pierwszego uruchomienia wybrano roboczo:

- RCS = **0,110 Ω**, tolerancja 1%, moc co najmniej 0,5 W; połączenia pomiarowe Kelvina;
- IADJ z VREF przez 25,5 kΩ / 10 kΩ, nominalnie około 1,397 V;
- nominalny prąd LED około **0,907 A**;
- możliwość zmiany nastawy przez wartości rezystorów, bez zmiany architektury.

Wyniki są generowane przez [skrypt](../analysis/calculate.mjs) z [jawnych założeń](../analysis/inputs.json). Wartości poniżej są wynikiem modelu, a nie pomiaru.

| RCS | Prąd nominalny | Pobór typowy przy założeniu 90% sprawności | Skrajny pobór w przyjętej obwiedni |
| --- | ---: | ---: | ---: |
| 0,110 Ω | 0,907 A | 23,75 W | 33,05 W |
| 0,100 Ω | 0,998 A | 26,10 W | 36,34 W |
| 0,091 Ω | 1,097 A | 28,67 W | 39,91 W |

Obwiednia uwzględnia założone 2,7–3,6 V na LED, zmienność VREF, tolerancje dzielnika i RCS, budżet błędu prądu oraz sprawność do 88%. Przedział Vf i sprawność są **założeniami projektowymi**, nie gwarantowanymi parametrami kompletnego rozwiązania. Suma strat została ujęta w założonej sprawności stopnia, z dodatkowym budżetem 0,2 W.

Z tego powodu pierwszy prototyp ma łagodniejszą nastawę. Większy prąd można przyjąć po pomiarze rzeczywistych LED, poboru na zimno i gorąco oraz temperatury. Cel 30–35 W jest górnym budżetem, nie wymogiem osiągnięcia co najmniej 30 W. Nie zastosowano jeszcze aktywnego ograniczenia mocy wejściowej, więc nie deklarujemy bezwarunkowego limitu 35 W dla dowolnych parametrów części.

Wyższy wariant wcześniejszego oszacowania 1,2 A nie jest przyjętą nastawą A0.

## 4. Stopień mocy — start do schematu

| Parametr | Wartość robocza | Ograniczenie |
| --- | --- | --- |
| Praca ustalona VIN | 9–16 V | Założenie projektanta; nie pomiar instalacji |
| Częstotliwość przełączania | około 390 kHz, RT 20 kΩ | Inna niż częstotliwość wejścia ściemniania |
| Dławik | 22 µH | W analizie użyto 14,08 µH po tolerancji i dodatkowym budżecie spadku indukcyjności |
| Czujnik prądu klucza RIS | 0,043 Ω, 1%, co najmniej 1 W | Sprawdzić grzanie i filtry pomiaru |
| Kondensatory wyjściowe | co najmniej 20 µF efektywnie przy napięciu pracy, 50 V | Rzeczywisty dobór wymaga wykresów DC bias oraz dopuszczalnego prądu tętnień |
| RRAMP | 249 kΩ do GND | Tryb bezpośredniego zewnętrznego PWM |
| VCC / VREF | po 2,2 µF przy układzie | Dobór obudowy i ESR według wymagań kontrolera |
| VIN kontrolera | 10 Ω + 100 nF | Filtr zasilania IC, nie szeregowy rezystor toru mocy |

Próg RIS i minimalny zapas w modelu należy odczytywać z aktualnego `results.json`. Analiza obejmuje pracę ustaloną CCM; nie potwierdza prądu rozruchowego, impulsu po włączeniu PWM ani odporności na zwarcie. Kontroler zmienia zachowanie limitu prądu między stanami PWM — to wymaga uwzględnienia przy analizie przejść.

Ochrona lampy obejmie zamianę biegunów, przepięcia na zaciskach oraz wyłączenie LED przy błędach. W boost należy osobno rozwiązać przypadek VIN większego od napięcia szeregu LED: samo wyłączenie głównego klucza nie odcina ścieżki przez dławik i diodę. Nie wybieramy TVS wyłącznie z napięcia nominalnego 12 V.

Pin FLT wymaga rzeczywistej reakcji ochronnej po stronie lampy. Sam odczyt flagi lub pozostawienie jej niepodłączonej nie jest zabezpieczeniem przed każdym zwarciem LED. Powiązanie FLT/SS, OVP i szeregowego MOSFET-a zostanie zamknięte na schemacie.

## 5. Wejście PWM lampy

Wiązka zewnętrzna ma trzy funkcje: zasilanie dodatnie, masa, przewód PWM. W A0 projektujemy lokalny pull-up i odbiornik wejściowy; obciążenie, zabezpieczenie i odczyt po stronie ECU są poza zakresem.

Warunki do przyjęcia na schemacie:

1. Pull-up jest zasilany również przy ciągłym poleceniu wygaszenia LED. Zwolnienie przewodu przez ECU musi ponownie załączyć lampę bez cyklu zasilania.
2. Rozważane 2,2 kΩ / 4,7 kΩ zamiast automatycznego przyjęcia 10 kΩ. Wartość końcowa wynika z ochrony wejścia, progów i dopuszczalnej pojemności.
3. Ochrona wejścia ma nie dopuścić do uszkodzenia lampy ani niekontrolowanego podniesienia jej lokalnej szyny logiki przy zwarciu przewodu do plusa.
4. Tolerancja różnicy mas dotyczy dodatniego i ujemnego napięcia. Odbiornik z histerezą jest kandydatem do regeneracji zboczy; jego wybór nie jest jeszcze zamknięty.
5. Podstawowy cel do weryfikacji: impulsy 10 µs przy 1 kHz. Zakres wejścia 100 Hz–5 kHz nie oznacza automatycznie 1% wypełnienia w całym zakresie.
6. Pomiar LED prądem i fotodiodą musi potwierdzić rzeczywiste impulsy, poziom zerowy i brak błysków przy rozruchu.

Przykład z modelu RC: samo 10 kΩ i 1 nF, przy podciąganiu 4,77 V i nominalnym progu 2,49 V, daje około 7,4 µs narastania. Nie jest to wystarczająca podstawa do deklaracji wiernego odwzorowania impulsu 10 µs. Model RC nie obejmuje końcowego odbiornika, zabezpieczeń ani obciążeń zewnętrznych.

Końcowa specyfikacja dla ECU powstanie po weryfikacji wejścia. Poda napięcia i progi, prąd ściągania, pojemność/obciążenie, częstotliwości, minimalne czasy stanów oraz polaryzację i zachowanie przy przerwie.

## 6. Termika i montaż

Roboczy budżet dla radiatora: do **35 W ciepła** jako zachowawcze obciążenie projektowe, temperatura otoczenia 40°C i docelowa temperatura podstawy 75°C. Oznacza to około **1 K/W podstawy do otoczenia**. Nie jest to oszacowanie faktycznej mocy cieplnej samych LED; światło opuszcza lampę, a część strat występuje na driverze.

Osobno trzeba policzyć spadki temperatury między złączem LED, polem lutowniczym, podłożem i radiatorem. Roboczym celem jest temperatura złącza poniżej 105°C w długotrwałej pracy; granica końcowa wynika z analizy trwałości i pomiaru, nie z samego absolutnego maksimum z karty.

Czujnik temperatury będzie na module LED. Ograniczanie prądu ma działać lokalnie, niezależnie od ECU. Nastawy, charakterystyka oraz reakcja na przerwę/zwarcie czujnika pozostają do zamknięcia. Wbudowane wyłączenie termiczne kontrolera nie mierzy temperatury LED.

Pola cieplne LED, PowerPAD i VSON wymagają poprawnego lutowania pod elementem. Dobór procesu montażu jest otwarty; własny montaż nie oznacza automatycznie montażu wyłącznie lutownicą kolbową.

## 7. Co sprawdzono i co jest następne

Wykonano przegląd dokumentacji producentów i powtarzalny model obliczeniowy prądu, mocy, dławika, limitu klucza oraz prostego RC. Nie wykonano symulacji SPICE, analizy Bodego, ERC/DRC, importu do Fusion, pomiarów ani prób EMC.

Następna konkretna praca: zamknięcie schematu — odbiornik PWM, lampowa ochrona wejścia, termika, OVP/FLT, kompensacja i dokładny dobór dławika/kondensatorów. Następnie biblioteki i schemat CAD, a dopiero potem rozmieszczenie i PCB. Wymiary ani dane ochrony ECU nie blokują tych prac.

## Źródła

- [TI TPS92692 / TPS92692-Q1, SLVSDD9](https://www.ti.com/lit/ds/symlink/tps92692.pdf): prąd, tryb PWM, stopień boost i zachowanie ochronne.
- [Cree XLamp XP-G4, CLD-DS264 Rev 6A](https://downloads.cree-led.com/files/ds/x/XLamp-XPG4.pdf): rodzina LED i punkt odniesienia parametrów.
- [TI CSD18543Q3A](https://www.ti.com/lit/ds/symlink/csd18543q3a.pdf).
- [Diodes DMPH6250SQ](https://www.diodes.com/datasheet/download/DMPH6250SQ.pdf).
- [ST STPS5L60](https://www.st.com/resource/en/datasheet/stps5l60.pdf).
- [Cree: Thermal Management of XLamp LEDs](https://downloads.cree-led.com/files/da/x/XLamp-Thermal-Management.pdf).

Źródła potwierdzają parametry elementów. Nie stanowią dowodu działania zaprojektowanej lampy.
