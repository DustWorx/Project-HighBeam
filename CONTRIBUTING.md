# Zasady pracy

## Dokumentacja i zasoby

- `main` przechowuje aktualny, spójny stan projektu. Wersje robocze mogą się tam znaleźć z wyraźnym statusem, otwartymi parametrami i założeniami.
- Piszemy po polsku, krótko i rzeczowo, w Markdown UTF-8. Nowe nazwy katalogów i dokumentów: małe litery ASCII, słowa rozdzielane myślnikiem. Pliki rozpoznawane przez narzędzia, takie jak `README.md` i `AGENTS.md`, zachowują konwencjonalne nazwy.
- [Opis projektu](docs/projekt.md) zawiera zakres i wymagania; [rejestr decyzji](docs/decyzje.md) — uzasadnienia; [status](docs/status.md) — postęp, otwarte sprawy i następny krok. Nie tworzymy równoległych rejestrów tej samej informacji.
- Ustalenia zapisujemy w toku pracy i przed zakończeniem zadania. Repozytorium ma pozwalać na kontynuację bez odtwarzania rozmów.
- Nowe katalogi dla elektroniki, mechaniki, oprogramowania lub prób tworzymy, gdy pojawiają się odpowiednie materiały. Unikamy pustej struktury na zapas.
- Edytowalne pliki są źródłem. Eksporty i pliki produkcyjne wiążemy z rewizją źródła. Otrzymane materiały referencyjne oznaczamy źródłem i datą; nie modyfikujemy oryginałów bez potrzeby.
- Nie dodajemy danych dostępowych ani materiałów bez prawa do publikacji. Widoczność repozytorium jest publiczna; nie zmieniamy jej bez odrębnej dyspozycji właściciela.

## Zmiany i publikacja

1. Sprawdź aktualną gałąź, stan lokalny i stan zdalny. Zachowaj istniejące zmiany innych osób. Zmiany równoległe uzgodnij przed publikacją; nie wymuszaj nadpisania historii.
2. Przygotuj jedną spójną porcję pracy. Aktualizuj dokument źródłowy oraz powiązane decyzje, odsyłacze i status, jeżeli zmiana ich dotyczy.
3. Sprawdź treść, zgodność statusów, odsyłacze i różnice. Dla zmian technicznych wykonaj sprawdzenia odpowiednie do ryzyka i zakresu; zapisz także niewykonane próby oraz brakujące dowody.
4. Inicjalizację i drobne, samodzielne aktualizacje dokumentacji można publikować bezpośrednio na `main`, jeśli nie kolidują ze zmianami równoległymi ani regułami GitHub. Większe zmiany oraz implementację prowadź na krótkiej gałęzi tematycznej przez PR. Nazwa opisuje obszar i temat, np. `docs/zakres-produktu`.
5. Zarządzający repozytorium asystent może samodzielnie publikować i scalać sprawdzone zmiany w uzgodnionym zakresie. Otwarte propozycje zachowują swój status również po publikacji. Sam commit lub scalenie nie jest zatwierdzeniem decyzji przez właściciela ani dowodem weryfikacji technicznej.
6. Po publikacji potwierdź docelowy commit i zawartość na GitHubie. Gałąź roboczą usuwaj dopiero po potwierdzeniu scalenia i zachowania potrzebnych commitów. Nie usuwaj aktywnych gałęzi ani niepowiązanych zasobów.

## Identyfikacja i historia

- Decyzje mają trwałe identyfikatory `DEC-001`, `DEC-002` itd.; otwarte sprawy — `O-001`, `O-002` itd. Nie używamy ponownie wycofanych identyfikatorów.
- Wymagania otrzymają trwałe identyfikatory `REQ-001` itd., kiedy zostaną sformułowane. Nie tworzymy pustych wymagań.
- Decyzja podaje datę, status, źródło, uzasadnienie i skutki. Zmiana przyjętej decyzji zachowuje poprzednie uzasadnienie i wskazuje nową decyzję.
- Commit opisuje konkretny wynik zmiany. Historię i poprzednie wersje odczytujemy z Git; nie tworzymy plików `final`, `final2` ani kolejnych numerowanych kopii.

Zasady utrzymania wynikają z dyspozycji właściciela z 2026-11-26; zapis delegacji: [DEC-001](docs/decyzje.md#dec-001--zarządzanie-repozytorium-i-źródło-wiedzy).
