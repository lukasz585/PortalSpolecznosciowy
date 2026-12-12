# v0.1 – pierwszy etap zabezpieczeń
- Wspólny mechanizm pobierania dozwolonych obiektów i audytu.
- Usunięcie duplikatów widoków i URL znajomych.
- Chroniony widok avatarów, walidacja obrazów, brak publicznego routingu media.
- Wylogowanie zablokowanych sesji, nagłówki no-cache.
- Konfiguracja klucza środowiskowego, zależności Django 5.2.
- Ponowne zaproszenie po odrzuceniu.

Nie wykonano testów Django: brak instalacji Django 5.2 w środowisku. Sprawdzono składnię Python. Nadal do wykonania: panel ról, pełny audyt, produkcyjne ustawienia HTTPS, testy i pozostałe moduły. Lokalnie zachowaj własną bazę, media i venv.

## v0.2
- Zawiera v0.1 oraz moduły postów, komentarzy, polubień, grup, wiadomości, zgłoszeń i ról.
- Migracje, blokady czasowe, strony błędów, dane_demo, README i testy.

## v0.3
- Administracyjne zarządzanie grupami, postami i blokadami kont.
- Wyszukiwanie użytkowników i grup, wspólna nawigacja, odświeżona strona główna i CSS.
- Konfiguracja Render, dokumentacja URL, siedem dodatkowych testów.
