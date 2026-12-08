export const pieceSymbols: Record<string, string> = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };

export function boardCells(fen: string) {
  return fen.split(' ')[0].split('/').flatMap((rank, row) => {
    let file = 0;
    return Array.from(rank).flatMap(token => {
      const empty = /[1-8]/.test(token);
      return Array.from({ length: empty ? Number(token) : 1 }, () => {
        const cell = { square: 'abcdefgh'[file] + (8 - row), piece: empty ? null : token,
          dark: (row + file) % 2 === 1 };
        file++;
        return cell;
      });
    });
  });
}
