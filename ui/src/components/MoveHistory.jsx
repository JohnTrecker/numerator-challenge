// Algebraic notation omits the piece letter for pawn moves (e.g. "e4", not "Pe4")
const PIECE_LETTERS = {
  pawn: '',
  knight: 'N',
  bishop: 'B',
  rook: 'R',
  queen: 'Q',
  king: 'K',
}

function formatMove(record) {
  const piece = PIECE_LETTERS[record.piece_type] ?? ''
  const promo = record.promotion_piece ? `=${PIECE_LETTERS[record.promotion_piece] || record.promotion_piece[0].toUpperCase()}` : ''
  const capture = record.move_type === 'capture' || record.move_type === 'en_passant' ? 'x' : ''
  const castleKS = record.move_type === 'castle_kingside'
  const castleQS = record.move_type === 'castle_queenside'
  if (castleKS) return 'O-O'
  if (castleQS) return 'O-O-O'
  return `${piece}${capture}${record.to_square}${promo}`
}

export default function MoveHistory({ history }) {
  const pairs = []
  for (let i = 0; i < history.length; i += 2) {
    pairs.push({ moveNum: Math.floor(i / 2) + 1, white: history[i], black: history[i + 1] })
  }

  return (
    <div
      style={{
        width: 160,
        maxHeight: 512,
        overflowY: 'auto',
        border: '1px solid #ddd',
        borderRadius: 4,
        padding: '8px 0',
        fontFamily: 'monospace',
        fontSize: 13,
      }}
    >
      <div style={{ padding: '0 10px 6px', fontWeight: 'bold', borderBottom: '1px solid #eee' }}>
        Moves
      </div>
      {pairs.length === 0 && (
        <div style={{ padding: '8px 10px', color: '#999' }}>No moves yet</div>
      )}
      {pairs.map(({ moveNum, white, black }) => (
        <div
          key={moveNum}
          style={{
            display: 'flex',
            padding: '3px 10px',
            gap: 6,
            background: moveNum % 2 === 0 ? '#f9f9f9' : '#fff',
          }}
        >
          <span style={{ color: '#999', minWidth: 20 }}>{moveNum}.</span>
          <span style={{ minWidth: 50 }}>{formatMove(white)}</span>
          <span>{black ? formatMove(black) : ''}</span>
        </div>
      ))}
    </div>
  )
}
