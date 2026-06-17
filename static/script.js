async function sendMessage() {

    const input = document.getElementById("message");
    const message = input.value.trim();

    if (!message) return;

    const chatContainer = document.getElementById("chat-container");

    // User Message

    const userDiv = document.createElement("div");
    userDiv.className = "user-message";
    userDiv.innerHTML = `<strong>You:</strong> ${message}`;

    chatContainer.appendChild(userDiv);

    input.value = "";

    // Typing Indicator

    const typingDiv = document.createElement("div");
    typingDiv.className = "ai-message";
    typingDiv.id = "typing";
    typingDiv.innerHTML = "<strong>AI:</strong> Typing...";

    chatContainer.appendChild(typingDiv);

    chatContainer.scrollTop = chatContainer.scrollHeight;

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

        document.getElementById("typing").remove();

        const aiDiv = document.createElement("div");
        aiDiv.className = "ai-message";
        aiDiv.innerHTML = `<strong>AI:</strong> ${data.response}`;

        chatContainer.appendChild(aiDiv);

        chatContainer.scrollTop = chatContainer.scrollHeight;

    } catch (error) {

        document.getElementById("typing").remove();

        const errorDiv = document.createElement("div");
        errorDiv.className = "ai-message";
        errorDiv.innerHTML = "<strong>AI:</strong> Error connecting to server.";

        chatContainer.appendChild(errorDiv);
    }
}

document
    .getElementById("message")
    .addEventListener("keypress", function(event){

        if(event.key === "Enter"){
            sendMessage();
        }

});