# HighBeam B2 — wydanie prototypowe sterownika

Stan: 2027-01-01. Prowadzący wydał kompletną rewizję B2 27.12.2026 o 13:11 UTC po zatwierdzeniu przez właściciela przymiarki STEP. Niezależna kontrola CAM z 31 grudnia potwierdziła zgodność końcowego ZIP-u z projektem, bez potwierdzenia zamówienia, montażu lub pomiarów. Aktualizacja Git nie zmienia CAD/CAM.

## Identyfikacja plików (27 grudnia, UTC)

| Plik końcowy | Czas zapisu | Przeznaczenie |
| --- | --- | --- |
| HighBeam_B2_KiCad.zip | 13:11:24 | Projekt elektroniki KiCad, schemat, BOM, modele i raporty |
| HighBeam_B2_Gerber.zip | 13:11:27 | Wydanie CAM sterownika |
| HighBeam_B2_warstwy.html | 13:11:29 | Interaktywny podgląd warstw i sieci |
| HighBeam_B2_zlozenie.step | 13:11:31 | Złożenie do kontroli mechanicznej w Fusion |

**Nie pomylić z plikami roboczymi z 12:41 UTC:** HighBeam_B2_projekt_roboczy.zip, HighBeam_B2_przymiarka.step i HighBeam_B2_warstwy_ROBOCZY.html. Są przeznaczone do przymiarki; roboczy HTML wykazuje 9 otwartych połączeń i zakazuje zamawiania. Końcowy HTML zachował stary nagłówek „PROJEKT ROBOCZY”, lecz jego baner podaje rewizję prototypową B2 oraz 0 naruszeń/0 otwartych połączeń. Rozstrzygające jest użycie właściwego kompletu końcowego o 13:11 UTC. Nie mieszać z B1, A1.2 ani starszymi rewizjami.

## Chronologia i zmiany

- B1 wydano 26 grudnia o 18:35 UTC (KiCad, Gerber, interaktywny HTML) po ponownym projekcie layoutu A1.2. Właściciel zaakceptował sposób trasowania i podgląd HTML, później stwierdził niedopasowanie rozmiaru do obudowy.
- B2: maksymalna miniaturyzacja na prośbę właściciela; 94 × 49 mm zamiast 115,6 × 56 mm (redukcja powierzchni obwiedni ok. 28,9%). FR-4 czterowarstwowy, 1,2 mm, cztery otwory Ø4,5 mm, rozstaw 82,7 × 37,7 mm. J1 pionowo centralnie na górnej stronie; J2 na dłuższej krawędzi. L1/L2 na spodzie: wg prowadzącego ok. 9 mm wolnej przestrzeni poniżej laminatu plus luz montażowy. Właściciel potwierdził dopasowanie modelu do obudowy o 12:52 UTC; nie jest to potwierdzenie fizycznego złożenia.
- W finalnym B2 prowadzący raportuje dokończenie trasowania przy zachowaniu rozmieszczenia, 16 dodatkowych równoległych przelotek w torach mocy, przywrócenie logo DustWorx i napisu HIGHBEAM. Raportowane: ERC=0, DRC=0, 0 otwartych połączeń, 0 rozbieżności względem schematu, ciągłość miedzi 105/105 sieci i brak wykrytych kolizji modeli. 31 grudnia wykonano niezależny ponowny eksport i porównanie CAM/DRC. Nie przeprowadzono kontroli sprzętu; [raport](kontrola-cam-2026-12-31.md) opisuje zakres sprawdzenia.

## Interfejs i dalsze sprawdzenia

Według projektu oraz etykiet eksportu podglądu końcowej B2 (niezależna kontrola fizycznych padów/wiązek otwarta):

| Złącze | Zamierzony pinout |
| --- | --- |
| J1 Amphenol ATM15-3P-BM04 | 1 VBAT (+12 V), 2 GND, 3 PWM_WIRE |
| J2 sterownika ↔ J1 modułu LED (wcześniej J3) | 1 LED_A, 2 LED_K, 3 TS, 4 TS_RET |

Zgodność końcowego CAM z projektem potwierdzona. Przed zwolnieniem zamówienia potwierdzić parametry fabryki, przypisania fizycznych pinów złączy, aktualny BOM (w tym R54), mechanikę połączonych złączy, dostęp montażowy i zapas dla L1/L2 pod płytką. Zweryfikować nową wersję w zakresie wymagań trasowania i obciążenia krytycznych torów; samo zgłoszenie ERC/DRC nie potwierdza zgodności z IPC ani pomiarów sprzętowych. Brak potwierdzonego zamówienia.

Sterownik pozostaje w KiCad, do mechaniki importować STEP do Fusion, a do przeglądu layoutu używać HTML. Konwersja skanu siatkowego została odłożona na życzenie właściciela. Osobny aluminiowy moduł LED projektuje właściciel w Fusion; jego skorygowany CAM z 31 grudnia przeszedł kontrolę i został przekazany jako odrębny ZIP prototypowy. Nie jest częścią wydania sterownika B2. [Raport](kontrola-cam-2026-12-31.md). Konstrukcja maskownicy/kształtowanie wiązki są badanym wariantem mechaniczno-optycznym, nie zatwierdzonym rozwiązaniem.

[Aktualny status](status.md) · [Plan](plan-opracowania.md) · [Wymagania](wymagania.md).
