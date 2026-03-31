import Piece from './Piece.jsx'

export default function Square({
  square,
  piece,
  isLight,
  isSelected,
  isLegalTarget,
  onClick,
}) {
  let bg = isLight ? '#f0d9b5' : '#b58863'
  if (isSelected) bg = '#f6f669'
  else if (isLegalTarget) bg = isLight ? '#cdd16e' : '#aaa23a'

  return (
    <div
      onClick={onClick}
      style={{
        width: 64,
        height: 64,
        background: bg,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        cursor: piece || isLegalTarget ? 'pointer' : 'default',
        boxSizing: 'border-box',
      }}
    >
      {isLegalTarget && !piece && (
        <div
          style={{
            width: 20,
            height: 20,
            borderRadius: '50%',
            background: 'rgba(0,0,0,0.2)',
          }}
        />
      )}
      {piece && (
        <Piece pieceType={piece.piece_type} color={piece.color} />
      )}
    </div>
  )
}
