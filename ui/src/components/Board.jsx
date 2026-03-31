import Square from './Square.jsx'

const FILES = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
const RANKS = [8, 7, 6, 5, 4, 3, 2, 1]  // top to bottom display

export default function Board({
  squares,
  selectedSquare,
  legalTargets,
  onSquareClick,
  flipped,
}) {
  const ranks = flipped ? [...RANKS].reverse() : RANKS
  const files = flipped ? [...FILES].reverse() : FILES

  return (
    <div style={{ display: 'inline-block', border: '3px solid #333' }}>
      {ranks.map((rank) => (
        <div key={rank} style={{ display: 'flex' }}>
          {/* Rank label */}
          <div
            style={{
              width: 20,
              height: 64,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 12,
              color: '#666',
              fontFamily: 'monospace',
            }}
          >
            {rank}
          </div>

          {files.map((file) => {
            const sq = `${file}${rank}`
            const fileIdx = FILES.indexOf(file)
            const rankIdx = RANKS.indexOf(rank)
            const isLight = (fileIdx + rankIdx) % 2 === 0
            return (
              <Square
                key={sq}
                square={sq}
                piece={squares[sq] || null}
                isLight={isLight}
                isSelected={selectedSquare === sq}
                isLegalTarget={legalTargets.includes(sq)}
                onClick={() => onSquareClick(sq)}
              />
            )
          })}
        </div>
      ))}

      {/* File labels */}
      <div style={{ display: 'flex', marginLeft: 20 }}>
        {files.map((file) => (
          <div
            key={file}
            style={{
              width: 64,
              height: 20,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 12,
              color: '#666',
              fontFamily: 'monospace',
            }}
          >
            {file}
          </div>
        ))}
      </div>
    </div>
  )
}
