import React, { useState } from "react";
import ChatPage from "./ChatPage";
import LoginPage from "./LoginPage";
import HistoryPage from "./HistoryPage";

const App: React.FC = () => {
  const [authed, setAuthed] = useState<boolean>(() => {
    try {
      return sessionStorage.getItem("ml_auth") === "true"
    } catch (e) {
      return false
    }
  });

  const [view, setView] = useState<"chat" | "history">("chat");
  const [selectedMessages, setSelectedMessages] = useState<any[] | undefined>(undefined);

  return (
    <div>
      {authed ? (
        view === "chat" ? (
          <ChatPage
            onLogout={() => {
              try { sessionStorage.removeItem("ml_auth"); } catch(e) {}
              setAuthed(false);
            }}
            onShowHistory={() => setView("history")}
            initialMessages={selectedMessages}
            onNew={() => { setSelectedMessages(undefined); setView("chat") }}
          />
        ) : (
          <HistoryPage
            onBack={() => setView("chat")}
            onSelect={(msgs: any[]) => {
              setSelectedMessages(msgs);
              setView("chat");
            }}
          />
        )
      ) : (
        <LoginPage onLogin={() => {
          try { sessionStorage.setItem("ml_auth", "true"); } catch(e) {}
          setAuthed(true);
        }} />
      )}
    </div>
  );
}

export default App;