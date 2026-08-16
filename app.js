// ============================================
// INTELLIPERFORM AI CHATBOT
// ============================================


function handleEnter(event) {

    if (event.key === "Enter") {

        sendMessage();

    }

}


// ============================================
// QUICK QUESTION
// ============================================

function askQuestion(question) {

    const input =
        document.getElementById("chatInput");

    input.value = question;

    sendMessage();

}


// ============================================
// ADD MESSAGE
// ============================================

function addMessage(message, sender) {

    const container =
        document.getElementById("chatMessages");

    const wrapper =
        document.createElement("div");

    wrapper.className =
        "message " + sender;

    const content =
        document.createElement("div");

    content.className =
        "message-content";

    content.innerHTML =
        message.replace(/\n/g, "<br>");

    wrapper.appendChild(content);

    container.appendChild(wrapper);

    container.scrollTop =
        container.scrollHeight;

}


// ============================================
// SEND MESSAGE
// ============================================

async function sendMessage() {

    const input =
        document.getElementById("chatInput");

    const message =
        input.value.trim();


    if (!message) {

        return;

    }


    // Display user message

    addMessage(
        message,
        "user"
    );


    input.value = "";


    // Loading message

    addMessage(
        "🤔 Thinking...",
        "bot"
    );


    try {

        const response =
            await fetch("/api/chat", {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    message: message
                })

            });


        const data =
            await response.json();


        // Remove loading message

        const messages =
            document.querySelectorAll(
                "#chatMessages .message"
            );

        if (messages.length > 0) {

            messages[
                messages.length - 1
            ].remove();

        }


        if (data.response) {

            addMessage(
                data.response,
                "bot"
            );

        } else if (data.error) {

            addMessage(
                "⚠️ " + data.error,
                "bot"
            );

        } else {

            addMessage(
                "Sorry, I couldn't process your request.",
                "bot"
            );

        }


    } catch (error) {

        console.error(error);


        const messages =
            document.querySelectorAll(
                "#chatMessages .message"
            );


        if (messages.length > 0) {

            messages[
                messages.length - 1
            ].remove();

        }


        addMessage(
            "⚠️ Unable to connect to the AI service. Please try again.",
            "bot"
        );

    }

}