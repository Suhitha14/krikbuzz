
import { MessageCircle, Send, Users } from "lucide-react";

function FanChat() {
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
              <p>India vs Australia · T20</p>
            </div>
          </div>

          <div className="online-status">
            <span className="online-dot"></span>
            Online
          </div>
        </div>

        <div className="chat-room-info">
          <Users size={17} />
          <span>Welcome to the Krikbuzz community!</span>
        </div>

        <div className="chat-messages empty-chat">
  <MessageCircle size={35} />
  <h3>No messages yet</h3>
  <p>Start the conversation with other cricket fans!</p>
</div>

        <div className="chat-input-area">
          <input
            type="text"
            placeholder="Type your message..."
            disabled
          />

          <button disabled>
            <Send size={18} />
          </button>
        </div>

        <p className="chat-footer">
          Live messaging will be connected soon.
        </p>

      </section>
    </>
  );
}

export default FanChat;
