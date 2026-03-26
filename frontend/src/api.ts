import axios from "axios"

export async function sendMessage(message: string) {
  const res = await axios.post(
    "http://127.0.0.1:8000/api/chat/",
    { message: message }
  )

  return res.data.answer
}