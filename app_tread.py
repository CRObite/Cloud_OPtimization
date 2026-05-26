from flask import Flask, request, jsonify
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

executor = ThreadPoolExecutor(max_workers=10)  # 10 потоков

# Симуляция холодного старта: задержка при первом запуске
cold_start = True

def hash_task(input_str):
    return hashlib.sha256(input_str.encode()).hexdigest()

@app.route('/hash', methods=['POST'])
def compute_hash():
    global cold_start
    if cold_start:
        time.sleep(2)  # Искусственная задержка 2 секунды
        cold_start = False
    data = request.json
    input_str = data['input']
    future = executor.submit(hash_task, input_str)
    hash_result = future.result()
    return jsonify({'hash': hash_result})

if __name__ == '__main__':
    app.run(port=5000)