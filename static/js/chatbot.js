document.addEventListener("DOMContentLoaded", () => {
    const widget = document.querySelector("[data-chat-widget]");
    if (!widget) {
        return;
    }

    const panel = widget.querySelector("[data-chat-panel]");
    const form = widget.querySelector("[data-chat-form]");
    const input = widget.querySelector("[data-chat-input]");
    const messages = widget.querySelector("[data-chat-messages]");
    const openButtons = document.querySelectorAll("[data-chat-open], [data-chat-toggle]");
    const closeButton = widget.querySelector("[data-chat-close]");

    const openChat = () => {
        widget.classList.add("is-open");
        panel.setAttribute("aria-hidden", "false");
        input.focus();
    };

    const closeChat = () => {
        widget.classList.remove("is-open");
        panel.setAttribute("aria-hidden", "true");
    };

    const addMessage = (text, type) => {
        const message = document.createElement("div");
        message.className = `chat-message ${type}-message`;
        message.textContent = text;
        messages.appendChild(message);
        messages.scrollTop = messages.scrollHeight;
        return message;
    };

    openButtons.forEach((button) => button.addEventListener("click", openChat));
    closeButton.addEventListener("click", closeChat);

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const text = input.value.trim();
        if (!text) {
            return;
        }

        addMessage(text, "user");
        input.value = "";
        const loading = addMessage("Думаю над рекомендацией...", "bot");

        try {
            const response = await fetch("/api/chatbot", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ message: text }),
            });
            const data = await response.json();
            loading.textContent = data.answer || "Не удалось получить ответ.";
        } catch (error) {
            loading.textContent = "Сейчас чат недоступен. Попробуйте еще раз чуть позже.";
        }
    });
});

