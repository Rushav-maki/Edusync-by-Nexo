document.addEventListener("DOMContentLoaded", function () {
    const allowedPaths = ["/dashboard", "/grade_tracker", "/syllabus", "/quiz", "/ai_tutor", "/flashcards", "/connect"];
    const currentPath = window.location.pathname.replace(/\/$/, "");
    const isAllowedPage = allowedPaths.includes(currentPath);

    if (!isAllowedPage) {
        return;
    }

    const aiButton = document.createElement("button");
    aiButton.innerHTML = "🤖";
    aiButton.id = "aiButton";
    aiButton.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 60px;
        height: 60px;
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 50%;
        font-size: 24px;
        cursor: pointer;
        transition: transform 0.3s, background 0.3s, box-shadow 0.3s;
        box-shadow: 4px 4px 12px rgba(0, 0, 0, 0.2);
        z-index: 1000;
    `;
    
    const aiChatPopup = document.createElement("div");
    aiChatPopup.id = "aiChatPopup";
    aiChatPopup.style.cssText = `
        position: fixed;
        bottom: 80px;
        right: 20px;
        width: 350px;
        height: 420px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        display: none;
        flex-direction: column;
        opacity: 0;
        transform: translateY(20px);
        transition: opacity 0.4s, transform 0.4s;
        z-index: 1000;
    `;

    const aiHeader = document.createElement("div");
    aiHeader.style.cssText = `
        background: #2563eb;
        color: white;
        padding: 14px;
        text-align: center;
        font-size: 16px;
        font-weight: bold;
        display: flex;
        justify-content: space-between;
        align-items: center;
    `;
    aiHeader.innerHTML = `EduSync AI Assistant <span id="closeChat" style="cursor:pointer; font-size: 18px;">❌</span>`;

    const aiChatBox = document.createElement("div");
    aiChatBox.id = "aiChatBox";
    aiChatBox.style.cssText = `
        flex: 1;
        padding: 12px;
        overflow-y: auto;
        background: #f9f9f9;
        font-size: 14px;
        color: #333;
        display: flex;
        flex-direction: column;
    `;
    aiChatBox.innerHTML = `<p style="text-align:center; color:#555;">Welcome to EduSync AI! Ask me anything.</p>`;
    
    const typingIndicator = document.createElement("p");
    typingIndicator.id = "typingIndicator";
    typingIndicator.style.cssText = "display: none; text-align: center; color: #777; font-style: italic;";
    typingIndicator.innerText = "EduSync AI is typing...";
    aiChatBox.appendChild(typingIndicator);
    
    const inputContainer = document.createElement("div");
    inputContainer.style.cssText = `
        display: flex;
        padding: 10px;
        border-top: 1px solid #ddd;
        background: #fff;
    `;

    const inputField = document.createElement("input");
    inputField.id = "aiInput";
    inputField.type = "text";
    inputField.placeholder = "Type your message...";
    inputField.style.cssText = `
        flex: 1;
        padding: 8px;
        border: 1px solid #ccc;
        border-radius: 6px;
        outline: none;
    `;

    const sendButton = document.createElement("button");
    sendButton.innerHTML = "📤";
    sendButton.style.cssText = `
        margin-left: 10px;
        padding: 8px 12px;
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 6px;
        cursor: pointer;
        font-size: 16px;
    `;

    sendButton.addEventListener("click", () => {
        const message = inputField.value.trim();
        if (message) {
            appendMessage(message, "user");
            inputField.value = "";
            typingIndicator.style.display = "block";
            setTimeout(() => {
                typingIndicator.style.display = "none";
                if (window.location.pathname.includes("grade_tracker.html")) {
                    if (typeof analyzeGPA === "function") {
                        appendMessage(analyzeGPA(message), "bot");
                    } else {
                        appendMessage("GPA analysis is only available on the Grade Tracker page.", "bot");
                    }
                } else {
                    fetchAIResponse(message);
                }
            }, 2000);
        }
    });

    function fetchAIResponse(message) {
        typingIndicator.style.display = "block"; // Show typing animation
    
        fetch("/api/ai_assistant", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const contentType = response.headers.get('content-type');
            if (!contentType || !contentType.includes('application/json')) {
                throw new TypeError("Oops, we haven't got JSON!");
            }
            return response.json();
        })
        .then(data => {
            typingIndicator.style.display = "none"; // Hide typing animation
            appendMessage(data.response, "bot");
        })
        .catch(error => {
            typingIndicator.style.display = "none";
            appendMessage("Error: Unable to get AI response.", "bot");
            console.error("AI Fetch Error:", error);
        });
    }
    
    function appendMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.style.cssText = `
            background: ${sender === "user" ? "#2563eb" : "#e0e0e0"};
            color: ${sender === "user" ? "white" : "black"};
            padding: 8px;
            margin: 5px 0;
            border-radius: 6px;
            text-align: ${sender === "user" ? "right" : "left"};
            width: fit-content;
            max-width: 75%;
            align-self: ${sender === "user" ? "flex-end" : "flex-start"};
        `;
        msgDiv.innerText = text;
        aiChatBox.appendChild(msgDiv);
        aiChatBox.scrollTop = aiChatBox.scrollHeight;
    }

    inputContainer.appendChild(inputField);
    inputContainer.appendChild(sendButton);
    
    aiButton.addEventListener("click", () => {
        const isHidden = aiChatPopup.style.display === "none";
        aiChatPopup.style.display = isHidden ? "flex" : "none";
        aiChatPopup.style.opacity = isHidden ? "1" : "0";
        aiChatPopup.style.transform = isHidden ? "translateY(0)" : "translateY(20px)";
    });

    document.addEventListener("click", (event) => {
        if (event.target.id === "closeChat") {
            aiChatPopup.style.display = "none";
        }
    });

    aiChatPopup.appendChild(aiHeader);
    aiChatPopup.appendChild(aiChatBox);
    aiChatPopup.appendChild(inputContainer);
    document.body.appendChild(aiButton);
    document.body.appendChild(aiChatPopup);
});