import { useState } from 'react'
import GameSetup from './components/GameSetup.jsx'
import GameView from './components/GameView.jsx'

export default function App() {
  const [gameState, setGameState] = useState(null)

  function handleGameStart(game, whitePlayer, blackPlayer) {
    setGameState({ game, whitePlayer, blackPlayer })
  }

  function handleNewGame() {
    setGameState(null)
  }

  if (!gameState) {
    return (
      <div
        style={{
          minHeight: '100vh',
          background: '#2d2d2d',
          color: '#eee',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            background: '#fff',
            color: '#333',
            borderRadius: 8,
            padding: 40,
            boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
          }}
        >
          <GameSetup onGameStart={handleGameStart} />
        </div>
      </div>
    )
  }

  return (
    <GameView
      game={gameState.game}
      whitePlayer={gameState.whitePlayer}
      blackPlayer={gameState.blackPlayer}
      onNewGame={handleNewGame}
    />
  )
}
