import React, { useState, useRef, useEffect } from "react"
import { sendMessage, loadHistory, saveHistory } from "./api"

export default function ChatPage({ onLogout, onShowHistory, initialMessages, onNew }: { onLogout?: () => void, onShowHistory?: () => void, initialMessages?: any[], onNew?: () => void }){
  const [messages,setMessages] = useState<any[]>(initialMessages || [])
  const [input,setInput] = useState("")
  const [lastAnswer,setLastAnswer] = useState("")
  const [pressed, setPressed] = useState<string | null>(null)

  // Load saved chat from sessionStorage on mount
  useEffect(() => {
    try {
      const raw = sessionStorage.getItem("chat_messages")
      if (raw) {
        const parsed = JSON.parse(raw)
        if (Array.isArray(parsed)) setMessages(parsed)
      }
    } catch (e) {
      console.log("Failed to load saved chat", e)
    }

    // also attempt to load server-side saved history and merge
    ;(async () => {
      try {
        const server = await loadHistory()
        if (Array.isArray(server) && server.length > 0) {
          setMessages((prev) => {
            if (server.length >= prev.length) return server
            return prev
          })
        }
      } catch (e) {
        console.log("Failed to load server history", e)
      }
    })()
  }, [])

  // Persist chat to sessionStorage whenever messages change
  useEffect(() => {
    try {
      sessionStorage.setItem("chat_messages", JSON.stringify(messages))
    } catch (e) {
      console.log("Failed to save chat", e)
    }
    // also save to server (best-effort)
    ;(async () => {
      try {
        await saveHistory(messages)
      } catch (e) {
        // non-fatal
      }
    })()
  }, [messages])

  // Speech recognition (mic)
  const recognitionRef = useRef<any>(null)

  function startVoice(){
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
    if(!SpeechRecognition){
      alert("Speech recognition not supported in this browser")
      return
    }

    if(!recognitionRef.current){
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.lang = "en-US";
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.maxAlternatives = 5;
      recognitionRef.current.onresult = (event: any) => {
        const result = event.results[event.results.length - 1];
        const transcript = result[0].transcript;
        setInput(transcript);
      };
      recognitionRef.current.onerror = (event:any)=>{
        console.log("Mic error:",event.error)
      }
    }
    recognitionRef.current.start()
  }

  // Text to speech (speaker)
  function speak(){
    if(!lastAnswer) return
    window.speechSynthesis.cancel()
    const speech = new SpeechSynthesisUtterance(lastAnswer)
    speech.lang = "en-US"
    speech.onend = ()=>{ console.log("Speech finished") }
    window.speechSynthesis.speak(speech)
  }

  async function send(){
    if(!input) return
    setMessages([...messages,{role:"user",text:input}])
    const ans = await sendMessage(input)
    setMessages(m=>[...m,{role:"bot",text:ans}])
    setLastAnswer(ans)
    setInput("")
  }

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <h2 style={styles.title}>AI FAQ Assistant</h2>
        <div>
          <button
            onMouseDown={() => setPressed('history')}
            onMouseUp={() => setPressed(null)}
            onMouseLeave={() => setPressed(null)}
            onTouchStart={() => setPressed('history')}
            onTouchEnd={() => setPressed(null)}
            onClick={() => onShowHistory && onShowHistory()}
            style={{...styles.logoutBtn, marginRight:8, transform: pressed==='history' ? 'translateY(1px) scale(0.98)' : 'none'}}
          >History</button>
          <button
            onMouseDown={() => setPressed('new')}
            onMouseUp={() => setPressed(null)}
            onMouseLeave={() => setPressed(null)}
            onTouchStart={() => setPressed('new')}
            onTouchEnd={() => setPressed(null)}
            onClick={() => {
              try { sessionStorage.removeItem("chat_messages") } catch (e) {}
              setMessages([])
              if (onNew) onNew()
            }}
            style={{...styles.logoutBtn, marginRight:8, transform: pressed==='new' ? 'translateY(1px) scale(0.98)' : 'none'}}
          >New</button>
          <button
            onMouseDown={() => setPressed('save')}
            onMouseUp={() => setPressed(null)}
            onMouseLeave={() => setPressed(null)}
            onTouchStart={() => setPressed('save')}
            onTouchEnd={() => setPressed(null)}
            onClick={() => {
            try {
              const sessionsRaw = localStorage.getItem("chat_sessions")
              let sessions = sessionsRaw ? JSON.parse(sessionsRaw) : []
              if (!Array.isArray(sessions)) sessions = []
              // sanitize existing sessions' ids
              const now = Date.now()
              sessions = sessions.map((s: any, i: number) => {
                const idStr = String(s?.id ?? "")
                const n = Number(idStr)
                if (!idStr || Number.isNaN(n) || !isFinite(n) || n <= 0) {
                  return { ...s, id: String(now + i + 1) }
                }
                return s
              })

              const id = String(Date.now())
              const preview = (messages.length>0 && (messages.slice(-1)[0]?.text || messages[0]?.text)) || "Empty chat"
              sessions.unshift({ id, preview, messages })
              localStorage.setItem("chat_sessions", JSON.stringify(sessions))
            } catch (e) { console.log(e) }
          }} style={{...styles.logoutBtn, marginRight:8, transform: pressed==='save' ? 'translateY(1px) scale(0.98)' : 'none'}}>Save</button>
          <button
            onMouseDown={() => setPressed('logout')}
            onMouseUp={() => setPressed(null)}
            onMouseLeave={() => setPressed(null)}
            onTouchStart={() => setPressed('logout')}
            onTouchEnd={() => setPressed(null)}
            onClick={() => {
              sessionStorage.removeItem("ml_auth");
              sessionStorage.removeItem("chat_messages");
              setMessages([])
              if(onLogout) onLogout();
            }}
            style={{...styles.logoutBtn, transform: pressed==='logout' ? 'translateY(1px) scale(0.98)' : 'none'}}
          >Logout</button>
        </div>
      </div>

      <div style={styles.chatBox}>
        {messages.map((m,i)=>(
          <div key={i} style={m.role==="user"?styles.user:styles.bot}>{m.text}</div>
        ))}
      </div>

      <div style={styles.inputArea}>
        <button onClick={startVoice} style={styles.iconBtn}>🎤</button>
        <button onClick={speak} style={styles.iconBtn}>🔊</button>
        <input style={styles.input} value={input} onChange={e=>setInput(e.target.value)} placeholder="Ask a question..." />
        <button onClick={send} style={styles.sendBtn}>Send</button>
      </div>
    </div>
  )
}

const styles:any = {
  page:{ background:"#020617", height:"100vh", padding:20, color:"white", fontFamily:"sans-serif" },
  title:{ color:"#a78bfa" },
  header:{ display:"flex", alignItems:"center", justifyContent:"space-between", marginBottom:10 },
  logoutBtn:{ background:"transparent", border:"1px solid rgba(255,255,255,0.08)", color:"white", padding:"6px 10px", borderRadius:8, cursor:"pointer", transition: "transform 120ms ease" },
  chatBox:{ height:400, overflowY:"auto", padding:10, border:"1px solid #1e293b", borderRadius:10, marginBottom:20 },
  user:{ background:"#7c3aed", padding:10, margin:10, borderRadius:10, width:"fit-content", marginLeft:"auto" },
  bot:{ background:"#1e293b", padding:10, margin:10, borderRadius:10, width:"fit-content" },
  inputArea:{ display:"flex", gap:10 },
  input:{ flex:1, padding:10, borderRadius:8, border:"none" },
  sendBtn:{ background:"#7c3aed", color:"white", border:"none", padding:"10px 20px", borderRadius:8 },
  iconBtn:{ background:"#1e293b", border:"none", color:"white", padding:10, borderRadius:8 }
}