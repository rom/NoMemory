// The server's API, and one running game as a stream of states.
export async function api(path, body) {
  const res = await fetch(path, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const out = res.status === 204 ? {} : await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(out.error || res.statusText), { status: res.status });
  return out;
}

const SESSION = 'nomemory.game';

export class Connection {
  constructor({ room, token }) {
    this.room = room; this.token = token; this.view = null; this.on = null; this.onState = null; this.seq = -1;
    try { sessionStorage.setItem(SESSION, JSON.stringify({ room, token })); } catch { /* fine */ }
    this.open();
  }

  static resume() {
    try { return JSON.parse(sessionStorage.getItem(SESSION)); } catch { return null; }
  }

  open() {
    this.es = new EventSource(`api/rooms/${this.room}/events?token=${this.token}`);
    this.es.onopen = () => { this.tries = 0; this.onState?.('ok'); };
    this.es.onmessage = (e) => {
      const v = JSON.parse(e.data);
      if (v.seq < this.seq) return;
      this.seq = v.seq; this.view = v;
      if (v.closed) { this.close(); this.onState?.('gone'); return; }
      this.on?.(v);
    };
    this.es.onerror = () => {
      if (this.closed) return;
      if (this.es.readyState === 2) this.again(); else this.onState?.('lost');
    };
  }

  /** The server refused the stream: is the game gone, or is it only busy? */
  async again() {
    if (this.tries) this.onState?.('lost');
    await new Promise((r) => setTimeout(r, Math.min(8000, 1000 * (this.tries || 0))));
    this.tries = (this.tries || 0) + 1;
    await this.act('here'); // closes the connection if the game is gone
    if (!this.closed) this.open();
  }

  async act(what, more = {}) {
    if (this.closed) return false;
    try { await api(`api/rooms/${this.room}/act`, { token: this.token, do: what, ...more }); return true; } catch (e) {
      if (e.status === 410) { this.onState?.('gone'); this.close(); }
      return false;
    }
  }

  leave() {
    if (this.closed) return;
    fetch(`api/rooms/${this.room}/act`, { method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: this.token, do: 'leave' }) }).catch(() => {});
    this.close();
  }

  close() {
    this.closed = true; this.es.close();
    try { sessionStorage.removeItem(SESSION); } catch { /* fine */ }
  }
}
