import React, { useEffect, useState } from "react";

export default function HistoryPage({ onBack, onSelect }: { onBack: () => void; onSelect: (msgs: any[]) => void }) {
  const [sessions, setSessions] = useState<any[]>([])
  const [pressedId, setPressedId] = useState<string | null>(null)

  useEffect(() => {
    try {
      const raw = localStorage.getItem("chat_sessions")
      if (raw) {
        let parsed = JSON.parse(raw)
        if (!Array.isArray(parsed)) parsed = []
        // sanitize ids: ensure numeric timestamp strings
        let changed = false
        const now = Date.now()
        parsed = parsed.map((s: any, i: number) => {
          const idStr = String(s?.id ?? "")
          const n = Number(idStr)
          if (!idStr || Number.isNaN(n) || !isFinite(n) || n <= 0) {
            changed = true
            return { ...s, id: String(now + i) }
          }
          return s
        })
        setSessions(parsed)
        if (changed) localStorage.setItem("chat_sessions", JSON.stringify(parsed))
      }
    } catch (e) {
      console.log("failed to load sessions", e)
    }
  }, [])

  function formatDate(id: string) {
    if (!id) return "Unknown date"
    // try numeric timestamp
    const n = Number(id)
    if (!Number.isNaN(n) && isFinite(n) && n > 0) {
      const d = new Date(n)
      if (!Number.isNaN(d.getTime())) return d.toLocaleString()
    }
    // try ISO parse
    const d2 = new Date(id)
    if (!Number.isNaN(d2.getTime())) return d2.toLocaleString()
    return "Unknown date"
  }

  function previewText(p: string) {
    if (!p) return "(no preview)"
    if (p.length <= 120) return p
    return p.slice(0, 117) + "..."
  }

  function removeSession(id: string) {
    const filtered = sessions.filter(s => s.id !== id)
    setSessions(filtered)
    localStorage.setItem("chat_sessions", JSON.stringify(filtered))
  }

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <h2 style={styles.title}>History</h2>
        <button
          onMouseDown={() => setPressedId('back')}
          onMouseUp={() => setPressedId(null)}
          onMouseLeave={() => setPressedId(null)}
          onTouchStart={() => setPressedId('back')}
          onTouchEnd={() => setPressedId(null)}
          onClick={onBack}
          style={{...styles.backBtn, transform: pressedId === 'back' ? 'translateY(1px) scale(0.98)' : 'none', transition: 'transform 120ms ease'}}
        >Back</button>
      </div>

      <div style={styles.list}>
        {sessions.length === 0 && <div style={styles.empty}>No saved sessions</div>}
        {sessions.map((s: any) => (
          <div key={s.id} style={styles.item}>
            <div style={styles.meta}>
              <div style={styles.ts}>{formatDate(String(s.id))}</div>
              <div style={styles.preview}>{previewText(String(s.preview || ''))}</div>
            </div>
            <div style={styles.actions}>
              <button
                onMouseDown={() => setPressedId(s.id + '-load')}
                onMouseUp={() => setPressedId(null)}
                onMouseLeave={() => setPressedId(null)}
                onTouchStart={() => setPressedId(s.id + '-load')}
                onTouchEnd={() => setPressedId(null)}
                onClick={() => onSelect(s.messages)}
                style={{...styles.loadBtn, transform: pressedId === s.id + '-load' ? 'translateY(1px) scale(0.98)' : 'none', transition: 'transform 120ms ease'}}
              >Load</button>
              <button
                onMouseDown={() => setPressedId(s.id + '-del')}
                onMouseUp={() => setPressedId(null)}
                onMouseLeave={() => setPressedId(null)}
                onTouchStart={() => setPressedId(s.id + '-del')}
                onTouchEnd={() => setPressedId(null)}
                onClick={() => removeSession(s.id)}
                style={{...styles.delBtn, transform: pressedId === s.id + '-del' ? 'translateY(1px) scale(0.98)' : 'none', transition: 'transform 120ms ease'}}
              >Delete</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

const styles:any = {
  page: { padding: 20, height: "100vh", background: "#020617", color: "white", fontFamily: "sans-serif" },
  header: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 },
  title: { color: "#a78bfa", margin: 0 },
  backBtn: { background: "#1f2937", color: "white", border: "none", padding: "8px 12px", borderRadius: 8 },
  list: { display: "flex", flexDirection: "column", gap: 12 },
  empty: { opacity: 0.8 },
  item: { display: "flex", justifyContent: "space-between", alignItems: "center", padding: 12, background: "rgba(255,255,255,0.03)", borderRadius: 8 },
  meta: { maxWidth: "70%" },
  ts: { fontSize: 12, opacity: 0.8 },
  preview: { marginTop: 6 },
  actions: { display: "flex", gap: 8 },
  loadBtn: { background: "#7c3aed", color: "white", border: "none", padding: "6px 10px", borderRadius: 8 },
  delBtn: { background: "transparent", color: "#ff7b7b", border: "1px solid rgba(255,255,255,0.06)", padding: "6px 10px", borderRadius: 8 }
}
