from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Адрес сервиса A внутри Docker-сети (имя контейнера)
SERVICE_A_URL = "http://service_a:5000"   # имя контейнера A

# Эндпоинт для получения всех задач из A
@app.route('/check-tasks', methods=['GET'])
def check_tasks():
    try:
        resp = requests.get(f"{SERVICE_A_URL}/tasks")
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

# Эндпоинт для создания задачи в A
@app.route('/create-task', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    try:
        resp = requests.post(f"{SERVICE_A_URL}/tasks", json=data)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

# Эндпоинт для обновления задачи в A (PUT)
@app.route('/update-task/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    try:
        resp = requests.put(f"{SERVICE_A_URL}/tasks/{task_id}", json=data)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

# Эндпоинт для удаления задачи в A
@app.route('/delete-task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    try:
        resp = requests.delete(f"{SERVICE_A_URL}/tasks/{task_id}")
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)