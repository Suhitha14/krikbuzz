
import { useEffect, useState, useRef } from "react";
import { MessageCircle, Send } from "lucide-react";
import API from "../services/api";

function FanChat() {
  const [match, setMatch] = useState(null);
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  const [connected, setConnected] = useState(false);
  const [currentUserId, setCurrentUserId] = useState(null);
  const [focusInput, setFocusInput] = useState(false);

  const messagesEndRef = useRef(null);
  const messageInputRef = useRef(null);

  // Automatically scroll to the latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages]);

  // Automatically focus the input after sending
  useEffect(() => {
    if (focusInput && !sending) {
      messageInputRef.current?.focus();
      setFocusInput(false);
    }
  }, [focusInput, sending]);

  // Automatically clear errors after 10 seconds
  useEffect(() => {
    if (!error) return;

    const timer = setTimeout(() => {
      setError("");
    }, 10000);

    return () => clearTimeout(timer);
  }, [error]);

  // Connect to match chat
  useEffect(() => {
    let socket;
    let cancelled = false;

    const connectChat = async () => {
      try {
        const userResponse = await API.get("/auth/me");

        if (cancelled) return;

        setCurrentUserId(userResponse.data.id);

        const response = await API.get("/matches/");
        const matches = response.data;

        if (!matches.length) return;

        const selectedMatch =
          matches.find(
            (item) => item.status?.toLowerCase() === "live"
          ) || matches[0];

        if (cancelled) return;

        setMatch(selectedMatch);

        const chatResponse = await API.get(
          `/matches/${selectedMatch.id}/chat`
        );

        if (cancelled) return;

        setMessages(chatResponse.data);

        const wsBaseURL = API.defaults.baseURL.replace(
          /^http/,
          "ws"
        );

        socket = new WebSocket(
          `${wsBaseURL}/ws?matchId=${selectedMatch.id}&since=0`
        );

        socket.onopen = () => {
          setConnected(true);
          console.log("Chat WebSocket connected");
        };

        socket.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);

            if (data.type === "chat") {
              setMessages((previous) => {
                if (previous.some((item) => item.id === data.id)) {
                  return previous;
                }

                return [...previous, data];
              });
            }
          } catch (err) {
            console.error("Chat message error:", err);
          }
        };

        socket.onclose = () => {
          setConnected(false);
          console.log("Chat WebSocket disconnected");
        };

        socket.onerror = (err) => {
          console.error("Chat WebSocket error:", err);
          setConnected(false);
        };
      } catch (err) {
        console.error("Chat loading error:", err);
        setError("Unable to load chat messages.");
      }
    };

    connectChat();

    return () => {
      cancelled = true;

      if (socket) {
        socket.close();
      }
    };
  }, []);

  // Send chat message
  const handleSend = async (e) => {
    e.preventDefault();

    if (!message.trim() || !match || sending) return;

    setSending(true);
    setError("");

    try {
      const response = await API.post(
        `/matches/${match.id}/chat`,
        {
          message: message.trim()
        }
      );

      setMessages((previous) => {
        if (previous.some((item) => item.id === response.data.id)) {
          return previous;
        }

        return [...previous, response.data];
      });

      setMessage("");
    } catch (err) {
      setError(
        typeof err.response?.data?.detail === "string"
          ? err.response.data.detail
          : "Unable to send message."
      );
    } finally {
      setSending(false);
      setFocusInput(true);
    }
  };

  return (
    <>
      <header className="topbar">
        <div>
          <h2>Fan Chat</h2>
          <p>Connect with other cricket fans.</p>
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">CRICKET COMMUNITY</p>
          <h1>Every fan has a voice.</h1>
          <p>Share your thoughts while enjoying the match.</p>
        </div>
      </section>

      <section className="chat-container">
        <div className="chat-header">
          <div className="chat-title">
            <div className="chat-icon">
              <MessageCircle size={23} />
            </div>

            <div>
              <h2>Match Discussion</h2>
              <p>
                {match
                  ? `Match #${match.id}`
                  : "Loading match..."}
              </p>
            </div>
          </div>

          <div className="online-status">
            <span
              className="online-dot"
              style={{
                background: connected ? "#22c55e" : "#f59e0b"
              }}
            ></span>
            {connected ? "Online" : "Connecting..."}
          </div>
        </div>

        <div className="chat-messages">
          {messages.length === 0 ? (
            <div className="empty-chat">
              <MessageCircle size={35} />
              <h3>No messages yet</h3>
              <p>Start the conversation with other cricket fans!</p>
            </div>
          ) : (
            messages.map((item) => {
              const isOwnMessage =
                Number(item.user_id) === Number(currentUserId);

              return (
                <div
                  className={`message-row ${
                    isOwnMessage
                      ? "own-message-row"
                      : "other-message-row"
                  }`}
                  key={item.id}
                >
                  <strong className="message-sender">
                    {isOwnMessage ? "You" : item.username}
                  </strong>

                  <div
                    className={`delivery-item ${
                      isOwnMessage
                        ? "own-message"
                        : "other-message"
                    }`}
                  >
                    <p>{item.message}</p>

                    <small>
                      {item.created_at
                        ? new Date(item.created_at).toLocaleTimeString([], {
                            hour: "2-digit",
                            minute: "2-digit"
                          })
                        : ""}
                    </small>
                  </div>
                </div>
              );
            })
          )}

          <div ref={messagesEndRef} />
        </div>

        <form className="chat-input-area" onSubmit={handleSend}>
          <input
            ref={messageInputRef}
            type="text"
            placeholder="Type your message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            maxLength={500}
            disabled={!match || sending}
          />

          <button
            type="submit"
            disabled={!message.trim() || !match || sending}
          >
            <Send size={18} />
          </button>
        </form>

        {error && (
          <p className="prediction-message error-message">
            {error}
          </p>
        )}

        <p className="chat-footer">
          {connected
            ? "You are connected to live match discussion."
            : "Connecting to live chat..."}
        </p>
      </section>
    </>
  );
}

export default FanChat;
