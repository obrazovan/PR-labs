import imaplib
import poplib
import smtplib
from email.mime.text import MIMEText
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_socketio import SocketIO

app = Flask(__name__)
CORS(app) # Чтобы фронтенд мог делать запросы к API
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Подключение к контейнеру db-service
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:pass@db-service/todo_db'
db = SQLAlchemy(app)

# Настройки почты (согласно Dockerfile в папке mail)
MAIL_SERVER = 'mail-service'
MAIL_USER = 'alexandr@example.com'
MAIL_PASS = 'password'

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
    socketio.emit('task_updated', {'data': 'refresh'}, namespace='/')
    return jsonify({"id": new_task.id}), 201

@app.route('/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    t = Task.query.get_or_404(id)
    data = request.json
    t.title = data.get('title', t.title)
    t.description = data.get('description', t.description)
    t.status = data.get('status', t.status)
    db.session.commit()
    socketio.emit('task_updated', {'data': 'refresh'}, namespace='/')
    return jsonify({"message": "Updated"})

@app.route('/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    t = Task.query.get_or_404(id)
    db.session.delete(t)
    db.session.commit()
    socketio.emit('task_updated', {'data': 'refresh'}, namespace='/')
    return '', 204


# 1. SMTP: Отправка данных задачи на почту
@app.route('/tasks/<int:id>/send-email', methods=['POST'])
def send_task_email(id):
    task = Task.query.get_or_404(id)

    # Формируем текст письма
    msg_content = f"Задача: {task.title}\nОписание: {task.description}\nСтатус: {'Выполнено' if task.status else 'В процессе'}"
    msg = MIMEText(msg_content)
    msg['Subject'] = f'Инфо о задаче №{task.id}'
    msg['From'] = MAIL_USER
    msg['To'] = MAIL_USER  # Отправляем самому себе для теста

    try:
        # Подключаемся к GreenMail по SMTP (порт 3025)
        with smtplib.SMTP(MAIL_SERVER, 3025) as server:
            server.login(MAIL_USER, MAIL_PASS)
            server.sendmail(MAIL_USER, [MAIL_USER], msg.as_string())
        return jsonify({'message': 'Письмо отправлено через SMTP'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# 2. IMAP: Получение списка заголовков писем
@app.route('/emails/imap', methods=['GET'])
def check_imap():
    try:
        # Подключаемся по IMAP (порт 3143)
        mail = imaplib.IMAP4(MAIL_SERVER, 3143)
        mail.login(MAIL_USER, MAIL_PASS)
        mail.select('INBOX')

        # Ищем все сообщения
        _, data = mail.search(None, 'ALL')
        mail_ids = data[0].split()

        emails = []
        for m_id in mail_ids[-5:]:  # Берем последние 5 писем
            mail.fetch(m_id, '(RFC822)')
            emails.append(f'Письмо ID: {m_id.decode()}')

        mail.logout()
        return jsonify({'protocol': 'IMAP', 'emails': emails})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# 3. POP3: Проверка количества писем в ящике
@app.route('/emails/pop3', methods=['GET'])
def check_pop3():
    try:
        # Подключаемся по POP3 (порт 3110)
        mailbox = poplib.POP3(MAIL_SERVER, 3110)
        mailbox.user(MAIL_USER)
        mailbox.pass_(MAIL_PASS)

        # Получаем статистику: (количество сообщений, общий размер)
        num_messages, total_size = mailbox.stat()
        mailbox.quit()

        return jsonify({
            'protocol': 'POP3',
            'message_count': num_messages,
            'total_size': total_size
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)