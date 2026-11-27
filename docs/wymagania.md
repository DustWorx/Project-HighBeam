# Wymagania projektu

Stan: 2026-11-27. Poni�sze wymagania pochodz� z rozmowy z w�a�cicielem. Propozycje cz��ci i parametry przyj�te przez projektanta s� oddzielone w opisie A0.

| ID | Ustalenie |
| --- | --- |
| REQ-001 | Zaprojektowa� elektronik� oraz PCB wk�adu lampy do w�asnej obudowy w�a�ciciela, dopasowanej do oryginalnej czaszy Beta 300 RR z 2015 r. |
| REQ-002 | Fabryczna instalacja, prze��czniki i sterowanie motocykla nie s� podstaw� projektu elektrycznego. |
| REQ-003 | Funkcje: pozycja, mijania i drogowe, realizowane jasno�ci� tego samego modu�u LED; bez zmiany rozsy�u mi�dzy trybami. |
| REQ-004 | Brak dodatkowych soczewek i reflektor�w. �wiat�o bezpo�rednio z LED. |
| REQ-005 | Wy��cznie zastosowanie terenowe; homologacja nie jest celem projektu. |
| REQ-006 | Nominalne zasilanie 12 V, niekluczowane do �ciemniania, z wyj�cia ECU zabezpieczonego PROFET-em. |
| REQ-007 | Wed�ug deklaracji w�a�ciciela dost�pny bud�et zasilania wynosi do 60 W. Docelowy pob�r ca�ej lampy ma nie przekracza� oko�o 30-35 W. Do oblicze� przyj�to g�rny cel 35 W; nie stanowi to jeszcze potwierdzonej granicy pracy. |
| REQ-008 | ECU steruje N-MOSFET-em, kt�ry zwiera przew�d PWM do masy. Lampa zawiera lokalny pull-up do w�asnego napi�cia logiki. |
| REQ-009 | Domy�lna cz�stotliwo�� PWM 1 kHz; projektowany zakres wej�cia 100 Hz-5 kHz. Minimalny obs�ugiwany impuls i dok�adno�� przy skrajnych wype�nieniach wymagaj� osobnego okre�lenia. |
| REQ-010 | W�a�ciciel zamawia wykonanie PCB i sam wykonuje monta�. Dost�pna technika lutowania nie zosta�a jeszcze okre�lona. |
| REQ-011 | Wymiary s� od�o�one na etap rozmieszczenia; nie blokuj� wst�pnego projektu elektrycznego. |
| REQ-012 | Docelowo dostarczy� schemat, PCB, biblioteki, BOM i pliki produkcyjne nadaj�ce si� do kontynuacji w Autodesk Fusion Electronics. |
| REQ-013 | Na zako�czenie dostarczy� parametry interfejsu lampy potrzebne do dostosowania ECU. Ochrona ECU, dzielnik ADC, firmware i diagnostyka ECU pozostaj� po stronie w�a�ciciela. |

## Parametry jeszcze nieustalone

- Barwa i CRI LED; w A0 rozwa�ana jest barwa 5000 K, minimum 70 CRI, jako propozycja projektanta.
- Rzeczywisty zakres napi�cia i warunki przej�ciowe na zaciskach lampy. W A0 policzono roboczo prac� ustalon� przy 9-16 V, bez deklarowania odporno�ci na przepi�cia.
- Ko�cowe wype�nienia PWM dla trzech tryb�w.
- Radiator, temperatura otoczenia, mocowanie, pod�o�e LED, uszczelnienie i ko�cowy obrys.
- Oczekiwane zachowanie po przerwaniu przewodu PWM. Przy bezpo�rednim aktywnym wysokim DIM i lokalnym pull-upie jest to pe�na jasno��, dop�ki lampa pozostaje zasilona i nie ogranicza jej ochrona termiczna.

�aden z tych parametr�w nie jest zast�powany za�o�eniami dotycz�cymi seryjnego motocykla.
