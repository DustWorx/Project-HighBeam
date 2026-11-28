# Odbiornik PWM A1 z komparatorem

Kandydat do weryfikacji przed integracją ze schematem. [Połączenia i wartości](../hardware/pwm-a1.json) zastępują sekcję wejściową z [pierwszego projektu sterowania](sterowanie-a1.md). ECU zwiera linię do masy. Po jej zwolnieniu D1 i R1 podciągają ją z VREF lampy. Przy przerwie przewodu komparator zgłasza żądanie pełnej jasności. Bramka U2 zachowuje lokalny priorytet wyłączenia przez `FAULT_OK`.

TL331B-Q1 pracuje z VCC sterownika. Dzielnik R2/R5/R6 osłabia sygnał, R8 polaryzuje wejście `PWM_SENSE`, a R7 wprowadza histerezę. Na wyjściu otwartego kolektora R9 zapewnia podciąganie do VREF. D2 ogranicza ujemne napięcie na węźle między R2 i R5. Tłumienie od tego węzła do wejścia komparatora ogranicza poziom ujemny także po zaniku VREF. Napięcie dodatnie w badanym zakresie mieści się w zakresie pomiarowym przy ustalonym VCC.

| Parametr | Wynik obliczeń |
| --- | ---: |
| Przełączenie na żądanie świecenia na zacisku PWM | 1,31–1,80 V |
| Przełączenie na wyłączenie na zacisku PWM | 0,96–1,37 V |
| Minimalny zapas dla stanu niskiego 0,60 V względem masy lampy | 0,36 V |
| Prąd R1 przy normalnym ściąganiu do masy, górne oszacowanie | 3,47 mA |
| Wejście komparatora przy +18 V na przewodzie, zasilanie ustalone | do 3,21 V |
| Wejście komparatora przy −18 V i przyjętym ograniczeniu D2 do −1,2 V | powyżej 0,05 V przy zasilaniu, powyżej −0,26 V bez zasilania |
| Moc R1 przy −18 V i VREF 5,15 V, z pominięciem spadku D1 | do 0,361 W |

Przedziały progów obejmują wszystkie kombinacje tolerancji rezystorów 1%, VREF, poziomy wyjścia i łączny budżet błędu wejściowego ±5 mV. Przecięcie przedziałów dotyczy różnych przypadków tolerancji. Ten sam egzemplarz ma dodatnią histerezę. Przykłady zwarć ±18 V służą do doboru części. R1 otrzymał obciążalność znamionową co najmniej 1 W przed redukcją o wpływ temperatury, miedzi i zabudowy. Przy −18 V trzeba sprawdzić dodatkowe obciążenie regulatora VREF w TPS92692, do 15,6 mA przez R1 w modelu, oraz temperaturę i odstępy na PCB. Należy potwierdzić spadek D2 na zimno, prąd wsteczny do wyłączonej lampy przy dodatnim zwarciu oraz rozruch przy przewodzie ściągniętym do masy. Zabezpieczenie przed szybkimi impulsami na złączu wymaga osobnej weryfikacji.

## Krótkie impulsy

Model RC bada 48 kombinacji na szerokość impulsu. Używa 200–1000 pF pojemności wiązki, poziomu niskiego 0,3–0,6 V, efektywnego źródła podciągania 3,8–4,3 V, 20 pF w węźle ogranicznika i 40 pF na wejściu komparatora wraz z C15. Pojemności i poziom źródła są założeniami do pomiaru. Rezystory mają tu wartości nominalne. Podczas opadania model wymusza ustalony stan niski na zacisku, a po przekroczeniu progu przełącza wyjście komparatora natychmiast.

| Szerokość polecenia | Modelowany stan wysoki komparatora |
| --- | ---: |
| 2 µs | 1,02–3,12 µs |
| 10 µs | 9,62–11,22 µs |
| 20 µs | 19,62–21,22 µs |

Karta TL331B-Q1 podaje typowe czasy w określonych warunkach przesterowania. Zmierz zbocza na `PWM_WIRE`, `PWM_LOGIC` i `DIM`, czas oraz pole impulsu prądu LED, a także strumień z fotodiody przy 1 kHz i impulsach 10/20/50 µs. Pomiar przy 5 kHz i 2 µs oceni dolny kraniec zakresu. Minimalne użyteczne wypełnienie wyznaczymy z kształtu i powtarzalności prądu oraz światła. Sprawdź również, czy stan niski `FAULT_OK` wyłącza lampę niezależnie od PWM w warunkach granicznych zasilania.

Odtworzenie modelu poleceniem `node analysis/a1-pwm-receiver.mjs`.

- [TI TL331B-Q1, piny, progi i opóźnienia](https://www.ti.com/lit/ds/symlink/tl331-q1.pdf)
- [TI SN74LVC1G97-Q1, poziomy i funkcja bramki](https://www.ti.com/lit/ds/symlink/sn74lvc1g97-q1.pdf)
- [TI TPS92692, obciążenie VREF i sterowanie DIM](https://www.ti.com/lit/ds/symlink/tps92692.pdf)
- [Nexperia BAS116-Q, spadek, pojemność i upływność](https://assets.nexperia.com/documents/data-sheet/BAS116-Q.pdf)
