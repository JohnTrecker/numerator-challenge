import { useState, useEffect, useCallback } from 'react'
import Board from './Board.jsx'
import MoveHistory from './MoveHistory.jsx'
import PromotionDialog from './PromotionDialog.jsx'
import { api } from '../api/chess.js'

const STATUS_LABELS = {
  active: null,
  check: 'Check!',
  checkmate: 'Checkmate',
  stalemate: 'Stalemate — draw',
  draw: 'Draw',
  resigned: 'Game resigned',
}

const TERMINAL_STATUSES = new Set(['checkmate', 'stalemate', 'draw', 'resigned'])

export default function GameView({ game: initialGame, whitePlayer, blackPlayer, onNewGame }) {
  const [game, setGame] = useState(initialGame)
  const [selectedSquare, setSelectedSquare] = useState(null)
  const [legalMoves, setLegalMoves] = useState([])  // list of LegalMove objects
  const [error, setError] = useState(null)
  const [flipped, setFlipped] = useState(false)
  const [pendingPromotion, setPendingPromotion] = useState(null)  // { fromSq, toSq }

  const squares = game.board.squares
  const isTerminal = TERMINAL_STATUSES.has(game.status)

  const currentPlayerId = game.current_turn === 'white'
    ? whitePlayer.player_id
    : blackPlayer.player_id

  const currentPlayerName = game.current_turn === 'white'
    ? whitePlayer.username
    : blackPlayer.username

  async function selectSquare(sq) {
    if (isTerminal) return
    setError(null)

    // If we have a selected square and clicked a legal target: attempt the move
    const targetMove = legalMoves.find((m) => m.to_square === sq)
    if (selectedSquare && targetMove) {
      // Check if any legal move to this square is a promotion
      const promoMoves = legalMoves.filter(
        (m) => m.to_square === sq && m.promotion_piece
      )
      if (promoMoves.length > 0) {
        setPendingPromotion({ fromSq: selectedSquare, toSq: sq })
        return
      }
      await executeMove(selectedSquare, sq, null)
      return
    }

    // Select a new piece
    const piece = squares[sq]
    if (!piece || piece.color !== game.current_turn) {
      setSelectedSquare(null)
      setLegalMoves([])
      return
    }

    setSelectedSquare(sq)
    try {
      const result = await api.getLegalMoves(game.game_id, sq)
      setLegalMoves(result.legal_moves)
    } catch (err) {
      setLegalMoves([])
      setError(err.message)
    }
  }

  async function executeMove(fromSq, toSq, promotionPiece) {
    try {
      const updated = await api.executeMove(
        game.game_id,
        currentPlayerId,
        fromSq,
        toSq,
        promotionPiece,
      )
      setGame(updated)
    } catch (err) {
      setError(err.message)
    } finally {
      setSelectedSquare(null)
      setLegalMoves([])
      setPendingPromotion(null)
    }
  }

  async function handleResign() {
    try {
      const updated = await api.resignGame(game.game_id, currentPlayerId)
      setGame(updated)
    } catch (err) {
      setError(err.message)
    }
  }

  const legalTargets = legalMoves.map((m) => m.to_square)
  const statusLabel = STATUS_LABELS[game.status]
  const currentTurnColor = game.current_turn === 'white' ? '#f0f0e0' : '#1a1a2e'
  const currentTurnText = game.current_turn === 'white' ? '#1a1a2e' : '#f0f0e0'

  // Build enriched move history with piece_type info from board state at time of moves
  const moveHistory = game.move_history.map((m) => ({
    ...m,
    piece_type: m.piece_type,
  }))

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 16,
        padding: 24,
        minHeight: '100vh',
        background: '#2d2d2d',
        color: '#eee',
      }}
    >
      {/* Header */}
      <div style={{ display: 'flex', gap: 32, alignItems: 'center' }}>
        <PlayerBadge name={blackPlayer.username} color="black" />
        <span style={{ fontSize: 20, fontWeight: 'bold' }}>vs</span>
        <PlayerBadge name={whitePlayer.username} color="white" />
      </div>

      {/* Status bar */}
      <div
        style={{
          background: isTerminal ? '#c0392b' : currentTurnColor,
          color: isTerminal ? '#fff' : currentTurnText,
          padding: '6px 20px',
          borderRadius: 20,
          fontWeight: 'bold',
          fontSize: 14,
        }}
      >
        {isTerminal
          ? statusLabel
          : `${currentPlayerName}'s turn (${game.current_turn})${statusLabel ? ` — ${statusLabel}` : ''}`}
      </div>

      {error && (
        <div style={{ color: '#e74c3c', fontSize: 13, background: '#fff', padding: '4px 12px', borderRadius: 4 }}>
          {error}
        </div>
      )}

      {/* Board + sidebar */}
      <div style={{ display: 'flex', gap: 20, alignItems: 'flex-start' }}>
        <Board
          squares={squares}
          selectedSquare={selectedSquare}
          legalTargets={legalTargets}
          onSquareClick={selectSquare}
          flipped={flipped}
        />
        <MoveHistory history={game.move_history} />
      </div>

      {/* Controls */}
      <div style={{ display: 'flex', gap: 12 }}>
        <button onClick={() => setFlipped((f) => !f)} style={btnStyle('#555')}>
          Flip board
        </button>
        {!isTerminal && (
          <button onClick={handleResign} style={btnStyle('#8b0000')}>
            Resign
          </button>
        )}
        {isTerminal && (
          <button onClick={onNewGame} style={btnStyle('#4a7c59')}>
            New game
          </button>
        )}
      </div>

      {/* Promotion dialog */}
      {pendingPromotion && (
        <PromotionDialog
          color={game.current_turn}
          onSelect={(piece) =>
            executeMove(pendingPromotion.fromSq, pendingPromotion.toSq, piece)
          }
        />
      )}
    </div>
  )
}

function PlayerBadge({ name, color }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
      <div
        style={{
          width: 20,
          height: 20,
          borderRadius: '50%',
          background: color === 'white' ? '#f0f0e0' : '#1a1a2e',
          border: '2px solid #aaa',
        }}
      />
      <span style={{ fontWeight: 'bold' }}>{name}</span>
      <span style={{ fontSize: 12, color: '#aaa' }}>({color})</span>
    </div>
  )
}

function btnStyle(bg) {
  return {
    padding: '8px 18px',
    background: bg,
    color: '#fff',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: 13,
  }
}
