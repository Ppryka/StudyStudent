
import pytest
from datetime import datetime, timedelta
from fastapi import HTTPException
from pydantic import ValidationError
from unittest.mock import mock_open, patch

# Izolacja od pliku JSON podczas importowania aplikacji
with patch("builtins.open", mock_open(read_data="[]")):
    with patch("os.path.exists", return_value=True):
        from src import main


# Przygotowanie niezaleznych danych testowych
@pytest.fixture(autouse=True)
def izolacja(monkeypatch):
    monkeypatch.setattr(main, "OGLOSZENIA", [{"id": 1}])
    monkeypatch.setattr(main, "PROFIL_STUDENTA",
                        {"uzupelniony": True})
    monkeypatch.setattr(main, "zapisz_ogloszenia",
                        lambda lista: None)


def dane_ogloszenia(opis, **kwargs):
    return main.Ogloszenie(
        opis=opis,
        kategoria="Nauka",
        tag="Matma",
        **kwargs
    )


# UT-01: Aktualna data
def test_aktualna_data():
    assert main.dzis() == datetime.now().strftime("%Y-%m-%d")


# UT-02: Data sprzed 30 dni
def test_data_30_dni_wstecz():
    oczekiwana = datetime.now() - timedelta(days=30)
    assert main.dzis(30) == oczekiwana.strftime("%Y-%m-%d")


# UT-03: Domyslny status
def test_domyslny_status():
    dane = dane_ogloszenia("a" * 20)
    assert dane.status == "Aktywne"


# UT-04: Domyslna forma spotkania
def test_domyslna_forma():
    dane = dane_ogloszenia("a" * 20)
    assert dane.forma == "Stacjonarnie"


# UT-05: Niepoprawna forma spotkania
def test_niepoprawna_forma():
    with pytest.raises(ValidationError):
        dane_ogloszenia("a" * 20, forma="Nieznana")


# UT-06: Za krotki opis
def test_opis_19_znakow():
    with pytest.raises(HTTPException) as blad:
        main.dodaj_ogloszenie(dane_ogloszenia("a" * 19))
    assert blad.value.status_code == 400


# UT-07: Minimalna poprawna dlugosc
def test_opis_20_znakow():
    wynik = main.dodaj_ogloszenie(dane_ogloszenia("a" * 20))
    assert len(wynik["opis"]) == 20


# UT-08: Maksymalna poprawna dlugosc
def test_opis_1000_znakow():
    wynik = main.dodaj_ogloszenie(dane_ogloszenia("a" * 1000))
    assert len(wynik["opis"]) == 1000


# UT-09: Za dlugi opis
def test_opis_1001_znakow():
    with pytest.raises(HTTPException) as blad:
        main.dodaj_ogloszenie(dane_ogloszenia("a" * 1001))
    assert blad.value.status_code == 400


# UT-10: Nieuzupelniony profil
def test_niepelny_profil(monkeypatch):
    monkeypatch.setitem(main.PROFIL_STUDENTA,
                        "uzupelniony", False)

    with pytest.raises(HTTPException) as blad:
        main.dodaj_ogloszenie(dane_ogloszenia("a" * 20))

    assert blad.value.status_code == 403


# UT-11: Automatyczne generowanie tytulu
def test_automatyczny_tytul():
    opis = "Szukam osoby do wspolnej nauki matematyki"
    wynik = main.dodaj_ogloszenie(dane_ogloszenia(opis))
    assert wynik["tytul"] == opis[:20]


# UT-12: Usuwanie zbednych spacji
def test_usuwanie_spacji():
    opis = "   " + "a" * 25 + "   "
    wynik = main.dodaj_ogloszenie(dane_ogloszenia(opis))
    assert wynik["opis"] == "a" * 25
