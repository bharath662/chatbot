import React, { useState } from "react";

export default function LoginPage({ onLogin }: { onLogin: () => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [pressed, setPressed] = useState<boolean>(false)

  function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    // Static credential check
    if (username === "rgukt" && password === "rgukt123") {
      onLogin();
    } else {
      setError("Invalid credentials");
    }
  }

  return (
    <div style={styles.container}>
      <form onSubmit={submit} style={styles.card}>
        <h2 style={styles.title}><center>Welcome <div></div> please sign in</center></h2>

        <label style={styles.label}>Username</label>
        <input
          style={styles.input}
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Username"
          autoFocus
        />

        <label style={styles.label}>Password</label>
        <input
          style={styles.input}
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password"
        />

        {error && <div style={styles.error}>{error}</div>}

        <button
          style={{...styles.button, transform: pressed ? 'translateY(1px) scale(0.99)' : 'none', transition: 'transform 120ms ease'}}
          type="submit"
          onMouseDown={() => setPressed(true)}
          onMouseUp={() => setPressed(false)}
          onMouseLeave={() => setPressed(false)}
          onTouchStart={() => setPressed(true)}
          onTouchEnd={() => setPressed(false)}
        >Sign in</button>
      </form>
    </div>
  );
}

const styles: any = {
  container: {
    height: "100vh",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    background: "linear-gradient(180deg,#0f172a,#020617)",
    fontFamily: "sans-serif",
    color: "white",
  },
  card: {
    width: 360,
    padding: 24,
    borderRadius: 12,
    background: "rgba(255,255,255,0.03)",
    boxShadow: "0 6px 20px rgba(2,6,23,0.6)",
    display: "flex",
    flexDirection: "column",
    gap: 10,
  },
  title: { margin: 0, color: "#a78bfa" },
  label: { fontSize: 12, opacity: 0.9 },
  input: {
    padding: 10,
    borderRadius: 8,
    border: "none",
    background: "rgba(255,255,255,0.04)",
    color: "white",
  },
  button: {
    marginTop: 6,
    padding: 10,
    borderRadius: 8,
    border: "none",
    background: "#7c3aed",
    color: "white",
    cursor: "pointer",
  },
  error: {
    color: "#ff7b7b",
    fontSize: 13,
  },
};
