from flask import Flask, request, jsonify
import hashlib
import time
import redis

app = Flask(__name__)

r = redis.Redis(host='localhost', port=6380, db=0)

# Симуляция холодного старта: задержка при первом запуске
cold_start = True

@app.route('/hash', methods=['POST'])
def compute_hash():
    global cold_start
    if cold_start:
        time.sleep(2)  # Искусственная задержка 2 секунды
        cold_start = False
    data = request.json
    input_str = data['input']
    cache_key = f"hash:{input_str}"
    cached = r.get(cache_key)
    if cached:
        return jsonify({'hash': cached.decode()})
    hash_result = hashlib.sha256(input_str.encode()).hexdigest()
    r.set(cache_key, hash_result)
    r.expire(cache_key, 3600)
    return jsonify({'hash': hash_result})

if __name__ == '__main__':
    app.run(port=5000)