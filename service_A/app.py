from flask import Flask, request, jsonify

app = Flask(__name__)

# Хранилище задач 
tasks = [
    {"id": 1, "title": "Сделать лабу", "done": False},
    {"id": 2, "title": "Почитать книгу", "done": False}
]
next_id = 3

# Получить все задачи
@app.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(tasks), 200

# Получить одну задачу по id
@app.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = next((t for t in tasks if t["id"] == task_id), None)
    if task:
        return jsonify(task), 200
    return jsonify({"error": "Task not found"}), 404

# Создать новую задачу
@app.route('/tasks', methods=['POST'])
def create_task():
    global next_id
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    new_task = {
        "id": next_id,
        "title": data['title'],
        "done": data.get('done', False)
    }
    tasks.append(new_task)
    next_id += 1
    return jsonify(new_task), 201

# Обновить задачу полностью
@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    task['title'] = data['title']
    task['done'] = data.get('done', task['done'])
    return jsonify(task), 200

# Удалить задачу
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    global tasks
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    tasks = [t for t in tasks if t["id"] != task_id]
    return jsonify({"message": "Task deleted"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)