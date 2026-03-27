import React, { useState } from "react";
import ChatPage from "./ChatPage";
import LoginPage from "./LoginPage";
import HistoryPage from "./HistoryPage";

function App() {
  const [authed, setAuthed] = useState<boolean>(
    () => sessionStorage.getItem("ml_auth") === "true"
  );
  const [view, setView] = useState<"chat" | "history">("chat")
  const [selectedMessages, setSelectedMessages] = useState<any[] | null>(null)

  return (
    <div>
      {authed ? (
        view === "chat" ? (
          <ChatPage
            onLogout={() => {
              sessionStorage.removeItem("ml_auth");
              setAuthed(false);
            }}
            onShowHistory={() => setView("history")}
            initialMessages={selectedMessages || undefined}
          />
        ) : (
          <HistoryPage
            onBack={() => setView("chat")}
            onSelect={(msgs: any[]) => {
              setSelectedMessages(msgs)
              setView("chat")
            }}
          />
        )
      ) : (
        <LoginPage onLogin={() => {
          sessionStorage.setItem("ml_auth", "true");
          setAuthed(true);
        }} />
      )}
    </div>
  );
}

export default App;