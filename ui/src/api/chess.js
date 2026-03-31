const BASE = '/api/v1'

async function request(method, path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })
  const json = await res.json()
  if (!res.ok || !json.success) {
    throw new Error(json.error || json.detail || `HTTP ${res.status}`)
  }
  return json.data
}

export const api = {
  createPlayer: (username) =>
    request('POST', '/players', { username }),

  createGame: (white_player_id, black_player_id) =>
    request('POST', '/games', { white_player_id, black_player_id }),

  getGame: (gameId) =>
    request('GET', `/games/${gameId}`),

  getLegalMoves: (gameId, square) =>
    request('GET', `/games/${gameId}/moves/legal?square=${square}`),

  getAllLegalMoves: (gameId) =>
    request('GET', `/games/${gameId}/moves/legal`),

  executeMove: (gameId, playerId, fromSquare, toSquare, promotionPiece) =>
    request('POST', `/games/${gameId}/moves`, {
      player_id: playerId,
      from_square: fromSquare,
      to_square: toSquare,
      promotion_piece: promotionPiece || null,
    }),

  resignGame: (gameId, playerId) =>
    request('DELETE', `/games/${gameId}?player_id=${playerId}`),
}
