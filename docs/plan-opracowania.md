# Plan opracowania lampy HighBeam

Cel projektu to działający, sprawdzony prototyp wkładu LED do Beta 300 RR (2015) oraz komplet plików, z których można zamówić płytki, samodzielnie je zmontować i dalej edytować projekt w Autodesk Fusion Electronics. Paweł przygotowuje obudowę i dopasowuje ECU do uzgodnionego interfejsu lampy. Zakres elektryczny zaczyna się na złączu lampy i obejmuje jej sterownik, moduł LED oraz zabezpieczenia.

Stan bieżący i potwierdzone wybory są w [statusie projektu](status.md). Uzgodnione zachowanie lampy jest w [wymaganiach](wymagania.md).

## Jak pracujemy razem

| Kto | Odpowiedzialność |
| --- | --- |
| **Ja, projektant elektroniki** | Prowadzę kolejne etapy. Przygotowuję warianty, porównuję części na podstawie kart katalogowych i dostępności, liczę marginesy, wykonuję schemat i PCB oraz opracowuję dokumentację, procedurę uruchomienia i plan pomiarów. Analizuję z Tobą wyniki i proponuję poprawki. |
| **Ty, właściciel projektu** | Wspólnie dobierasz ze mną rozwiązania i podejmujesz decyzje projektowe. Podajesz dane pojazdu, ustalasz priorytety i budżet, projektujesz obudowę, dostosowujesz ECU oraz zamawiasz, montujesz i mierzysz prototyp według przygotowanej procedury. Zatwierdzasz zamówienie płytek i końcową wersję. |

Przy decyzji dostajesz pytanie z krótkim uzasadnieniem, wykonalnymi wariantami, moją rekomendacją i skutkiem dla projektu. Wybór zapisuję w [statusie](status.md), a wynikające z niego wymaganie albo parametry przenoszę do odpowiednich plików. Wcześniej zatwierdzone sprawy wracają do dyskusji, gdy nowe dane rzeczywiście zmieniają wybór. W czasie oczekiwania na decyzję prowadzę prace, które od niej nie zależą. Obliczenia, weryfikację dokumentacji i organizację plików prowadzę samodzielnie. Wartości robocze oznaczam wprost, aż uzgodnimy projekt lub potwierdzimy je pomiarem.

## Etapy od wymagań do prototypu

| Etap | Co przygotowuję | Co ustalamy razem | Kiedy kończymy etap |
| --- | --- | --- | --- |
| **1. Wymagania i interfejs** | Zbieram zachowanie trybów, budżet mocy, warunki pracy, granice zasilania na złączu lampy i założenia PWM. Każdemu wymaganiu przypisuję sposób sprawdzenia. | Priorytety światła, warunki pracy, wymagany zakres PWM i najniższa użyteczna jasność. Dane instalacji podajesz z własnego ECU lub przyjmujemy jawnie uzgodnioną obwiednię do prototypu. | Wiemy, co mamy osiągnąć i czym to sprawdzimy. Dane ustalane po pomiarach mają wskazane miejsce i termin w procesie. |
| **2. Architektura i dobór LED** | Porównuję emitery, układ szeregu, prąd, przewidywane światło, zapotrzebowanie na moc, dostępność, montaż i chłodzenie. Dobieram rodzinę drivera oraz podział na moduły. | Dokładny wariant LED, źródło zakupu, podział płyt i kompromis pomiędzy światłem, chłodzeniem i łatwością montażu. | Mamy wybraną konfigurację LED, roboczy punkt pracy i uzasadnioną architekturę. |
| **3. Projekt elektryczny A1** | Liczę i dobieram odbiornik PWM, stopień mocy, dławik, kondensatory i kompensację. Łączę ograniczanie prądu i termikę z ochroną wejścia, reakcją na usterkę czujnika, zwarcie lub przerwę LED oraz bezpieczny start i powrót po awarii. Sprawdzam tolerancje, straty, stan ustalony i krytyczne przejścia obliczeniowo lub w symulacji, zależnie od dostępnych modeli. | Uzgadniamy dobór głównych części i zachowanie lampy w przypadkach, które wpływają na jazdę. Proponuję temperatury ograniczania, wyłączenia i ponownego włączenia wraz z uzasadnieniem. | Każdy blok ma połączenia, wartości, zamówieniowe numery części lub jawnie oznaczone zamienniki. Marginesy i założenia mają ślad w obliczeniach, a punkty do potwierdzenia na prototypie trafiają do procedury prób. |
| **4. Schemat i biblioteki CAD** | Przygotowuję edytowalny schemat, biblioteki, roboczy BOM i punkty pomiarowe. Sprawdzam numery i funkcje pinów, polaryzacje, obudowy, złącza między płytami oraz ERC. | Przeglądamy czytelny schemat i listę głównych części. Potwierdzamy sposób lutowania, zwłaszcza elementów z polem cieplnym pod obudową. | Schemat i biblioteki otwierają się w Fusion Electronics. ERC ma wyjaśnione wyniki, a schemat zgadza się z listą części i planem pomiarów. |
| **5. Mechanika, chłodzenie i PCB** | Projektuję płytki i sprawdzam pętle prądowe, prowadzenie pomiarów, odprowadzanie ciepła, odstępy, dostęp do pomiarów i montaż. Przekazuję model obrysu i położenie punktów mocowania. | Przed rozmieszczeniem elementów dostarczasz zakres wymiarów i mocowań, położenie złącza oraz sposób styku z radiatorem. Wspólnie sprawdzamy miejsce na przewody, montaż i serwis. | PCB przechodzi DRC, przegląd termiczny i sprawdzenie dopasowania do obudowy. Przyjęty stos warstw i technologia wykonania są zgodne z możliwościami wybranego producenta. |
| **6. Pakiet do wykonania prototypu** | Eksportuję pliki wykonawcze, sprawdzam obrys, warstwy i otwory w podglądzie produkcyjnym. Dołączam BOM z MPN, wskazówki montażu i kolejność uruchomienia. | Sprawdzasz koszt i dostępność, zatwierdzasz zamówienie, zamawiasz płytki i montujesz prototyp. | Pakiet odpowiada konkretnej wersji schematu i PCB. Wiemy, które elementy obsadzić, jak je zorientować i gdzie podłączyć przyrządy. |
| **7. Uruchomienie i próby** | Przygotowuję ustawienia stanowiska, spodziewane przebiegi, kryteria pomiarów i arkusz wyników. Analizuję Twoje wyniki i przygotowuję poprawki, gdy są potrzebne. | Uruchamiasz lampę na zasilaczu z ograniczeniem prądu, wykonujesz pomiary, a po pozytywnych próbach stanowiskowych sprawdzasz lampę z ECU i w terenie. Uzgadniamy jasność trzech trybów na podstawie rzeczywistego światła. | Mamy zapis pomiarów i decyzję dla każdej rozbieżności. Jeśli potrzebna jest zmiana, aktualizujemy właściwy etap i powtarzamy próby, na które wpływa poprawka. |
| **8. Wersja końcowa** | Aktualizuję projekt po próbach. Wydaję spójny pakiet produkcyjny, dokument montażu, raport pomiarów i kartę interfejsu ECU. Publikuję pliki w Git z wersją odpowiadającą sprawdzonemu prototypowi. | Potwierdzasz wyniki, konfigurację do wykonania i ustawienia ECU po swojej stronie. | Z plików można zamówić i zmontować kolejną lampę, a karta interfejsu wystarcza do jej poprawnego wysterowania. |

Projekt elektryczny można prowadzić przy roboczym obrysie. Dopasowanie mechaniczne i droga ciepła muszą być znane przed zamknięciem PCB. Biblioteki CAD można przygotowywać wcześniej dla wybranych części, równolegle z domykaniem pozostałych bloków.

W etapie 5 rozmieszczam środki emiterów na okręgu zgodnie z [REQ-016](wymagania.md). Porównamy widok od przodu z obudową i potwierdzimy średnicę oraz odstępy. Na PCB sprawdzę miejsce na pola cieplne, ścieżki szeregu LED, mocowania i czujnik temperatury. Zgodność rozmieszczenia potwierdzę na rysunku montażowym.

## Co sprawdzimy na prototypie

Przed próbami ustalimy wartości graniczne na podstawie wymagań, warunków pracy oraz możliwości stanowiska. Próby błędów planujemy z kontrolowanym źródłem i ograniczeniem energii.

| Obszar | Próba i oczekiwany rezultat |
| --- | --- |
| **Zasilanie i moc** | Start od zera, praca od dolnej do górnej granicy zasilania, zapad i powrót napięcia. Pomiar prądu i mocy wejściowej na zimno i po nagrzaniu, w tym przy pełnej jasności. Wynik mieści się w uzgodnionym budżecie. Roboczo sprawdzamy górną granicę 35 W dla całej lampy. |
| **PWM i światło** | Stany ciągłe 0/100%, wartości pośrednie, zmiany trybów, rozruch z aktywnym i zwolnionym PWM, krótki impuls oraz przerwa przewodu. Pomiar przebiegu prądu LED i sygnału fotodiody pozwoli ustalić najkrótsze użyteczne czasy i trzy poziomy światła. Po przerwaniu PWM zasilona lampa żąda pełnej jasności z aktywnymi zabezpieczeniami. |
| **Stopień mocy i usterki** | Sprawdzenie prądu dławika i szpilek napięcia przy rozruchu oraz zboczu PWM. Kontrolowane próby uzgodnionych przypadków, w tym odwrotnej polaryzacji, nadnapięcia, przerwy lub zwarcia obciążenia i awarii czujnika. Ochrona działa przewidywalnie, a elementy zachowują zapas względem limitów. |
| **Termika** | Próba na docelowym radiatorze w obudowie, również przy małym przepływie powietrza. Pomiar temperatur LED i sterownika, oszacowanie temperatury złącza z danych katalogowych oraz potwierdzenie ograniczania jasności, wyłączenia i powrotu po ostygnięciu. |
| **Montaż i odporność w pojeździe** | Sprawdzenie mocowań, wtyczek i przewodów, zachowania przy drganiach oraz działania z uruchomionym silnikiem. Sprawdzamy, czy zapłon nie powoduje błędów PWM i czy lampa nie zakłóca pracy ECU. Ocenę odporności na wodę i błoto odnosimy do docelowej obudowy. |

## Co dostaniesz na koniec

- Edytowalny schemat, projekt PCB w uzgodnionym podziale i biblioteki użytych części, sprawdzone w Fusion Electronics.
- Pliki Gerber i wiercenia dla producenta PCB, rysunek i uwagi technologiczne, BOM z dokładnymi kodami, rysunek montażowy i procedurę uruchomienia.
- Interfejs dla obudowy z obrysem, mocowaniami, położeniem złącza i wymaganiami kontaktu cieplnego.
- Kartę interfejsu ECU z pinami złącza, zakresem zasilania, prądem i mocą wejściową, poziomami i obciążeniem PWM, polaryzacją, częstotliwościami, minimalnymi czasami impulsów, nastawami trybów i reakcją na usterki.
- Wyniki prób oraz zapis rewizji w Git, dzięki któremu wiadomo, które pliki odpowiadają prototypowi.

## Gdzie jesteśmy i od czego zaczynamy dalej

Etap 1 jest w dużej części uzgodniony. Potwierdzone są trzy poziomy jasności tej samej sekcji LED, zasilanie 12 V plus osobny PWM open-drain, pełna jasność przy przerwaniu PWM oraz stopniowe ograniczanie termiczne z wyłączeniem i powrotem po ostygnięciu. Projekt jest przeznaczony do terenu, bez dodatkowej optyki. Okno zasilania 9–16 V to założenie do analizy, a najkrótszy impuls PWM wymaga sprawdzenia. Weryfikacja obu parametrów ma osobne miejsce w procesie.

Etap 2 pozostaje otwarty w zakresie końcowego wariantu emitera. A0 jest bazą do dalszych prac, a część etapu 3 już wykonano dla roboczego układu ośmiu LED. Mamy obliczenia mocy i prądu, model sterowania oraz analizę krótkich impulsów PWM i kandydata dławika. Schemat CAD, PCB i pomiary są przed nami. [Bieżący status](status.md)

Przy wznowieniu prac pierwsze pytanie będzie dotyczyć wyboru emitera. Mamy propozycję ośmiu Cree XP-G4 5000 K z DigiKey oraz wariant czterech Hongli z TME. Wybór określi prąd szeregu i dalszy dobór części stopnia mocy. Niezależnie od niego można poprawić wejście PWM. Parametry obudowy będą potrzebne przed rozmieszczeniem PCB.
