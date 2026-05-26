from flask import Flask, request, jsonify
import hashlib
import time

app = Flask(__name__)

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
    hash_result = hashlib.sha256(input_str.encode()).hexdigest()
    return jsonify({'hash': hash_result})

if __name__ == '__main__':
    app.run(port=5000)