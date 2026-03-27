import React, { useState, useRef, useEffect } from "react"
import { sendMessage, loadHistory, saveHistory } from "./api"

export default function ChatPage({ onLogout }: { onLogout?: () => void }){

const [messages,setMessages] = useState<any[]>([])
const [input,setInput] = useState("")
const [lastAnswer,setLastAnswer] = useState("")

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
  (async () => {
    try {
      const server = await loadHistory()
      if (Array.isArray(server) && server.length > 0) {
        setMessages((prev) => {
          // prefer server history if it's longer; otherwise keep prev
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
  (async () => {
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

const SpeechRecognition =
(window as any).SpeechRecognition ||
(window as any).webkitSpeechRecognition

if(!SpeechRecognition){
alert("Speech recognition not supported in this browser")
return
}

if(!recognitionRef.current){

recognitionRef.current = new SpeechRecognition();

recognitionRef.current.lang = "en-US";     // language
recognitionRef.current.continuous = false; // stop after one sentence
recognitionRef.current.interimResults = true; // show partial results
recognitionRef.current.maxAlternatives = 5;   // try multiple guesses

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

// stop previous speech
window.speechSynthesis.cancel()

const speech = new SpeechSynthesisUtterance(lastAnswer)

speech.lang = "en-US"

speech.onend = ()=>{
console.log("Speech finished")
}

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

return(

<div style={styles.page}>

<div style={styles.header}>
  <h2 style={styles.title}>AI FAQ Assistant</h2>
  <div>
    <button onClick={() => {
      sessionStorage.removeItem("ml_auth");
      sessionStorage.removeItem("chat_messages");
      setMessages([])
      if(onLogout) onLogout();
    }} style={styles.logoutBtn}>Logout</button>
  </div>
</div>

<div style={styles.chatBox}>

{messages.map((m,i)=>(
<div key={i} style={m.role==="user"?styles.user:styles.bot}>
{m.text}
</div>
))}

</div>

<div style={styles.inputArea}>

<button onClick={startVoice} style={styles.iconBtn}>🎤</button>

<button onClick={speak} style={styles.iconBtn}>🔊</button>

<input
style={styles.input}
value={input}
onChange={e=>setInput(e.target.value)}
placeholder="Ask a question..."
/>

<button onClick={send} style={styles.sendBtn}>Send</button>

</div>

</div>

)

}

const styles:any = {

page:{
background:"#020617",
height:"100vh",
padding:20,
color:"white",
fontFamily:"sans-serif"
},

title:{
color:"#a78bfa"
},

header:{
display:"flex",
alignItems:"center",
justifyContent:"space-between",
marginBottom:10
},

logoutBtn:{
background:"transparent",
border:"1px solid rgba(255,255,255,0.08)",
color:"white",
padding:"6px 10px",
borderRadius:8,
cursor:"pointer"
},

chatBox:{
height:400,
overflowY:"auto",
padding:10,
border:"1px solid #1e293b",
borderRadius:10,
marginBottom:20
},

user:{
background:"#7c3aed",
padding:10,
margin:10,
borderRadius:10,
width:"fit-content",
marginLeft:"auto"
},

bot:{
background:"#1e293b",
padding:10,
margin:10,
borderRadius:10,
width:"fit-content"
},

inputArea:{
display:"flex",
gap:10
},

input:{
flex:1,
padding:10,
borderRadius:8,
border:"none"
},

sendBtn:{
background:"#7c3aed",
color:"white",
border:"none",
padding:"10px 20px",
borderRadius:8
},

iconBtn:{
background:"#1e293b",
border:"none",
color:"white",
padding:10,
borderRadius:8
}

}