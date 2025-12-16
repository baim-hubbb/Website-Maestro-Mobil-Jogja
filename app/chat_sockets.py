from flask_socketio import SocketIO, emit, join_room
from datetime import datetime
from app.models import db, Chat
from app import socketio

@socketio.on('join')
def on_join(data):
    room = data['room']
    join_room(room)

@socketio.on('send_message')
def handle_send_message(data):
    # Simpan ke database
    msg = Chat(
        sender_id=data['sender_id'],
        receiver_id=data['receiver_id'],
        message=data['message'],
        created_at=datetime.utcnow()
    )
    db.session.add(msg)
    db.session.commit()

    # Kirim ke room penerima
    room_name = f"chat_{data['receiver_id']}"
    emit('receive_message', {
        'sender_id': data['sender_id'],
        'message': data['message'],
        'timestamp': msg.created_at.strftime('%Y-%m-%d %H:%M')
    }, to=room_name)