from flask import Flask, request, jsonify
import hashlib
import time
import threading
import requests  # ← добавили

app = Flask(__name__)

# Симуляция холодного старта
cold_start = True

@app.route('/hash', methods=['POST'])
def compute_hash():
    global cold_start
    if cold_start:
        print("ХОЛОДНЫЙ СТАРТ! (2 секунды)")
        time.sleep(2)
        cold_start = False
    data = request.json.get('input', '')
    hash_result = hashlib.sha256(data.encode()).hexdigest()
    return jsonify({'hash': hash_result})

# НАСТОЯЩИЙ warm-up через реальный HTTP-запрос
def real_warm_up():
    url = "http://127.0.0.1:5000/hash"
    payload = {"input": "warmup_payload"}
    
    time.sleep(3)  # даём серверу подняться
    print("Запускаем warm-up...")
    
    while True:
        try:
            response = requests.post(url, json=payload, timeout=5)
            if response.status_code == 200:
                print(f"Warm-up успешен! (статус: {response.status_code})")
                break  # один раз прогрели — и хватит
        except:
            pass  # сервер ещё не готов
        time.sleep(1)

# Запускаем прогрев ДО старта Flask
threading.Thread(target=real_warm_up, daemon=True).start()

if __name__ == '__main__':
    print("Сервер запускается...")
    app.run(port=5000)