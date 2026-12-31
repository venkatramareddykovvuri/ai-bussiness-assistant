async function sendDashboardMessage() {

    const input = document.getElementById("dashboardMessage");
    const chatWindow = document.getElementById("chatWindow");
    const sendButton = document.getElementById("sendDashboardMessage");

    const message = input.value.trim();

    if (!message) return;

    // Display user message
    const userMessage = document.createElement("div");
    userMessage.className = "user-message";
    userMessage.textContent = message;

    chatWindow.appendChild(userMessage);

    input.value = "";
    sendButton.disabled = true;

    // Show typing indicator
    const loading = document.createElement("div");
    loading.className = "ai-message";
    loading.textContent = "AI is thinking...";
    chatWindow.appendChild(loading);

    chatWindow.scrollTop = chatWindow.scrollHeight;

    try {

        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        loading.remove();

        const aiMessage = document.createElement("div");
        aiMessage.className = "ai-message";

        aiMessage.textContent = data.reply || data.error || "No response received.";

        chatWindow.appendChild(aiMessage);

    } catch (error) {

        loading.textContent = "Connection error. Please try again.";
        console.error(error);

    } finally {

        sendButton.disabled = false;
        input.focus();
        chatWindow.scrollTop = chatWindow.scrollHeight;

    }
}

// Send message using Enter key
document.getElementById("dashboardMessage").addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendDashboardMessage();
    }

});