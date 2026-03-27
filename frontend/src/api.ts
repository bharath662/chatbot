import axios from "axios"

export async function sendMessage(message: string) {
  const res = await axios.post(
    "http://127.0.0.1:8000/api/chat/",
    { message: message }
  )

  return res.data.answer
}

export async function loadHistory() {
  const res = await axios.get("http://127.0.0.1:8000/api/history/")
  return res.data.messages || []
}

export async function saveHistory(messages: any[]) {
  const res = await axios.post("http://127.0.0.1:8000/api/history/", { messages })
  return res.data
}