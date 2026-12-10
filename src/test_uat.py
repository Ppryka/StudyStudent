import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLIK_PROFILI = os.path.join(BASE_DIR, "profile.json")
PLIK_OGLOSZEN = os.path.join(BASE_DIR, "ogloszenia.json")
PORT = 8000
BASE_URL = f"http://127.0.0.1:{PORT}"


PAUZA_MIEDZY_KROKAMI = 3.0
TEMPO_PISANIA_LITERY = 0.06


def pauza(sekundy: float = PAUZA_MIEDZY_KROKAMI):
    time.sleep(sekundy)


def wpisz(element, tekst: str):
    element.clear()
    for znak in tekst:
        element.send_keys(znak)
        time.sleep(TEMPO_PISANIA_LITERY)


def czy_port_zajety(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def czekaj_na_serwer(url: str, timeout: float = 10.0):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(f"{url}/api/slowniki", timeout=1) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.2)
    raise RuntimeError(f"Serwer uvicorn nie uruchomił się pod adresem {url} w ciągu {timeout}s.")


@pytest.fixture(scope="session", autouse=True)
def srodowisko_uat():
    if czy_port_zajety(PORT):
        raise RuntimeError(f"Port {PORT} jest już zajęty. Zatrzymaj serwer przed testem.")

    backup_dir = tempfile.mkdtemp(prefix="studystudent_uat_backup_")
    mial_profile = os.path.exists(PLIK_PROFILI)
    mial_ogloszenia = os.path.exists(PLIK_OGLOSZEN)

    if mial_profile:
        shutil.copy2(PLIK_PROFILI, os.path.join(backup_dir, "profile.json"))
    if mial_ogloszenia:
        shutil.copy2(PLIK_OGLOSZEN, os.path.join(backup_dir, "ogloszenia.json"))

    proces_serwera = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=BASE_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    try:
        czekaj_na_serwer(BASE_URL)
        yield
    finally:
        proces_serwera.terminate()
        try:
            proces_serwera.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proces_serwera.kill()

        if mial_profile:
            shutil.copy2(os.path.join(backup_dir, "profile.json"), PLIK_PROFILI)
        elif os.path.exists(PLIK_PROFILI):
            os.remove(PLIK_PROFILI)

        if mial_ogloszenia:
            shutil.copy2(os.path.join(backup_dir, "ogloszenia.json"), PLIK_OGLOSZEN)
        elif os.path.exists(PLIK_OGLOSZEN):
            os.remove(PLIK_OGLOSZEN)

        shutil.rmtree(backup_dir, ignore_errors=True)


def test_pelny_scenariusz_biznesowy_uat():
    tytul_ogloszenia = "Wspólna nauka analizy matematycznej UAT"
    opis_ogloszenia = (
        "Szukam studenta z II roku do wspólnego przerobienia granic, pochodnych i całek przed kolokwium."
    )

    driver = webdriver.Edge()
    driver.maximize_window()
    wait = WebDriverWait(driver, 10)

    try:
#logowanie i uzupełnianie profilu
        driver.get(BASE_URL)
        wait.until(EC.url_to_be(f"{BASE_URL}/logowanie"))
        pauza()

        wpisz(driver.find_element(By.ID, "in-email"), "anna@student.agh.edu.pl")
        pauza()

        wpisz(driver.find_element(By.ID, "in-haslo"), "haslo123")
        pauza()

        driver.find_element(By.ID, "btn-zaloguj").click()
        wait.until(EC.url_to_be(f"{BASE_URL}/profil"))
        wait.until(lambda d: len(Select(d.find_element(By.ID, "in-kierunek")).options) > 1)
        pauza()

        wpisz(driver.find_element(By.ID, "in-imie"), "Anna Kowalska")
        pauza()

        Select(driver.find_element(By.ID, "in-kierunek")).select_by_value("Matematyka")
        pauza()

        Select(driver.find_element(By.ID, "in-rok")).select_by_value("3")
        pauza()

        cb_online = driver.find_element(By.CSS_SELECTOR, "input[name='preferencje'][value='Online']")
        if not cb_online.is_selected():
            cb_online.click()
        pauza()

        wpisz(driver.find_element(By.ID, "in-omnie"), "Przygotowuję się do sesji z analizy i algebry.")
        pauza()

        driver.find_element(By.ID, "btn-zapisz").click()

        komunikat = wait.until(EC.visibility_of_element_located((By.ID, "komunikat")))
        assert komunikat.text == "Profil zapisany"
        assert driver.find_element(By.ID, "card-status").text == "✓ Profil uzupełniony"
        pauza(4.0)

#dodawanie ogloszenia
        driver.find_element(By.CSS_SELECTOR, ".nav-tabs a[href='/ogloszenia']").click()
        wait.until(EC.url_to_be(f"{BASE_URL}/ogloszenia"))
        pauza()

        driver.find_element(By.ID, "btn-dodaj").click()
        wait.until(EC.visibility_of_element_located((By.ID, "formularz")))
        pauza()

        wpisz(driver.find_element(By.ID, "pole-tytul"), tytul_ogloszenia)
        pauza()

        wpisz(driver.find_element(By.ID, "pole-opis"), opis_ogloszenia)
        pauza()

        Select(driver.find_element(By.ID, "pole-kategoria")).select_by_value("Nauka")
        pauza()

        Select(driver.find_element(By.ID, "pole-tag")).select_by_value("Matma")
        pauza()

        Select(driver.find_element(By.ID, "pole-forma")).select_by_value("Online")
        pauza()

        driver.find_element(By.ID, "btn-opublikuj").click()
        wait.until(EC.invisibility_of_element_located((By.ID, "formularz")))
        pauza(4.0)

#filtrowanie
        driver.find_element(By.CSS_SELECTOR, "#kontener-kategorii button[data-kat='Nauka']").click()
        pauza()

        tag_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//div[@id='kontener-tagow']//button[text()='Matma']"))
        )
        tag_btn.click()
        pauza()

        wait.until(
            EC.text_to_be_present_in_element((By.ID, "status-filtrow"), "Kategoria: Nauka, Tag: Matma")
        )

        karty = driver.find_elements(By.CSS_SELECTOR, ".ogloszenie")
        pasujace = [k for k in karty if tytul_ogloszenia in k.text]
        assert len(pasujace) == 1
        assert opis_ogloszenia in pasujace[0].text
        assert "#Matma" in pasujace[0].text
        assert "Online" in pasujace[0].text

        
        pauza(6.0)

    finally:
        driver.quit()