// Standard chess notation: P N B R Q K
// N = Knight (not K, which is King)
const PIECE_LETTERS = {
  pawn: 'P',
  knight: 'N',
  bishop: 'B',
  rook: 'R',
  queen: 'Q',
  king: 'K',
}

export default function Piece({ pieceType, color }) {
  const letter = PIECE_LETTERS[pieceType] ?? '?'
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        width: 44,
        height: 44,
        borderRadius: '50%',
        background: color === 'white' ? '#f0f0e0' : '#1a1a2e',
        color: color === 'white' ? '#1a1a2e' : '#f0f0e0',
        border: color === 'white' ? '2px solid #999' : '2px solid #555',
        fontSize: 18,
        fontWeight: 'bold',
        fontFamily: 'monospace',
        userSelect: 'none',
        cursor: 'pointer',
        boxShadow: '0 2px 4px rgba(0,0,0,0.3)',
      }}
    >
      {letter}
    </span>
  )
}
