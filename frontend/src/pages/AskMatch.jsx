
import { Bot, Send, Sparkles } from "lucide-react";

function AskMatch() {
  return (
    <>
      <header className="topbar">
        <div>
          <h2>Ask the Match</h2>
          <p>Your AI-powered cricket assistant.</p>
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">AI MATCH ASSISTANT</p>
          <h1>Ask anything about the match.</h1>
          <p>Get match insights and answers using AI.</p>
        </div>
      </section>

      <section className="stat-card">
        <div>
          <Sparkles size={28} />
          <h2>Krikbuzz AI Assistant</h2>
          <p className="ask-match-description">Ask questions about scores, players and match statistics.</p>
        </div>

        <div className="chat-messages">
          <p><Bot size={18} /> Hello! I'm your cricket assistant.</p>
          <p>Try asking: Who is the top scorer?</p>
        </div>

        <div className="ask-match-input">
          <input
            type="text"
            placeholder="Ask anything about this match..."
            disabled
          />
          <button type="button" disabled>
            <Send size={18} />
            <span>Send</span>
          </button>
        </div>

        <small>AI responses will be connected soon.</small>
      </section>
    </>
  );
}

export default AskMatch;
