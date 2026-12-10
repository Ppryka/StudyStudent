import hashlib
import json
import os
from datetime import datetime, timedelta
from typing import List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel

app = FastAPI(
    title="StudyStudent",
    version="1.0.0",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLIK_OGLOSZEN = os.path.join(BASE_DIR, "ogloszenia.json")
PLIK_PROFILI = os.path.join(BASE_DIR, "profile.json")


AKTYWNY_EMAIL: Optional[str] = None



KIERUNKI = [
    "Informatyka",
    "Matematyka",
    "Fizyka",
    "Elektronika",
    "Automatyka i robotyka",
    "Mechanika",
]

LATA_STUDIOW = [
    {"wartosc": 1, "etykieta": "I rok"},
    {"wartosc": 2, "etykieta": "II rok"},
    {"wartosc": 3, "etykieta": "III rok"},
    {"wartosc": 4, "etykieta": "IV rok"},
    {"wartosc": 5, "etykieta": "V rok"},
]

FORMY_PREFERENCJI = ["Stacjonarnie", "Online", "Hybrydowo"]


def hashuj_haslo(haslo: str) -> str:
    return hashlib.sha256(haslo.encode("utf-8")).hexdigest()




DOMYSLNE_PROFILE = [
    {
        "imie_nazwisko": "Anna Kowalska",
        "email": "anna@student.agh.edu.pl",
        "haslo_hash": hashuj_haslo("haslo123"),
        "kierunek": "Informatyka",
        "rok_studiow": 2,
        "preferencje": ["Stacjonarnie", "Hybrydowo"],
        "o_mnie": "Chętnie uczę się w grupie i wspólnie rozwiązuję zadania.",
        "uzupelniony": True,
    },
    {
        "imie_nazwisko": "Marek Nowak",
        "email": "marek@student.agh.edu.pl",
        "haslo_hash": hashuj_haslo("haslo123"),
        "kierunek": "Informatyka",
        "rok_studiow": 2,
        "preferencje": ["Online"],
        "o_mnie": "Szukam partnerów do powtórek z algorytmów i matematyki.",
        "uzupelniony": True,
    },
]


def zapisz_profile(lista: list):
    with open(PLIK_PROFILI, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=2)


def wczytaj_profile() -> list:
    if os.path.exists(PLIK_PROFILI):
        with open(PLIK_PROFILI, "r", encoding="utf-8") as f:
            return json.load(f)
    zapisz_profile(DOMYSLNE_PROFILE)
    return list(DOMYSLNE_PROFILE)


PROFILE = wczytaj_profile()


def znajdz_profil_po_emailu(email: Optional[str]) -> Optional[dict]:
    if not email:
        return None
    szukany = email.strip().lower()
    for p in PROFILE:
        if p.get("email", "").lower() == szukany:
            return p
    return None


def czy_profil_uzupelniony(profil: dict) -> bool:
    """Profil uzupełniony = wypełnione kierunek i rok studiów."""
    return bool(
        profil.get("kierunek")
        and profil.get("rok_studiow")
    )


def bezpieczny_profil_wlasny(profil: dict) -> dict:
    return {
        "imie_nazwisko": profil.get("imie_nazwisko", ""),
        "email": profil.get("email", ""),
        "kierunek": profil.get("kierunek"),
        "rok_studiow": profil.get("rok_studiow"),
        "preferencje": profil.get("preferencje", []),
        "o_mnie": profil.get("o_mnie", ""),
        "uzupelniony": czy_profil_uzupelniony(profil),
    }


def bezpieczny_profil_publiczny(profil: dict) -> dict:
    """Widok publiczny: BEZ adresu e-mail i hasła."""
    return {
        "imie_nazwisko": profil.get("imie_nazwisko", ""),
        "kierunek": profil.get("kierunek"),
        "rok_studiow": profil.get("rok_studiow"),
        "preferencje": profil.get("preferencje", []),
        "o_mnie": profil.get("o_mnie", ""),
        "uzupelniony": czy_profil_uzupelniony(profil),
    }


# ---------------------------------------------------------------------------
# Modele wejściowe (Rejestracja, Logowanie, Profil)
# ---------------------------------------------------------------------------

class RejestracjaWejscie(BaseModel):
    imie_nazwisko: str
    email: str
    haslo: str
    powtorz_haslo: str


class LogowanieWejscie(BaseModel):
    email: str
    haslo: str


class ProfilWejscie(BaseModel):
    imie_nazwisko: Optional[str] = None
    kierunek: Optional[str] = None
    rok_studiow: Optional[int] = None
    preferencje: List[str] = []
    o_mnie: Optional[str] = ""


def waliduj_profil(dane: ProfilWejscie) -> dict:
    bledy = {}

    if not (dane.imie_nazwisko or "").strip():
        bledy["imie_nazwisko"] = "Imię i nazwisko jest wymagane."

    if not dane.kierunek:
        bledy["kierunek"] = "Kierunek studiów jest wymagany."
    elif dane.kierunek not in KIERUNKI:
        bledy["kierunek"] = "Wybierz kierunek ze słownika."

    if dane.rok_studiow is None:
        bledy["rok_studiow"] = "Rok studiów jest wymagany."
    elif not (1 <= dane.rok_studiow <= 5):
        bledy["rok_studiow"] = "Rok studiów musi mieścić się w zakresie 1-5."

    for pref in dane.preferencje:
        if pref not in FORMY_PREFERENCJI:
            bledy["preferencje"] = "Nieprawidłowa preferencja nauki."
            break

    if dane.o_mnie and len(dane.o_mnie.strip()) > 500:
        bledy["o_mnie"] = "Opis może mieć maksymalnie 500 znaków."

    return bledy


# ---------------------------------------------------------------------------
# Endpointy: Autoryzacja i Profil (US-01)
# ---------------------------------------------------------------------------

@app.get("/api/slowniki")
def pobierz_slowniki():
    return {
        "kierunki": KIERUNKI,
        "lata": LATA_STUDIOW,
        "preferencje": FORMY_PREFERENCJI,
    }


@app.post("/api/rejestracja", status_code=201)
def zarejestruj(dane: RejestracjaWejscie):
    global AKTYWNY_EMAIL
    bledy = {}
    imie = dane.imie_nazwisko.strip()
    email = dane.email.strip().lower()

    if not imie:
        bledy["imie_nazwisko"] = "Wpisz imię i nazwisko."

    if not email or "@" not in email or "." not in email.split("@")[-1]:
        bledy["email"] = "Podaj poprawny adres e-mail."
    elif znajdz_profil_po_emailu(email):
        bledy["email"] = "Konto z tym adresem e-mail już istnieje."

    if len(dane.haslo) < 6:
        bledy["haslo"] = "Hasło musi mieć co najmniej 6 znaków."

    if dane.haslo != dane.powtorz_haslo:
        bledy["powtorz_haslo"] = "Podane hasła nie są identyczne."

    if bledy:
        raise HTTPException(
            status_code=400,
            detail={
                "komunikat": "Popraw zaznaczone pola formularza.",
                "bledne_pola": bledy,
            },
        )

    nowy_profil = {
        "imie_nazwisko": imie,
        "email": email,
        "haslo_hash": hashuj_haslo(dane.haslo),
        "kierunek": None,
        "rok_studiow": None,
        "preferencje": [],
        "o_mnie": "",
        "uzupelniony": False,
    }

    PROFILE.append(nowy_profil)
    zapisz_profile(PROFILE)
    AKTYWNY_EMAIL = email

    return {
        "message": "Konto zostało utworzone.",
        "profil": bezpieczny_profil_wlasny(nowy_profil),
    }


@app.post("/api/logowanie")
def zaloguj(dane: LogowanieWejscie):
    global AKTYWNY_EMAIL
    email = dane.email.strip().lower()
    profil = znajdz_profil_po_emailu(email)

    if not profil or profil.get("haslo_hash") != hashuj_haslo(dane.haslo):
        raise HTTPException(
            status_code=401,
            detail="Nieprawidłowy adres e-mail lub hasło.",
        )

    AKTYWNY_EMAIL = email
    return {
        "message": "Zalogowano pomyślnie.",
        "profil": bezpieczny_profil_wlasny(profil),
    }


@app.post("/api/wyloguj")
def wyloguj():
    global AKTYWNY_EMAIL
    AKTYWNY_EMAIL = None
    return {"message": "Wylogowano."}


@app.get("/api/profil")
def pobierz_moj_profil():
    profil = znajdz_profil_po_emailu(AKTYWNY_EMAIL)
    if not profil:
        raise HTTPException(status_code=401, detail="Brak aktywnej sesji. Zaloguj się.")
    return bezpieczny_profil_wlasny(profil)


@app.get("/api/profil/publiczny")
def pobierz_profil_publiczny(email: Optional[str] = None):
    cel_email = email or AKTYWNY_EMAIL
    profil = znajdz_profil_po_emailu(cel_email)
    if not profil:
        raise HTTPException(status_code=404, detail="Nie znaleziono profilu studenta.")
    return bezpieczny_profil_publiczny(profil)


@app.put("/api/profil")
def zapisz_moj_profil(dane: ProfilWejscie):
    profil = znajdz_profil_po_emailu(AKTYWNY_EMAIL)
    if not profil:
        raise HTTPException(status_code=401, detail="Brak aktywnej sesji. Zaloguj się.")

    bledy = waliduj_profil(dane)
    if bledy:
        raise HTTPException(
            status_code=400,
            detail={
                "komunikat": "Popraw zaznaczone pola formularza.",
                "bledne_pola": bledy,
            },
        )

    profil["imie_nazwisko"] = dane.imie_nazwisko.strip()
    profil["kierunek"] = dane.kierunek
    profil["rok_studiow"] = dane.rok_studiow
    profil["preferencje"] = list(dict.fromkeys(dane.preferencje))
    profil["o_mnie"] = (dane.o_mnie or "").strip()
    profil["uzupelniony"] = czy_profil_uzupelniony(profil)

    zapisz_profile(PROFILE)

    return {
        "message": "Profil zapisany",
        "profil": bezpieczny_profil_wlasny(profil),
    }


# ---------------------------------------------------------------------------
# Ogłoszenia
# ---------------------------------------------------------------------------

class Ogloszenie(BaseModel):
    tytul: Optional[str] = None
    opis: str
    kategoria: str
    tag: str
    forma: Literal["Stacjonarnie", "Online"] = "Stacjonarnie"
    status: str = "Aktywne"
    data_publikacji: Optional[str] = None


def dzis(dni_wstecz=0) -> str:
    return (datetime.now() - timedelta(days=dni_wstecz)).strftime("%Y-%m-%d")


DOMYSLNE_OGLOSZENIA = [
    {
        "id": 1,
        "tytul": "Korepetycje z matematyki",
        "opis": "Szukam osoby do wspólnego przerobienia całek przed kolokwium z matematyki.",
        "kategoria": "Nauka",
        "tag": "Matma",
        "forma": "Stacjonarnie",
        "status": "Aktywne",
        "data_publikacji": dzis(),
    },
    {
        "id": 2,
        "tytul": "Pomoc z C++",
        "opis": "Pomogę w zrozumieniu wskaźników i programowania obiektowego w C++.",
        "kategoria": "Nauka",
        "tag": "Programowanie",
        "forma": "Online",
        "status": "Aktywne",
        "data_publikacji": dzis(),
    },
    {
        "id": 3,
        "tytul": "Piwo wieczorem",
        "opis": "Szukam ekipy na wspólne wyjście na piwo dziś wieczorem.",
        "kategoria": "Wspolne wyjscie",
        "tag": "Impreza",
        "forma": "Stacjonarnie",
        "status": "Aktywne",
        "data_publikacji": dzis(),
    },
    {
        "id": 4,
        "tytul": "Rajd rowerowy jutro zbiórka",
        "opis": "Jutro organizuję rajd rowerowy, zapraszam wszystkich chętnych na zbiórkę.",
        "kategoria": "Wspolne wyjscie",
        "tag": "Sport",
        "forma": "Stacjonarnie",
        "status": "Aktywne",
        "data_publikacji": dzis(),
    },
    {
        "id": 5,
        "tytul": "Nauka fizyki na kolokwium",
        "opis": "Potrzebuję pomocy z zadaniami z mechaniki klasycznej na zaliczenie z fizyki.",
        "kategoria": "Nauka",
        "tag": "Fizyka",
        "forma": "Online",
        "status": "Aktywne",
        "data_publikacji": dzis(35),
    },
]


def zapisz_ogloszenia(lista):
    with open(PLIK_OGLOSZEN, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=2)


def wczytaj_ogloszenia() -> list:
    if os.path.exists(PLIK_OGLOSZEN):
        with open(PLIK_OGLOSZEN, "r", encoding="utf-8") as f:
            return json.load(f)

    zapisz_ogloszenia(DOMYSLNE_OGLOSZENIA)
    return DOMYSLNE_OGLOSZENIA


OGLOSZENIA = wczytaj_ogloszenia()


def wyslij_strone(nazwa_pliku="index.html"):
    sciezka_html = os.path.join(BASE_DIR, nazwa_pliku)
    if os.path.exists(sciezka_html):
        return FileResponse(sciezka_html)
    return {"message": "Witaj w aplikacji"}


@app.get("/", include_in_schema=False)
def strona_glowna():
    global AKTYWNY_EMAIL
    AKTYWNY_EMAIL = None
    return RedirectResponse(url="/logowanie")


@app.get("/ogloszenia", include_in_schema=False)
def strona_ogloszen():
    return wyslij_strone("index.html")


@app.get("/admin", include_in_schema=False)
def strona_admina():
    return wyslij_strone("index.html")


@app.get("/logowanie", include_in_schema=False)
def strona_logowania():
    return wyslij_strone("logowanie.html")


@app.get("/rejestracja", include_in_schema=False)
def strona_rejestracji():
    return wyslij_strone("rejestracja.html")


@app.get("/profil", include_in_schema=False)
def strona_profilu(email: Optional[str] = None):
    if not email and not znajdz_profil_po_emailu(AKTYWNY_EMAIL):
        return RedirectResponse(url="/logowanie")
    return wyslij_strone("profil.html")


@app.get("/api/ogloszenia")
def pobierz_ogloszenia(
    kategoria: Optional[str] = None,
    tag: Optional[str] = None,
):
    granica_30_dni = datetime.now() - timedelta(days=30)
    zmieniono = False

    for o in OGLOSZENIA:
        data_pub = datetime.strptime(o["data_publikacji"], "%Y-%m-%d")
        if o["status"] == "Aktywne" and data_pub < granica_30_dni:
            o["status"] = "Wygasłe"
            zmieniono = True

    if zmieniono:
        zapisz_ogloszenia(OGLOSZENIA)

    wyniki = [o for o in OGLOSZENIA if o["status"] == "Aktywne"]

    if kategoria:
        wyniki = [o for o in wyniki if o["kategoria"].lower() == kategoria.lower()]

    if tag:
        wyniki = [o for o in wyniki if o["tag"].lower() == tag.lower()]

    return wyniki


@app.post("/api/ogloszenia", status_code=201)
def dodaj_ogloszenie(dane: Ogloszenie):
    profil = znajdz_profil_po_emailu(AKTYWNY_EMAIL)
    if not profil:
        raise HTTPException(
            status_code=401,
            detail="Zaloguj się, aby dodać ogłoszenie.",
        )

    if not czy_profil_uzupelniony(profil):
        raise HTTPException(
            status_code=403,
            detail="Profil jest wymagany. Uzupełnij profil przed dodaniem ogłoszenia.",
        )

    opis_czysty = dane.opis.strip()
    if len(opis_czysty) < 20:
        raise HTTPException(
            status_code=400,
            detail="Opis problemu musi mieć co najmniej 20 znaków.",
        )
    if len(opis_czysty) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Opis problemu może mieć maksymalnie 1000 znaków.",
        )

    forma_czysta = dane.forma.strip()
    tytul = (dane.tytul or "") or opis_czysty[:20]
    nowe_id = max((o["id"] for o in OGLOSZENIA), default=0) + 1

    nowe = {
        "id": nowe_id,
        "tytul": tytul,
        "opis": opis_czysty,
        "kategoria": dane.kategoria,
        "tag": dane.tag,
        "forma": forma_czysta,
        "status": "Aktywne",
        "data_publikacji": dane.data_publikacji or dzis(),
    }

    OGLOSZENIA.insert(0, nowe)
    zapisz_ogloszenia(OGLOSZENIA)

    return nowe


@app.delete("/api/ogloszenia/{ogloszenie_id}")
def usun_ogloszenie(ogloszenie_id: int):
    for i, o in enumerate(OGLOSZENIA):
        if o["id"] == ogloszenie_id:
            OGLOSZENIA.pop(i)
            zapisz_ogloszenia(OGLOSZENIA)
            return {"message": "Ogłoszenie zostało usunięte.", "id": ogloszenie_id}

    raise HTTPException(status_code=404, detail="Nie znaleziono ogłoszenia o podanym id.")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)