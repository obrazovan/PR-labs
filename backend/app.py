from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Чтобы фронтенд мог делать запросы к API

# Подключение к контейнеру db-service
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:pass@db-service/todo_db'
db = SQLAlchemy(app)

class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.Boolean, default=False)

@app.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    return jsonify([{"id": t.id, "title": t.title, "description": t.description, "status": t.status} for t in tasks])

@app.route('/tasks/<int:id>', methods=['GET'])
def get_task(id):
    t = Task.query.get_or_404(id)
    return jsonify({"id": t.id, "title": t.title, "description": t.description, "status": t.status})

@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.json
    new_task = Task(title=data['title'], description=data.get('description', ''))
    db.session.add(new_task)
    db.session.commit()
    return jsonify({"id": new_task.id}), 201

@app.route('/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    t = Task.query.get_or_404(id)
    data = request.json
    t.title = data.get('title', t.title)
    t.description = data.get('description', t.description)
    t.status = data.get('status', t.status)
    db.session.commit()
    return jsonify({"message": "Updated"})

@app.route('/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    t = Task.query.get_or_404(id)
    db.session.delete(t)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)