
import json
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
from src import main


# Przygotowanie osobnego środowiska dla każdego testu
@pytest.fixture
def client(tmp_path, monkeypatch):
    plik = tmp_path / "ogloszenia_testowe.json"

    dane = deepcopy(main.DOMYSLNE_OGLOSZENIA)

    for ogloszenie in dane:
        ogloszenie["data_publikacji"] = main.dzis()

    dane[-1]["data_publikacji"] = main.dzis(35)

    monkeypatch.setattr(main, "PLIK_OGLOSZEN", str(plik))
    monkeypatch.setattr(main, "OGLOSZENIA", dane)
    monkeypatch.setattr(
        main, "PROFIL_STUDENTA",
        {"uzupelniony": True}
    )

    main.zapisz_ogloszenia(dane)

    with TestClient(main.app) as klient:
        yield klient


def nowe_ogloszenie():
    return {
        "tytul": "Nauka matematyki",
        "opis": "Szukam osoby do wspólnej nauki matematyki.",
        "kategoria": "Nauka",
        "tag": "Matma",
        "forma": "Online"
    }


# 1. Pobieranie aktywnych ogłoszeń
def test_pobieranie_ogloszen(client):
    response = client.get("/api/ogloszenia")

    assert response.status_code == 200
    assert len(response.json()) == 4
    assert all(
        o["status"] == "Aktywne"
        for o in response.json()
    )


# 2. Dodawanie ogłoszenia i zapis do JSON
def test_dodawanie_ogloszenia(client):
    response = client.post(
        "/api/ogloszenia",
        json=nowe_ogloszenie()
    )

    assert response.status_code == 201

    dodane = response.json()

    assert dodane["tytul"] == "Nauka matematyki"
    assert dodane["status"] == "Aktywne"

    with open(main.PLIK_OGLOSZEN, encoding="utf-8") as f:
        zapisane = json.load(f)

    assert dodane in zapisane


# 3. Dodanie i ponowne pobranie ogłoszenia
def test_dodanie_i_pobranie(client):
    response = client.post(
        "/api/ogloszenia",
        json=nowe_ogloszenie()
    )

    assert response.status_code == 201

    dodane = response.json()
    lista = client.get("/api/ogloszenia")

    assert lista.status_code == 200
    assert dodane in lista.json()


# 4. Filtrowanie według kategorii
def test_filtrowanie_kategorii(client):
    response = client.get(
        "/api/ogloszenia",
        params={"kategoria": "Nauka"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert all(
        o["kategoria"] == "Nauka"
        for o in response.json()
    )


# 5. Filtrowanie według tagu
def test_filtrowanie_tagu(client):
    response = client.get(
        "/api/ogloszenia",
        params={"tag": "Matma"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["tag"] == "Matma"


# 6. Łączenie filtrów
def test_laczenie_filtrow(client):
    response = client.get(
        "/api/ogloszenia",
        params={"kategoria": "Nauka", "tag": "Matma"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 1


# 7. Brak wyników filtrowania
def test_brak_wynikow(client):
    response = client.get(
        "/api/ogloszenia",
        params={"tag": "Nieistniejacy"}
    )

    assert response.status_code == 200
    assert response.json() == []


# 8. Wygaszanie ogłoszenia i aktualizacja JSON
def test_wygasanie_ogloszenia(client):
    response = client.get("/api/ogloszenia")

    assert response.status_code == 200
    assert not any(
        o["id"] == 5 for o in response.json()
    )

    with open(main.PLIK_OGLOSZEN, encoding="utf-8") as f:
        zapisane = json.load(f)

    wygasle = next(o for o in zapisane if o["id"] == 5)

    assert wygasle["status"] == "Wygasłe"


# 9. Usuwanie ogłoszenia
def test_usuwanie_ogloszenia(client):
    response = client.delete("/api/ogloszenia/1")

    assert response.status_code == 200

    lista = client.get("/api/ogloszenia")

    assert lista.status_code == 200
    assert not any(o["id"] == 1 for o in lista.json())

    with open(main.PLIK_OGLOSZEN, encoding="utf-8") as f:
        zapisane = json.load(f)

    assert not any(o["id"] == 1 for o in zapisane)


# 10. Usuwanie nieistniejącego ogłoszenia
def test_usuwanie_nieistniejacego(client):
    response = client.delete("/api/ogloszenia/999")

    assert response.status_code == 404


# 11. Dodawanie ogłoszenia z za krótkim opisem
def test_niepoprawny_opis(client):
    dane = nowe_ogloszenie()
    dane["opis"] = "Za krótki"

    response = client.post("/api/ogloszenia", json=dane)

    assert response.status_code == 400


# 12. Niepoprawna forma spotkania
def test_niepoprawna_forma(client):
    dane = nowe_ogloszenie()
    dane["forma"] = "Niepoprawna"

    response = client.post("/api/ogloszenia", json=dane)

    assert response.status_code == 422


# 13. Dodawanie ogłoszenia bez pełnego profilu
def test_niepelny_profil(client, monkeypatch):
    monkeypatch.setattr(
        main, "PROFIL_STUDENTA",
        {"uzupelniony": False}
    )

    response = client.post(
        "/api/ogloszenia",
        json=nowe_ogloszenie()
    )

    assert response.status_code == 403
