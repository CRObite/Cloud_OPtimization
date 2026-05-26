import redis
import time

r = redis.Redis(host='localhost', port=6380, db=0)

print("Пробуем подключиться...")
r.ping()                                   # ← если не вылетит — соединение есть
print("Подключение ОК!")

print("Записываем тестовый ключ...")
r.set("test_key", "hello_from_python")
r.expire("test_key", 60)

print("Читаем обратно:", r.get("test_key").decode())
time.sleep(2)