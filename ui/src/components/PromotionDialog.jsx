const PIECES = [
  { type: 'queen', label: 'Q — Queen' },
  { type: 'rook', label: 'R — Rook' },
  { type: 'bishop', label: 'B — Bishop' },
  { type: 'knight', label: 'N — Knight' },
]

export default function PromotionDialog({ color, onSelect }) {
  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        background: 'rgba(0,0,0,0.6)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 100,
      }}
    >
      <div
        style={{
          background: '#fff',
          borderRadius: 8,
          padding: 24,
          display: 'flex',
          flexDirection: 'column',
          gap: 12,
          minWidth: 200,
        }}
      >
        <h3 style={{ margin: 0, textAlign: 'center' }}>Promote pawn</h3>
        {PIECES.map(({ type, label }) => (
          <button
            key={type}
            onClick={() => onSelect(type)}
            style={{
              padding: '10px 16px',
              fontSize: 16,
              cursor: 'pointer',
              background: color === 'white' ? '#f0f0e0' : '#1a1a2e',
              color: color === 'white' ? '#1a1a2e' : '#f0f0e0',
              border: '1px solid #999',
              borderRadius: 4,
            }}
          >
            {label}
          </button>
        ))}
      </div>
    </div>
  )
}
