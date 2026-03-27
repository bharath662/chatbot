import React, { useState } from "react";
import ChatPage from "./ChatPage";
import LoginPage from "./LoginPage";

function App() {
  const [authed, setAuthed] = useState<boolean>(
    () => sessionStorage.getItem("ml_auth") === "true"
  );

  return (
    <div>
      {authed ? (
        <ChatPage onLogout={() => {
          sessionStorage.removeItem("ml_auth");
          setAuthed(false);
        }} />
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