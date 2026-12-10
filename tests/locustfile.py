from locust import HttpUser, task, between


class StudyStudentUser(HttpUser):

    wait_time = between(1, 3)

    @task(3)
    def pobieranie_ogloszen(self):
        self.client.get("/api/ogloszenia")

    @task(2)
    def filtrowanie_kategorii(self):
        self.client.get(
            "/api/ogloszenia?kategoria=Nauka"
        )

    @task(2)
    def filtrowanie_tagu(self):
        self.client.get(
            "/api/ogloszenia?tag=Matma"
        )

    @task(1)
    def laczenie_filtrow(self):
        self.client.get(
            "/api/ogloszenia?kategoria=Nauka&tag=Matma"
        )

    @task(1)
    def strona_glowna(self):
        self.client.get("/")