from locust import HttpUser, task, between
import random

class MyUser(HttpUser):
    wait_time = between(1, 2)  # Задержка между запросами пользователя

    @task
    def compute_hash(self):
        # Отправляем POST-запрос с случайным input (для теста кэша используй повторяющиеся)
        self.client.post("/hash", json={"input": str(random.randint(1, 100))})