from locust import HttpUser, task, between, events
import time

# Делаем так, чтобы первый пользователь стартовал один и подождал 5 сек
first_user_started = False

class MyUser(HttpUser):
    wait_time = between(1, 3)
    host = "http://127.0.0.1:5000"

    def on_start(self):
        global first_user_started
        if not first_user_started:
            first_user_started = True
            print("Первый пользователь стартовал — измеряем холодный старт")
            time.sleep(5)  # даём 5 секунд, чтобы точно был только один запрос

    @task
    def compute_hash(self):
        self.client.post("/hash", json={"input": "test_cold_start"})