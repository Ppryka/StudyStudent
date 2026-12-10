# Plan testowania aplikacji StudyStudent

## 1. Cel testowania

Celem testowania jest weryfikacja poprawności działania
aplikacji StudyStudent oraz jej zgodności z wymaganiami
funkcjonalnymi i niefunkcjonalnymi.

Testowanie obejmuje aktualnie zaimplementowane
funkcjonalności aplikacji.

## 2. Zakres testowania

W projekcie przewidziano cztery rodzaje testów:

- Testy jednostkowe.
- Testy komponentowe (integracyjne).
- Testy wydajnościowe.
- Automatyczne testy akceptacyjne UAT z wykorzystaniem UI.

## 3. Środowisko testowe

- System operacyjny: Windows 10.
- Język programowania: Python 3.15.2.
- Framework aplikacji: FastAPI.
- Środowisko programistyczne: Visual Studio Code.
- Framework testowy: pytest 9.2.0.
- Pomiar pokrycia kodu: pytest-cov.
- Generowanie raportów: pytest-html.
- Środowisko wirtualne: .venv.
- Repozytorium: GitHub.

## 4. Testy jednostkowe

### 4.1. Cel testów

Celem testów jednostkowych jest sprawdzenie poprawności
działania poszczególnych funkcji, metod i modeli danych
w izolacji od zależności zewnętrznych.

Testy wykorzystują framework pytest, asercje assert
oraz mechanizmy mockowania z biblioteki unittest.mock.

### 4.2. Lokalizacja testów

Plik: tests/test_unit.py

### 4.3. Przypadki testowe

| ID | Przypadek testowy | Wynik |
|---|---|---|
| UT-01 | Sprawdzenie aktualnej daty | PASS |
| UT-02 | Sprawdzenie daty 30 dni wstecz | PASS |
| UT-03 | Sprawdzenie domyślnego statusu | PASS |
| UT-04 | Sprawdzenie domyślnej formy spotkania | PASS |
| UT-05 | Odrzucenie niepoprawnej formy spotkania | PASS |
| UT-06 | Walidacja opisu o długości 19 znaków | PASS |
| UT-07 | Walidacja opisu o długości 20 znaków | PASS |
| UT-08 | Walidacja opisu o długości 1000 znaków | PASS |
| UT-09 | Walidacja opisu o długości 1001 znaków | PASS |
| UT-10 | Weryfikacja niepełnego profilu | PASS |
| UT-11 | Automatyczne generowanie tytułu | PASS |
| UT-12 | Usuwanie zbędnych spacji | PASS |

### 4.4. Uruchomienie testów

Polecenie:

    python -m pytest tests/test_unit.py -v

Pomiar pokrycia kodu:

    python -m pytest tests/test_unit.py -v --cov=src --cov-report=term-missing

Generowanie raportów HTML:

    python -m pytest tests/test_unit.py -v --cov=src --cov-report=term-missing --cov-report=html --html=raport_jednostkowe.html --self-contained-html

### 4.5. Wyniki testowania

Data wykonania: 10.12.2026 r.

| Parametr | Wynik |
|---|---|
| Liczba wykonanych testów | 12 |
| Liczba zaliczonych testów | 12 |
| Liczba niezaliczonych testów | 0 |
| Skuteczność zaliczenia testów | 100% |
| Czas wykonania według raportu HTML | 665 ms |
| Liczba instrukcji kodu | 84 |
| Liczba pokrytych instrukcji | 51 |
| Liczba niepokrytych instrukcji | 33 |
| Pokrycie kodu | 61% |

### 4.6. Raporty

- Raport testów: raport_jednostkowe.html.
- Raport pokrycia kodu: htmlcov/index.html.

### 4.7. Wnioski

Wszystkie 12 testów jednostkowych zakończyło się
wynikiem pozytywnym.

Zweryfikowano między innymi walidację danych,
wartości domyślne, wartości graniczne długości opisu
oraz obsługę niepoprawnych danych.

Uzyskano pokrycie kodu na poziomie 61%.
Wymagany w dokumentacji poziom 80% nie został
jeszcze osiągnięty.

Pokrycie zostanie ponownie zweryfikowane po
wykonaniu kolejnych testów.

## 5. Testy komponentowe (integracyjne)

## 5. Testy komponentowe (integracyjne)

### 5.1. Cel testów

Celem testów integracyjnych jest sprawdzenie
poprawności współpracy poszczególnych komponentów
aplikacji StudyStudent, w szczególności API,
modelu danych, logiki biznesowej oraz mechanizmu
przechowywania ogłoszeń w pliku JSON.

### 5.2. Wykorzystane narzędzia

- pytest – framework testowy,
- FastAPI TestClient – testowanie endpointów API,
- httpx – obsługa żądań HTTP,
- pytest-cov – pomiar pokrycia kodu,
- pytest-html – generowanie raportów HTML.

### 5.3. Przypadki testowe

| ID | Przypadek testowy | Wynik |
|---|---|---|
| IT-01 | Pobieranie ogłoszeń | PASS |
| IT-02 | Dodawanie ogłoszenia | PASS |
| IT-03 | Dodanie i pobranie ogłoszenia | PASS |
| IT-04 | Filtrowanie według kategorii | PASS |
| IT-05 | Filtrowanie według tagu | PASS |
| IT-06 | Łączenie filtrów | PASS |
| IT-07 | Brak wyników filtrowania | PASS |
| IT-08 | Wygasanie ogłoszenia | PASS |
| IT-09 | Usuwanie ogłoszenia | PASS |
| IT-10 | Usuwanie nieistniejącego ogłoszenia | PASS |
| IT-11 | Niepoprawny opis ogłoszenia | PASS |
| IT-12 | Niepoprawna forma spotkania | PASS |
| IT-13 | Nieuzupełniony profil studenta | PASS |

### 5.4. Uruchomienie testów

Testy znajdują się w pliku:
tests/test_integration.py

Polecenie uruchamiające:

    python -m pytest tests/test_integration.py -v

### 5.5. Wyniki testów

- Data wykonania: 10.12.2026
- Liczba testów: 13
- Testy zaliczone: 13
- Testy niezaliczone: 0
- Skuteczność wykonania testów: 100%
- Pokrycie kodu: 87%
- Liczba instrukcji kodu: 84
- Instrukcje objęte pokryciem: 73
- Instrukcje nieobjęte pokryciem: 11
- Ostrzeżenia: 1 (dotyczące biblioteki httpx)

### 5.6. Raporty

- Raport testów: raport_integracyjne.html
- Raport pokrycia: htmlcov_integration/index.html

### 5.7. Wnioski

Wszystkie przygotowane testy integracyjne
zakończyły się powodzeniem. Wyniki potwierdzają
poprawną współpracę komponentów aplikacji
w zakresie przetestowanych scenariuszy.

Uzyskane pokrycie kodu wynosi 87%, co przekracza
wymagany w dokumentacji projektu próg 80%.

Testy dotyczą aktualnie zaimplementowanych
funkcjonalności aplikacji StudyStudent.

## 6. Testy wydajnościowe

### 6.1. Cel testów

Celem testów wydajnościowych jest sprawdzenie czasu odpowiedzi
aplikacji StudyStudent, przepustowości oraz stabilności działania
przy jednoczesnym dostępie wielu użytkowników.

### 6.2. Narzędzia i środowisko

- Narzędzie testowe: Locust 2.48.0.
- Serwer aplikacji: Uvicorn.
- Framework: FastAPI.
- Środowisko: lokalne, Windows.
- Adres aplikacji: http://127.0.0.1:8000.
- Plik testowy: `tests/locustfile.py`.

### 6.3. Scenariusze testowe

- Wyświetlanie strony głównej.
- Pobieranie listy ogłoszeń.
- Filtrowanie ogłoszeń według kategorii.
- Filtrowanie ogłoszeń według tagu.
- Jednoczesne filtrowanie według kategorii i tagu.

### 6.4. Kryteria akceptacji

- Obsługa 500 jednoczesnych użytkowników.
- Przepustowość co najmniej 100 żądań na sekundę.
- Odsetek błędów poniżej 1%.
- Czas odpowiedzi p95 nieprzekraczający 500 ms.
- Czas odpowiedzi p99 nieprzekraczający 1000 ms.

### 6.5. Wyniki testów

Testy przeprowadzono 10 grudnia 2026 r. dla trzech
poziomów obciążenia: 50, 100 oraz 500 użytkowników.

| Parametr | 50 użytkowników | 100 użytkowników | 500 użytkowników |
|---|---:|---:|---:|
| Liczba żądań | 5729 | 14148 | 46778 |
| Liczba błędów | 0 | 0 | 0 |
| Odsetek błędów | 0% | 0% | 0% |
| RPS | 25 | 47,9 | 247,8 |
| Średni czas odpowiedzi | 2,87 ms | 3,24 ms | 6,43 ms |
| Mediana | 3 ms | 3 ms | 5 ms |
| p95 | 4 ms | 5 ms | 12 ms |
| p99 | 7 ms | 13 ms | 50 ms |
| Maksymalny czas odpowiedzi | 63 ms | 63 ms | 464 ms |

### 6.6. Raporty z testów

Wygenerowane raporty HTML zapisano w głównym
katalogu projektu:

- [Raport dla 50 użytkowników](../raport_wydajnosci_50.html)
- [Raport dla 100 użytkowników](../raport_wydajnosci_100.html)
- [Raport dla 500 użytkowników](../raport_wydajnosci_500.html)

### 6.7. Wnioski

W trakcie wszystkich trzech testów wydajnościowych
nie odnotowano żadnych nieudanych żądań.

Przy obciążeniu 500 jednoczesnymi użytkownikami
aplikacja osiągnęła przepustowość 247,8 żądania
na sekundę, przekraczając wymagany próg 100 RPS.

Uzyskane czasy odpowiedzi p95 i p99 mieszczą się
w granicach określonych w wymaganiach niefunkcjonalnych.

Wyniki potwierdzają spełnienie kryteriów wydajnościowych
w zakresie przeprowadzonych scenariuszy lokalnych.

Testy dotyczą aktualnie zaimplementowanych funkcjonalności
aplikacji. Nie przeprowadzono odrębnej weryfikacji
wydajności przy 10 000 aktywnych ogłoszeń ani w środowisku
produkcyjnym.

## 7. Automatyczne testy akceptacyjne UAT

Do wykonania.