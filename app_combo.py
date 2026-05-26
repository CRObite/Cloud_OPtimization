from flask import Flask, request, jsonify
import hashlib
import time
import threading
import requests
import redis
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

r = redis.Redis(host='localhost', port=6380, db=0)

executor = ThreadPoolExecutor(max_workers=10)

cold_start = True

def hash_task(input_str):
    cache_key = f"hash:{input_str}"
    cached = r.get(cache_key)
    if cached:
        return cached.decode()
    
    hash_result = hashlib.sha256(input_str.encode()).hexdigest()

    r.set(cache_key, hash_result)
    r.expire(cache_key, 3600)  
    return hash_result

@app.route('/hash', methods=['POST'])
def compute_hash():
    global cold_start
    if cold_start:
        print("ХОЛОДНЫЙ СТАРТ! (2 секунды)")
        time.sleep(2)
        cold_start = False
    
    input_str = request.json.get("input", "")
    future = executor.submit(hash_task, input_str)
    result = future.result()
    return jsonify({"hash": result})

def real_warm_up():
    url = "http://127.0.0.1:5000/hash"
    payload = {"input": "warmup_forever"}
    
    time.sleep(4)  # ждём, пока Flask поднимется
    print("Запускаем настоящий warm-up...")
    
    while True:
        try:
            resp = requests.post(url, json=payload, timeout=3)
            if resp.status_code == 200:
                print("Warm-up успешен! Холодный старт устранён.")
                break
        except:
            pass
        time.sleep(1)

# Запускаем прогрев ДО app.run()
threading.Thread(target=real_warm_up, daemon=True).start()

if __name__ == '__main__':
    print("Комбо-версия запускается: потоки + кэш + настоящий warm-up")
    app.run(port=5000, threaded=True)  # threaded=True — важно для Flask