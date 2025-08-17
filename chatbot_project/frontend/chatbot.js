async function sendMessage() {
  const input = document.getElementById("user-input");
  const message = input.value;
  appendMessage("Вы", message);
  input.value = "";

  const res = await fetch("http://localhost:8003/ask/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: message, session_id: "default" })
  });

  const data = await res.json();
  appendMessage("Бот", data.answer);
}

function appendMessage(sender, text) {
  const box = document.getElementById("chat-box");
  const msg = document.createElement("div");
  msg.innerHTML = `<strong>${sender}:</strong> ${text}`;
  box.appendChild(msg);
  box.scrollTop = box.scrollHeight; // автопрокрутка
}

// === Загрузка файлов ===
document.getElementById("fileInput").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);
  formData.append("session_id", "default");

  try {
    const res = await fetch("http://localhost:8003/upload/", {
      method: "POST",
      body: formData
    });

    const data = await res.json();
    document.getElementById("uploadStatus").innerText =
      "Файл загружен: " + data.filename;
  } catch (err) {
    console.error("Ошибка при загрузке файла:", err);
    document.getElementById("uploadStatus").innerText =
      "Ошибка при загрузке файла!";
  }
});
