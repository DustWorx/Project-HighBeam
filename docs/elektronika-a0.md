# Wariant elektryczny A0

Data: 2026-11-27. Status: **wariant do dalszego projektu schematu, bez zwolnienia do zamawiania PCB lub monta�u**.

## 1. Architektura

Jeden szereg o�miu bia�ych LED, jedna przetwornica sta�opr�dowa boost, �ciemnianie szeregowym P-MOSFET-em. Bez procesora w lampie. Pozycja/mijania/drogowe s� nastawami jasno�ci w ECU. LED nie zmieniaj� rozsy�u mi�dzy trybami.

Proponowane dwie p�ytki:

- modu� LED na pod�o�u metalowym, po��czony z radiatorem i wyposa�ony w czujnik temperatury;
- driver na FR-4 z wej�ciem zasilania i wej�ciem PWM. Liczba warstw i wymiary pozostaj� do wyboru podczas layoutu.

Podzia� jest propozycj� konstrukcyjn� projektanta; nie by� jeszcze przedmiotem oddzielnego zatwierdzenia w�a�ciciela. Celem jest ograniczenie oporu cieplnego modu�u LED i u�atwienie uruchamiania drivera.

```mermaid
flowchart TD
    P["12 V / GND"] --> IN["Ochrona i filtr wej�cia lampy"]
    IN --> BOOST["Stopie� boost: L1, Q1, D1, COUT"]
    BOOST --> CS["RCS: pomiar pr�du LED"]
    CS --> DIMFET["Q2: szeregowy P-MOSFET"]
    DIMFET --> LED["8 LED w szeregu na module metalowym"]
    CS --> CTRL["TPS92692-Q1"]
    CTRL --> BOOST
    CTRL --> DIMFET
    PWM["PWM open-drain z ECU"] --> RX["Lokalny pull-up i odbiornik PWM"]
    RX --> CTRL
    NTC["Temperatura modu�u LED"] --> CTRL
```

To schemat funkcjonalny, nie schemat po��cze� elektrycznych.

## 2. Dob�r cz��ci g��wnych

| Funkcja | Kandydat | Pow�d wyboru / warunek |
| --- | --- | --- |
| LED | Cree XLamp XP-G4 Standard, 8 sztuk szeregowo | Jedna ga��� i r�wny pr�d wszystkich LED. 5000 K / minimum 70 CRI to propozycja, nie wymaganie w�a�ciciela. Dok�adny kod zakupu pozostaje otwarty. |
| Kontroler | TI TPS92692-Q1 | Zewn�trzny stopie� boost, analogowe ograniczanie pr�du oraz bezpo�rednie PWM. Lokalny VREF s�u�y jako kandydat �r�d�a podci�gania. |
| G��wny MOSFET boost | TI CSD18543Q3A | 60 V i niewielki �adunek bramki; wymaga sprawdzenia strat na gor�co oraz p�l lutowniczych VSON. |
| Szeregowe �ciemnianie | Diodes DMPH6250SQ-7 | P-MOSFET 60 V o mniejszym �adunku bramki ni� du�y tranzystor o bardzo niskim RDS(on). Sprawdzenie temperatury SOT-23 i czas�w impuls�w pozostaje wymagane. |
| Prostownik boost | ST STPS5L60S | Schottky 60 V / 5 A w SMC. Sprawdzi� up�ywno�� przy temperaturze i straty na PCB. |
| D�awik | 22 uH, ekranowany; dok�adny MPN otwarty | Obowi�zuje zapas wobec pr�du granicznego i impuls�w, r�wnie� na gor�co. Dob�r wy��cznie z warto�ci Isat przy 25�C jest niewystarczaj�cy. |

AEC elementu nie oznacza zgodno�ci kompletnej lampy z norm� ani homologacji.

## 3. Punkt pracy i moc

Do pierwszego uruchomienia wybrano roboczo:

- RCS = **0,110 ?**, tolerancja 1%, moc co najmniej 0,5 W; po��czenia pomiarowe Kelvina;
- IADJ z VREF przez 25,5 k? / 10 k?, nominalnie oko�o 1,397 V;
- nominalny pr�d LED oko�o **0,907 A**;
- mo�liwo�� zmiany nastawy przez warto�ci rezystor�w, bez zmiany architektury.

Wyniki s� generowane przez [skrypt](../analysis/calculate.mjs) z [jawnych za�o�e�](../analysis/inputs.json). Warto�ci poni�ej s� wynikiem modelu, a nie pomiaru.

| RCS | Pr�d nominalny | Pob�r typowy przy za�o�eniu 90% sprawno�ci | Skrajny pob�r w przyj�tej obwiedni |
| --- | ---: | ---: | ---: |
| 0,110 ? | 0,907 A | 23,75 W | 33,05 W |
| 0,100 ? | 0,998 A | 26,10 W | 36,34 W |
| 0,091 ? | 1,097 A | 28,67 W | 39,91 W |

Obwiednia uwzgl�dnia za�o�one 2,7-3,6 V na LED, zmienno�� VREF, tolerancje dzielnika i RCS, bud�et b��du pr�du oraz sprawno�� do 88%. Przedzia� Vf i sprawno�� s� **za�o�eniami projektowymi**, nie gwarantowanymi parametrami kompletnego rozwi�zania. Suma strat zosta�a uj�ta w za�o�onej sprawno�ci stopnia, z dodatkowym bud�etem 0,2 W.

Z tego powodu pierwszy prototyp ma �agodniejsz� nastaw�. Wi�kszy pr�d mo�na przyj�� po pomiarze rzeczywistych LED, poboru na zimno i gor�co oraz temperatury. Cel 30-35 W jest g�rnym bud�etem, nie wymogiem osi�gni�cia co najmniej 30 W. Nie zastosowano jeszcze aktywnego ograniczenia mocy wej�ciowej, wi�c nie deklarujemy bezwarunkowego limitu 35 W dla dowolnych parametr�w cz��ci.

Wy�szy wariant wcze�niejszego oszacowania 1,2 A nie jest przyj�t� nastaw� A0.

## 4. Stopie� mocy - start do schematu

| Parametr | Warto�� robocza | Ograniczenie |
| --- | --- | --- |
| Praca ustalona VIN | 9-16 V | Za�o�enie projektanta; nie pomiar instalacji |
| Cz�stotliwo�� prze��czania | oko�o 390 kHz, RT 20 k? | Inna ni� cz�stotliwo�� wej�cia �ciemniania |
| D�awik | 22 uH | W analizie u�yto 14,08 uH po tolerancji i dodatkowym bud�ecie spadku indukcyjno�ci |
| Czujnik pr�du klucza RIS | 0,043 ?, 1%, co najmniej 1 W | Sprawdzi� grzanie i filtry pomiaru |
| Kondensatory wyj�ciowe | co najmniej 20 uF efektywnie przy napi�ciu pracy, 50 V | Rzeczywisty dob�r wymaga wykres�w DC bias oraz dopuszczalnego pr�du t�tnie� |
| RRAMP | 249 k? do GND | Tryb bezpo�redniego zewn�trznego PWM |
| VCC / VREF | po 2,2 uF przy uk�adzie | Dob�r obudowy i ESR wed�ug wymaga� kontrolera |
| VIN kontrolera | 10 ? + 100 nF | Filtr zasilania IC, nie szeregowy rezystor toru mocy |

Pr�g RIS i minimalny zapas w modelu nale�y odczytywa� z aktualnego `results.json`. Analiza obejmuje prac� ustalon� CCM; nie potwierdza pr�du rozruchowego, impulsu po w��czeniu PWM ani odporno�ci na zwarcie. Kontroler zmienia zachowanie limitu pr�du mi�dzy stanami PWM - to wymaga uwzgl�dnienia przy analizie przej��.

Ochrona lampy obejmie zamian� biegun�w, przepi�cia na zaciskach oraz wy��czenie LED przy b��dach. W boost nale�y osobno rozwi�za� przypadek VIN wi�kszego od napi�cia szeregu LED: samo wy��czenie g��wnego klucza nie odcina �cie�ki przez d�awik i diod�. Nie wybieramy TVS wy��cznie z napi�cia nominalnego 12 V.

Pin FLT wymaga rzeczywistej reakcji ochronnej po stronie lampy. Sam odczyt flagi lub pozostawienie jej niepod��czonej nie jest zabezpieczeniem przed ka�dym zwarciem LED. Powi�zanie FLT/SS, OVP i szeregowego MOSFET-a zostanie zamkni�te na schemacie.

## 5. Wej�cie PWM lampy

Wi�zka zewn�trzna ma trzy funkcje: zasilanie dodatnie, masa, przew�d PWM. W A0 projektujemy lokalny pull-up i odbiornik wej�ciowy; obci��enie, zabezpieczenie i odczyt po stronie ECU s� poza zakresem.

Warunki do przyj�cia na schemacie:

1. Pull-up jest zasilany r�wnie� przy ci�g�ym poleceniu wygaszenia LED. Zwolnienie przewodu przez ECU musi ponownie za��czy� lamp� bez cyklu zasilania.
2. Rozwa�ane 2,2 k? / 4,7 k? zamiast automatycznego przyj�cia 10 k?. Warto�� ko�cowa wynika z ochrony wej�cia, prog�w i dopuszczalnej pojemno�ci.
3. Ochrona wej�cia ma nie dopu�ci� do uszkodzenia lampy ani niekontrolowanego podniesienia jej lokalnej szyny logiki przy zwarciu przewodu do plusa.
4. Tolerancja r��nicy mas dotyczy dodatniego i ujemnego napi�cia. Odbiornik z histerez� jest kandydatem do regeneracji zboczy; jego wyb�r nie jest jeszcze zamkni�ty.
5. Podstawowy cel do weryfikacji: impulsy 10 us przy 1 kHz. Zakres wej�cia 100 Hz-5 kHz nie oznacza automatycznie 1% wype�nienia w ca�ym zakresie.
6. Pomiar LED pr�dem i fotodiod� musi potwierdzi� rzeczywiste impulsy, poziom zerowy i brak b�ysk�w przy rozruchu.

Przyk�ad z modelu RC: samo 10 k? i 1 nF, przy podci�ganiu 4,77 V i nominalnym progu 2,49 V, daje oko�o 7,4 us narastania. Nie jest to wystarczaj�ca podstawa do deklaracji wiernego odwzorowania impulsu 10 us. Model RC nie obejmuje ko�cowego odbiornika, zabezpiecze� ani obci��e� zewn�trznych.

Ko�cowa specyfikacja dla ECU powstanie po weryfikacji wej�cia. Poda napi�cia i progi, pr�d �ci�gania, pojemno��/obci��enie, cz�stotliwo�ci, minimalne czasy stan�w oraz polaryzacj� i zachowanie przy przerwie.

## 6. Termika i monta�

Roboczy bud�et dla radiatora: do **35 W ciep�a** jako zachowawcze obci��enie projektowe, temperatura otoczenia 40�C i docelowa temperatura podstawy 75�C. Oznacza to oko�o **1 K/W podstawy do otoczenia**. Nie jest to oszacowanie faktycznej mocy cieplnej samych LED; �wiat�o opuszcza lamp�, a cz��� strat wyst�puje na driverze.

Osobno trzeba policzy� spadki temperatury mi�dzy z��czem LED, polem lutowniczym, pod�o�em i radiatorem. Roboczym celem jest temperatura z��cza poni�ej 105�C w d�ugotrwa�ej pracy; granica ko�cowa wynika z analizy trwa�o�ci i pomiaru, nie z samego absolutnego maksimum z karty.

Czujnik temperatury b�dzie na module LED. Ograniczanie pr�du ma dzia�a� lokalnie, niezale�nie od ECU. Nastawy, charakterystyka oraz reakcja na przerw�/zwarcie czujnika pozostaj� do zamkni�cia. Wbudowane wy��czenie termiczne kontrolera nie mierzy temperatury LED.

Pola cieplne LED, PowerPAD i VSON wymagaj� poprawnego lutowania pod elementem. Dob�r procesu monta�u jest otwarty; w�asny monta� nie oznacza automatycznie monta�u wy��cznie lutownic� kolbow�.

## 7. Co sprawdzono i co jest nast�pne

Wykonano przegl�d dokumentacji producent�w i powtarzalny model obliczeniowy pr�du, mocy, d�awika, limitu klucza oraz prostego RC. Nie wykonano symulacji SPICE, analizy Bodego, ERC/DRC, importu do Fusion, pomiar�w ani pr�b EMC.

Nast�pna konkretna praca: zamkni�cie schematu - odbiornik PWM, lampowa ochrona wej�cia, termika, OVP/FLT, kompensacja i dok�adny dob�r d�awika/kondensator�w. Nast�pnie biblioteki i schemat CAD, a dopiero potem rozmieszczenie i PCB. Wymiary ani dane ochrony ECU nie blokuj� tych prac.

## �r�d�a

- [TI TPS92692 / TPS92692-Q1, SLVSDD9](https://www.ti.com/lit/ds/symlink/tps92692.pdf): pr�d, tryb PWM, stopie� boost i zachowanie ochronne.
- [Cree XLamp XP-G4, CLD-DS264 Rev 6A](https://downloads.cree-led.com/files/ds/x/XLamp-XPG4.pdf): rodzina LED i punkt odniesienia parametr�w.
- [TI CSD18543Q3A](https://www.ti.com/lit/ds/symlink/csd18543q3a.pdf).
- [Diodes DMPH6250SQ](https://www.diodes.com/datasheet/download/DMPH6250SQ.pdf).
- [ST STPS5L60](https://www.st.com/resource/en/datasheet/stps5l60.pdf).
- [Cree: Thermal Management of XLamp LEDs](https://downloads.cree-led.com/files/da/x/XLamp-Thermal-Management.pdf).

�r�d�a potwierdzaj� parametry element�w. Nie stanowi� dowodu dzia�ania zaprojektowanej lampy.
