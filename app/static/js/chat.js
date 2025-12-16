const socket = io();  // hubungkan ke server socket.io

// Hanya untuk customer
const chatForm = document.getElementById("chat-form");
const chatWindow = document.getElementById("chat-window");
const chatInput = document.getElementById("chat-input");

if(chatForm) {
    const room = `chat_${chatForm.dataset.userId}`;
    socket.emit('join', { room: room });

    chatForm.addEventListener("submit", e => {
        e.preventDefault();
        const msg = chatInput.value.trim();
        if(!msg) return;

        // Kirim pesan ke server
        socket.emit('send_message', {
            message: msg,
            sender_id: parseInt(chatForm.dataset.userId),
            receiver_id: parseInt(chatForm.dataset.receiverId)
        });

        chatInput.value = "";
    });

    // Menerima pesan
    socket.on('receive_message', data => {
        const bubble = document.createElement("p");
        bubble.className = (data.sender_id == chatForm.dataset.userId) ? "bubble-user" : "bubble-admin";
        bubble.innerHTML = `<strong>${data.sender_id == chatForm.dataset.userId ? "Anda" : "Admin"}:</strong> ${data.message} <br><small>${data.timestamp}</small>`;
        chatWindow.appendChild(bubble);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    });
}
