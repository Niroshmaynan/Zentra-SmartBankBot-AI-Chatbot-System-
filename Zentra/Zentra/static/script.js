function sendMessage() {
  const userInput = document.getElementById("userInput");
  const message = userInput.value.trim();
  if (message === "") return;

  appendMessage("user", message); // append user message first
  userInput.value = "";
  userInput.focus();

  fetch("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: message })
  })
    .then(response => response.json())
    .then(data => {
      appendMessage("bot", data.answer); // Correct: use 'answer' from Flask
    })
    .catch(error => {
      console.error('Error:', error);
      appendMessage("bot", "⚠️ Oops! Something went wrong.");
    });
}

function appendMessage(sender, text) {
  const chatContent = document.getElementById("chatContent");
  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${sender}`; // Set correct class (bot/user)
  messageDiv.innerText = text;
  chatContent.appendChild(messageDiv);
  chatContent.scrollTop = chatContent.scrollHeight; // Auto-scroll to bottom
}

function refreshChat() {
  const chatContent = document.getElementById("chatContent");
  chatContent.innerHTML = '<div class="message bot">Welcome! I\'m Zentra, your SmartBankBot. How can I assist you today?</div>';
  document.getElementById("userInput").focus(); // Keep typing focus
}

// Allow suggestion button clicks
document.querySelectorAll(".suggestion").forEach(button => {
  button.addEventListener("click", () => {
    document.getElementById("userInput").value = button.innerText;
    sendMessage();
  });
});

// Focus input field automatically
window.onload = () => {
  document.getElementById("userInput").focus();
};

// Send when user presses Enter key
document.getElementById("userInput").addEventListener("keydown", function (e) {
  if (e.key === "Enter") {
    sendMessage();
  }
});
