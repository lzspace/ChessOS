export async function api<T>(path: string, method = 'GET', body?: unknown, signal?: AbortSignal): Promise<T> {
  const response = await fetch('/v1' + path, {
    method, credentials: 'same-origin', signal,
    headers: method === 'GET' ? {} : { 'Content-Type': 'application/json', 'X-Requested-With': 'ChessTrainer', 'Idempotency-Key': crypto.randomUUID() },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    if (response.status === 401 && !path.startsWith('/auth/')) window.dispatchEvent(new Event('session-expired'));
    throw new Error(data.message || `Anfrage fehlgeschlagen (${response.status}).`);
  }
  return response.json();
}
