import { useState } from 'react'
import { api } from '../api/chess.js'

export default function GameSetup({ onGameStart }) {
  const [whiteName, setWhiteName] = useState('')
  const [blackName, setBlackName] = useState('')
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function handleStart(e) {
    e.preventDefault()
    if (!whiteName.trim() || !blackName.trim()) return
    setLoading(true)
    setError(null)
    try {
      const white = await api.createPlayer(whiteName.trim())
      const black = await api.createPlayer(blackName.trim())
      const game = await api.createGame(white.player_id, black.player_id)
      onGameStart(game, white, black)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 20,
        padding: 40,
      }}
    >
      <h1 style={{ margin: 0 }}>Chess</h1>
      <form
        onSubmit={handleStart}
        style={{ display: 'flex', flexDirection: 'column', gap: 16, width: 260 }}
      >
        <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <span style={{ fontSize: 13, color: '#666' }}>White player</span>
          <input
            value={whiteName}
            onChange={(e) => setWhiteName(e.target.value)}
            placeholder="Username"
            maxLength={32}
            style={inputStyle}
          />
        </label>
        <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <span style={{ fontSize: 13, color: '#666' }}>Black player</span>
          <input
            value={blackName}
            onChange={(e) => setBlackName(e.target.value)}
            placeholder="Username"
            maxLength={32}
            style={inputStyle}
          />
        </label>
        {error && <p style={{ color: '#c00', margin: 0, fontSize: 13 }}>{error}</p>}
        <button
          type="submit"
          disabled={loading || !whiteName.trim() || !blackName.trim()}
          style={buttonStyle}
        >
          {loading ? 'Starting…' : 'Start Game'}
        </button>
      </form>
    </div>
  )
}

const inputStyle = {
  padding: '8px 10px',
  fontSize: 15,
  border: '1px solid #ccc',
  borderRadius: 4,
  outline: 'none',
}

const buttonStyle = {
  padding: '10px 0',
  fontSize: 15,
  background: '#4a7c59',
  color: '#fff',
  border: 'none',
  borderRadius: 4,
  cursor: 'pointer',
}
