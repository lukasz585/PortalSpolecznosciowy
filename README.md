# Portal społecznościowy v0.4

Python 3.12+, Django 5.2 LTS (docelowo), SQLite. Wypakuj na kopię projektu, zachowując db.sqlite3, media i venv. W aktywnym venv: `py -m pip install -r requirements.txt`, `py manage.py migrate`, `py manage.py test`, `py manage.py runserver`.

## Dostęp
- `/`, `/profil/`, `/znajomi/`: zalogowani, z ograniczeniami prywatności i blokad.
- `/posty/`: zalogowani; widoczność publiczna, znajomi lub autor. Edycja tylko autora, usuwanie także przez założyciela grupy dla widocznych postów.
- `/grupy/`: katalog nazw grup; prywatne szczegóły i posty tylko dla zaakceptowanych członków i założyciela.
- `/wiadomosci/`: wyłącznie uczestnicy rozmowy, także wobec administratora; blokada uniemożliwia wysyłanie, historia pozostaje dostępna uczestnikom.
- `/moderacja/`: moderator i administrator, wyłącznie zgłoszone treści. `/moderacja/role/`: administrator, bez zmiany własnej roli. Blokada moderacyjna trwa 7 dni.

UUID nie zastępuje uprawnień. QuerySety ograniczają obiekty przed pobraniem, formularze jawnie definiują pola, odmowy 403 są neutralne i logowane. Zdjęcia są serwowane przez kontrolowane widoki, nie wystawiaj katalogu media w serwerze HTTP. Middleware wyłącza cache. Szablony automatycznie escapują treść.

## Dane demo
PowerShell: `$env:DEMO_PASSWORD = 'własne-silne-hasło'`, `py manage.py dane_demo`. Konta: demo_admin, demo_moderator, demo_a, demo_b. Istniejące konta nie są nadpisywane.

## Produkcja
Ustaw DJANGO_DEBUG=0, DJANGO_SECRET_KEY (losowy sekret), DJANGO_ALLOWED_HOSTS (domena), skonfiguruj HTTPS i obsługę staticfiles po collectstatic. Nie publikuj bazy, sekretów ani mediów. Adres wdrożenia: jeszcze brak. Konfiguracja hostingu i końcowy audyt pozostają do wykonania.

## Weryfikacja
Testy wykonane na Django 6.1.3 z przesłanego archiwum; brak możliwości instalacji 5.2 w środowisku testowym. Wymagana weryfikacja na 5.2. Pełny dostęp administracyjny do grup i wszystkich treści poza wiadomościami, kompletna tabela URL oraz dopracowanie interfejsu pozostają do wykonania. Nie wykonano testów przeglądarkowych.

## Aktualizacja v0.3
Administrator ma dostęp do postów i grup, może usuwać posty, edytować i usuwać grupy, zmieniać role i blokować konta. Edycja tekstu posta pozostaje prawem autora. Wiadomości pozostają dostępne tylko uczestnikom. Wyszukiwanie obejmuje login i nazwę grupy; katalog grup prywatnych ujawnia nazwę, nie opis ani posty, aby umożliwić prośbę o członkostwo.

### Adresy i uprawnienia
| URL | Dostęp |
|---|---|
| `/rejestracja/`, `/logowanie/` | gość |
| `/wylogowanie/` | zalogowany, POST |
| `/`, `/uzytkownicy/` | zalogowany |
| `/profil/edycja/` | właściciel sesji |
| `/profil/<uuid>/`, `/avatar/<uuid>/` | widoczny użytkownik, profil ograniczony ustawieniami |
| `/znajomi/lista/`, `/znajomi/zaproszenia/`, `/znajomi/zablokowani/` | własne relacje |
| `/znajomi/zaproszenie/wyslij/<uuid>/`, `/znajomi/zablokuj/<uuid>/` | widoczny użytkownik, POST |
| `/znajomi/zaproszenie/zaakceptuj/<uuid>/`, `/znajomi/zaproszenie/odrzuc/<uuid>/` | odbiorca zaproszenia, POST |
| `/znajomi/usun/<uuid>/`, `/znajomi/odblokuj/<uuid>/` | uczestnik relacji lub właściciel blokady, POST |
| `/posty/`, `/posty/dodaj/` | zalogowany |
| `/posty/<uuid>/`, `/posty/<uuid>/zdjecie/` | widoczny post |
| `/posty/<uuid>/edycja/` | autor |
| `/posty/<uuid>/usun/` | autor, założyciel grupy (widoczny post), administrator |
| `/posty/<uuid>/komentarz/`, `/posty/<uuid>/polub/` | widoczny post, POST |
| `/grupy/`, `/grupy/dodaj/` | zalogowany |
| `/grupy/<uuid>/` | publiczna lub członek prywatnej, założyciel, administrator |
| `/grupy/<uuid>/dolacz/` | widoczny założyciel, POST |
| `/grupy/<uuid>/post/` | członek lub założyciel |
| `/grupy/<uuid>/edycja/`, `/grupy/<uuid>/usun/` | założyciel lub administrator |
| `/grupy/<uuid>/czlonek/<uuid>/<akcja>/` | założyciel lub administrator, POST |
| `/wiadomosci/`, `/wiadomosci/<uuid>/` | własne rozmowy |
| `/wiadomosci/nowa/<uuid>/` | widoczny odbiorca, POST |
| `/moderacja/zglos/<rodzaj>/<uuid>/` | widoczny obiekt |
| `/moderacja/`, `/moderacja/<uuid>/` | moderator lub administrator |
| `/moderacja/role/`, `/moderacja/role/<uuid>/`, `/moderacja/role/<uuid>/blokada/` | administrator, zmiany POST, bez własnego konta |
| `/admin/` | uprawnienia Django staff; modele portalu nie są zarejestrowane |

### Wdrożenie Render
Wgraj kod do prywatnego repozytorium Git, utwórz Blueprint z render.yaml. Render generuje sekret; HTTPS i statyczne pliki obsługuje konfiguracja aplikacji. SQLite oraz media na darmowym planie są nietrwałe i mogą zniknąć po restarcie/wdrożeniu. Nie używaj tej konfiguracji do rzeczywistych danych. Po wdrożeniu utwórz dane demo w dostępnej konsoli lub lokalnie przed przeniesieniem bazy zgodnie z możliwościami hostingu. Nie publikuj haseł w repozytorium. Adres aplikacji należy uzupełnić po wdrożeniu. Alternatywnie PythonAnywhere: skonfiguruj WSGI, zmienne środowiskowe, HTTPS i mapowanie wyłącznie staticfiles (nie media).

### Weryfikacja v0.3
38 testów na Django z archiwum użytkownika, brak brakujących migracji, check --deploy bez ostrzeżeń w lokalnej konfiguracji produkcyjnej. Nie zweryfikowano Django 5.2, Render ani przeglądarki. Funkcje opcjonalne (WebSockets, REST, powiadomienia) nie są częścią wydania. Wcześniejszy opis ograniczeń v0.2 ma charakter historyczny.


## Aktualizacja v0.4 – PostgreSQL
Lokalnie nadal SQLite. Na Render wymagane DATABASE_URL (wewnętrzny URL PostgreSQL). Blueprint tworzy bazę portal-db i przekazuje połączenie. Dla istniejącego ręcznie utworzonego Web Service utwórz PostgreSQL w tym samym regionie, ustaw DATABASE_URL w Environment, Start Command na `bash start.sh`, zachowaj dotychczasowy DJANGO_SECRET_KEY i DJANGO_DEBUG=0. Ustaw DEMO_PASSWORD na własne silne hasło (min. 10 znaków) przed wdrożeniem; skrypt tworzy cztery konta tylko jeśli nie istnieją. Po pierwszym wdrożeniu usuń DEMO_PASSWORD z Environment. Nie zmienia to istniejących haseł. Nie publikuj sekretów.
Nowa baza jest pusta: dotychczasowe dane SQLite nie są przenoszone. Media nadal są nietrwałe na darmowym hostingu. Darmowa baza może wygasnąć zgodnie z warunkami Render.
