// Showband Oyun — canlı viktorina (Kahoot üslubu) üçün Worker + Durable Object.
// Hər telefon bir WebSocket saxlayır; otaq (Durable Object) sualı hamıya eyni anda göndərir,
// cavab vaxtını SERVER ölçür, xalları hesablayır, lider cədvəlini paylayır.
// Rejimlər: 'quiz' (viktorina) və 'lottery' (lotereya) — bir QR, admin rejimi seçir.
// Rollar: player (telefon), admin (PIN ilə), screen (böyük ekran, yalnız oxuyur).
// Secret: ADMIN_PIN · Binding: ROOM (Durable Object, class Room)

const ORIGINS = ['https://showbandgroup.az', 'https://www.showbandgroup.az'];
const MAX_PLAYERS = 400;
const MAX_TICKETS = 3000;
const DRAW_MS = 18000;   // lototron neçə ms fırlanır (ekran animasiyası bununla sinxrondur)

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === '/ws') {
      if (req.headers.get('upgrade') !== 'websocket') return new Response('websocket only', { status: 426 });
      const origin = req.headers.get('origin') || '';
      if (origin && !ORIGINS.includes(origin) && !env.DEV) return new Response('forbidden', { status: 403 });
      const id = env.ROOM.idFromName('main');
      return env.ROOM.get(id).fetch(req);
    }
    if (url.pathname === '/lead' || url.pathname === '/offer') {   // müştəri bazası (sayt)
      const origin = req.headers.get('origin') || '';
      const cors = { 'access-control-allow-origin': ORIGINS.includes(origin) || (env.DEV && origin) ? origin : ORIGINS[0], 'access-control-allow-headers': 'content-type',
                     'access-control-allow-methods': 'GET, POST', 'content-type': 'application/json', vary: 'origin' };
      if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
      if (url.pathname === '/lead' && (req.method !== 'POST' || (origin && !ORIGINS.includes(origin) && !env.DEV))) return new Response('{}', { status: 403, headers: cors });
      const r = await env.ROOM.get(env.ROOM.idFromName('main')).fetch(req);
      return new Response(await r.text(), { status: r.status, headers: cors });
    }
    if (url.pathname === '/sheet' && req.method === 'POST') {   // Google Cədvəl sinxronu (Apps Script, server→server)
      return env.ROOM.get(env.ROOM.idFromName('main')).fetch(req);
    }
    return new Response('Showband Oyun', { headers: { 'content-type': 'text/plain; charset=utf-8' } });
  },
};

const clean = (s, n) => String(s ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, n);
const sheetPhone = (s) => { let d = String(s ?? '').replace(/\D/g, ''); if (d.length === 10 && d[0] === '0') d = '994' + d.slice(1); else if (d.length === 9) d = '994' + d; return d.length >= 9 && d.length <= 15 ? d : ''; };
const sha = async (t) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, '0')).join('');
const phoneOf = (s) => { const d = String(s ?? '').replace(/\D/g, ''); return d.length >= 9 && d.length <= 15 ? d : ''; };

export class Room {
  constructor(ctx, env) {
    this.ctx = ctx; this.env = env;
    this.g = null;      // oyun vəziyyəti
    this.sets = null;   // sual dəstləri
    this.L = null;      // lotereya
    this.mode = 'quiz';
    ctx.blockConcurrencyWhile(async () => {
      this.g = (await ctx.storage.get('g')) || this.fresh();
      this.sets = (await ctx.storage.get('sets')) || [];
      this.L = (await ctx.storage.get('L')) || this.freshL();
      this.mode = (await ctx.storage.get('mode')) || 'quiz';
      if (!(await ctx.storage.get('merged1'))) {   // bir dəfəlik: köhnə ayrı-ayrı yazılanları birləşdir
        this.sync(true); await this.save(); await this.saveL(); await ctx.storage.put('merged1', 1);
      }
    });
  }

  fresh() {
    return { phase: 'lobby', setId: null, qs: [], qi: -1, startAt: 0, endsAt: 0, players: {}, answers: {}, prevRank: {}, gameId: Date.now().toString(36) };
  }
  freshL() { return { open: true, entries: {}, next: 1, winners: [], draw: null, ended: false, prize: '', lid: Date.now().toString(36) }; }
  save() { return this.ctx.storage.put('g', this.g); }
  // ---------- vahid qeydiyyat: bir dəfə yazılan həm viktorinada, həm lotereyadadır ----------
  uniq(name, pid) {
    const used = new Set(Object.entries(this.g.players).filter(([id]) => id !== pid).map(([, p]) => p.name.toLowerCase()));
    let n = name, i = 2;
    while (used.has(n.toLowerCase())) n = name.slice(0, 21) + ' ' + i++;
    return n;
  }
  addQuiz(pid, name) {
    const g = this.g;
    if (g.players[pid] || Object.keys(g.players).length >= MAX_PLAYERS) return false;
    g.players[pid] = { name: this.uniq(name, pid), score: 0, gain: 0, streak: 0 }; return true;
  }
  addLot(pid, name, field, force) {
    const L = this.L;
    if (L.entries[pid] || (!L.open && !force) || Object.keys(L.entries).length >= MAX_TICKETS) return false;
    L.entries[pid] = { ticket: L.next++, name, field: field || '—', at: Date.now() }; return true;
  }
  // ---------- müştəri bazası: lead:<telefon> ----------
  async saveLead({ phone, name, field, src, extra }) {
    if (!phone) return;
    const k = 'lead:' + phone, now = Date.now();
    const o = (await this.ctx.storage.get(k)) || { phone, at: now, srcs: [] };
    if (name) o.name = name; if (field) o.field = field;
    if (extra && Object.keys(extra).length) o.extra = { ...(o.extra || {}), ...extra };
    if (src && !o.srcs.includes(src)) o.srcs = [...o.srcs, src].slice(-10);
    o.last = now;
    await this.ctx.storage.put(k, o);
  }
  eventLabel() {   // «Oyun · 28.12.2026» (Bakı vaxtı)
    const d = new Date(Date.now() + 4 * 3600e3);
    return `Oyun · ${String(d.getUTCDate()).padStart(2, '0')}.${String(d.getUTCMonth() + 1).padStart(2, '0')}.${d.getUTCFullYear()}`;
  }
  async leads() {
    const m = await this.ctx.storage.list({ prefix: 'lead:' });
    return [...m.values()].sort((a, b) => b.last - a.last);
  }
  async offer() { return (await this.ctx.storage.get('offer')) || { on: false, pct: 10 }; }
  async pushLeads() {
    const ad = this.admins(); if (!ad.length) return;
    const v = { t: 'leads', list: await this.leads(), offer: await this.offer(), sheetAt: (await this.ctx.storage.get('sheetAt')) || 0, sheetLog: (await this.ctx.storage.get('sheetLog')) || [] };
    for (const w of ad) this.send(w, v);
  }

  // ---------- yenidən giriş: telefon və ya ad+sahə ilə öz qeydiyyatına qayıtmaq ----------
  findPerson(pid, name, phone, field) {   // köhnə id, 'taken' və ya null
    const g = this.g, L = this.L, nm = name.toLowerCase(), fd = (field || '').toLowerCase();
    const ids = new Set([...Object.keys(g.players), ...Object.keys(L.entries)]); ids.delete(pid);
    const ph = (id) => (g.players[id] && g.players[id].phone) || (L.entries[id] && L.entries[id].phone) || '';
    if (phone) for (const id of ids) if (ph(id) === phone) return id;
    for (const id of ids) {
      const p = g.players[id], e = L.entries[id];
      if (![p && p.name, e && e.name].some((n) => n && n.toLowerCase() === nm)) continue;
      const old = ph(id);
      if (old) return old === phone ? id : 'taken';
      if (e && fd && e.field.toLowerCase() === fd) return id;   // telefonsuz köhnə qeydiyyat: ad + sahə
      return 'taken';
    }
    return null;
  }
  moveTo(oldId, pid) {
    const g = this.g, L = this.L;
    if (g.players[oldId]) { g.players[pid] = g.players[oldId]; delete g.players[oldId]; }
    if (g.answers[oldId]) { g.answers[pid] = g.answers[oldId]; delete g.answers[oldId]; }
    if (L.entries[oldId]) { L.entries[pid] = L.entries[oldId]; delete L.entries[oldId]; }
    for (const w of this.socks('player')) { const a = w.deserializeAttachment() || {}; if (a.pid === oldId) { a.pid = pid; w.serializeAttachment(a); } }
  }
  async reclaim(ws, at, pid, oldId, phone) {
    this.moveTo(oldId, pid);
    if (phone) { if (this.g.players[pid]) this.g.players[pid].phone = phone; if (this.L.entries[pid]) this.L.entries[pid].phone = phone; }
    at.pid = pid; ws.serializeAttachment(at);
    await this.save(); await this.saveL();
    this.send(ws, this.stateFor(pid));
    this.pushCounts(); this.pushAdmin(); return this.pushScreens();
  }

  sync(force) {                              // idempotent: çatışmayanları hər iki tərəfə əlavə edir, heç kəsi silmir
    let ch = false;
    for (const [pid, e] of Object.entries(this.L.entries)) ch = this.addQuiz(pid, e.name) || ch;
    for (const [pid, p] of Object.entries(this.g.players)) ch = this.addLot(pid, p.name, '—', force) || ch;
    return ch;
  }
  saveL() { return this.ctx.storage.put('L', this.L); }

  // ---------- Google Cədvəl ⇄ baza ----------
  // Cədvəl hər dəqiqə bütün sətirləri göndərir. Cədvəldəki dəyişikliklər bazaya yazılır;
  // bazada olub cədvəldə olmayan yeni kontaktlar cavabda qaytarılır (skript sətir kimi əlavə edir);
  // cədvəldən silinən kontakt bazada qalır, «deleted» işarəsi alır.
  async sheetLog(ev) {   // qoşulma/ayrılma tarixçəsi (son 20)
    const l = (await this.ctx.storage.get('sheetLog')) || []; l.push({ at: Date.now(), ev }); await this.ctx.storage.put('sheetLog', l.slice(-20));
  }
  async sheetSync(req) {
    let b = {}; try { b = await req.json(); } catch (e) {}
    const tok = String(b.token || ''); if (tok.length < 20) return new Response('{"e":"token"}', { status: 403 });
    const h = await sha(tok), saved = await this.ctx.storage.get('sheetTok');
    if (!saved) {   // ilk qoşulma yalnız admin PIN-i ilə (bazanı yad adam götürə bilməsin)
      const lock = (await this.ctx.storage.get('sheetLock')) || { n: 0, until: 0 };
      if (Date.now() < lock.until) return new Response('{"e":"locked"}', { status: 429 });
      if (!b.pin) return new Response('{"e":"pin"}', { status: 403 });   // hələ qoşulmayıb — cəhd sayılmır
      if (!this.env.ADMIN_PIN || String(b.pin) !== String(this.env.ADMIN_PIN)) {
        lock.n++; if (lock.n >= 5) { lock.n = 0; lock.until = Date.now() + 15 * 60e3; }
        await this.ctx.storage.put('sheetLock', lock);
        return new Response('{"e":"pin"}', { status: 403 });
      }
      await this.ctx.storage.put('sheetTok', h); await this.ctx.storage.delete('sheetLock'); await this.sheetLog('qoşuldu');
    } else if (saved !== h) return new Response('{"e":"token"}', { status: 403 });
    const rows = Array.isArray(b.rows) ? b.rows.slice(0, 5000) : [];
    const seen = new Set(); let changed = false, bad = 0;
    for (const r of rows) {
      const ph = sheetPhone(r.phone); if (!ph) { bad++; continue; }
      if (seen.has(ph)) continue; seen.add(ph);
      const k = 'lead:' + ph, now = Date.now();
      const o = (await this.ctx.storage.get(k)) || { phone: ph, at: now, last: now, srcs: ['Google Cədvəl'] };
      const before = JSON.stringify(o);
      o.name = clean(r.name, 40) || o.name || '';
      const x = { ...(o.extra || {}) };
      for (const [f, n] of [['type', 40], ['date', 40], ['note', 200]]) { const v = clean(r[f], n); if (v) x[f] = v; else delete x[f]; }
      o.extra = x; o.sheet = 1; delete o.deleted;
      if (JSON.stringify(o) !== before) { await this.ctx.storage.put(k, o); changed = true; }
    }
    const add = [];
    for (const o of await this.leads()) {
      if (seen.has(o.phone)) continue;
      if (o.sheet) { if (!o.deleted) { o.deleted = Date.now(); await this.ctx.storage.put('lead:' + o.phone, o); changed = true; } continue; }
      const x = o.extra || {}, d = new Date(o.at + 4 * 3600e3), z = (n) => String(n).padStart(2, '0');
      add.push({ name: o.name || '', phone: '+' + o.phone, type: x.type || '', date: x.date || '', note: x.note || '',
                 src: (o.srcs || []).join(' · '), at: `${z(d.getUTCDate())}.${z(d.getUTCMonth() + 1)}.${d.getUTCFullYear()} ${z(d.getUTCHours())}:${z(d.getUTCMinutes())}` });
    }
    await this.ctx.storage.put('sheetAt', Date.now());
    if (changed) this.pushLeads();
    return new Response(JSON.stringify({ ok: 1, add: add.reverse(), bad }));
  }

  async fetch(req) {
    const path = new URL(req.url).pathname;
    if (path === '/offer') return new Response(JSON.stringify(await this.offer()));
    if (path === '/sheet') return this.sheetSync(req);
    if (path === '/lead') {
      let b = {}; try { b = await req.json(); } catch (e) {}
      const phone = phoneOf(b.phone);
      if (!phone) return new Response('{"ok":0,"e":"phone"}', { status: 400 });
      const src = b.src === 'bron' ? 'Sayt · bron forması' : 'Sayt · endirim pəncərəsi';
      const extra = {}; for (const k of ['type', 'date', 'guests', 'pk', 'lang']) if (b[k]) extra[k] = clean(b[k], 40);
      await this.saveLead({ phone, name: clean(b.name, 40), src, extra });
      this.pushLeads();
      return new Response('{"ok":1}');
    }
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    const r = new URL(req.url).searchParams.get('role');
    const role = r === 'admin' ? 'admin' : r === 'screen' ? 'screen' : 'player';
    this.ctx.acceptWebSocket(server, [role]);
    server.serializeAttachment({ role, pid: null, authed: false });
    return new Response(null, { status: 101, webSocket: client });
  }

  send(ws, o) { try { ws.send(JSON.stringify(o)); } catch (e) {} }
  socks(tag) { return this.ctx.getWebSockets(tag); }
  admins() { return this.socks('admin').filter((w) => (w.deserializeAttachment() || {}).authed); }

  // ---------- hesablamalar ----------
  ranking() {
    return Object.entries(this.g.players)
      .map(([id, p]) => ({ id, name: p.name, score: p.score, gain: p.gain || 0, streak: p.streak || 0 }))
      .sort((a, b) => b.score - a.score || a.name.localeCompare(b.name))
      .map((r, i) => ({ ...r, rank: i + 1, prev: this.g.prevRank[r.id] || null }));
  }
  publicQ() {
    const q = this.g.qs[this.g.qi];
    return { i: this.g.qi, total: this.g.qs.length, text: q.text, opts: q.opts, dur: q.dur };
  }
  counts() { return { players: Object.keys(this.g.players).length, answered: Object.keys(this.g.answers).length, tickets: Object.keys(this.L.entries).length }; }

  // ---------- lotereya ----------
  drawPublic(d) { return d ? { id: d.id, startAt: d.startAt, dur: d.dur, ticket: d.ticket, name: d.name, field: d.field, prize: d.prize, place: d.place } : null; }
  lotFor(pid) {
    const L = this.L, e = pid ? L.entries[pid] : null, d = L.draw;
    const myWins = e ? L.winners.filter((w) => w.ticket === e.ticket) : [];
    return { open: L.open, ended: !!L.ended, n: Object.keys(L.entries).length, prize: L.prize, lid: L.lid,
      me: e ? { ticket: e.ticket, name: e.name, field: e.field } : null,
      draw: d ? { ...this.drawPublic(d), mine: !!(e && e.ticket === d.ticket), code: e && e.ticket === d.ticket ? d.code : undefined } : null,
      wins: myWins.map((w) => ({ prize: w.prize, code: w.code })),
      winners: L.winners.map(({ ticket, name, field, prize }) => ({ ticket, name, field, prize })),
      tickets: Object.values(L.entries).slice(-40).map((x) => x.ticket), maxTicket: L.next - 1 };
  }
  lotPublic(full) {
    const L = this.L, list = Object.values(L.entries).sort((a, b) => b.ticket - a.ticket);
    return { open: L.open, ended: !!L.ended, n: list.length, prize: L.prize, lid: L.lid, maxTicket: L.next - 1,
      recent: list.slice(0, 14).map(({ ticket, name, field }) => ({ ticket, name, field })),
      tickets: list.slice(0, 400).map((e) => e.ticket),
      draw: full ? L.draw : this.drawPublic(L.draw),
      winners: L.winners.map(({ ticket, name, field, prize, code }) => (full ? { ticket, name, field, prize, code, phone: (list.find((e) => e.ticket === ticket) || {}).phone || '' } : { ticket, name, field, prize })),
      ...(full ? { entries: list.slice(0, 500).map(({ ticket, name, field, phone }) => ({ ticket, name, field, phone: phone || '' })) } : {}) };
  }
  screenView() {
    const g = this.g, base = { t: 'screen', mode: this.mode, now: Date.now(), phase: g.phase, ...this.counts(), lot: this.lotPublic(false) };
    if (g.phase === 'q') base.q = { ...this.publicQ(), endsAt: g.endsAt };
    if (g.phase === 'reveal' || g.phase === 'final') {
      const q = g.qs[g.qi], rk = this.ranking();
      base.q = q ? { i: g.qi, total: g.qs.length, text: q.text, opts: q.opts, correct: q.correct } : null;
      base.dist = q ? q.opts.map((_, k) => Object.values(g.answers).filter((x) => x.a === k).length) : [];
      base.top = rk.slice(0, g.phase === 'final' ? 10 : 5).map(({ id, ...r }) => r);
    }
    return base;
  }
  pushScreens() { const v = this.screenView(); for (const ws of this.socks('screen')) this.send(ws, v); }

  stateFor(pid) {
    const g = this.g, base = { t: 'state', mode: this.mode, phase: g.phase, gameId: g.gameId, now: Date.now(), ...this.counts(), lot: this.lotFor(pid) };
    if (g.phase === 'q') Object.assign(base, { q: this.publicQ(), endsAt: g.endsAt, mine: pid && g.answers[pid] ? g.answers[pid].a : null });
    if (g.phase === 'reveal' || g.phase === 'final') Object.assign(base, this.result(pid));
    if (pid && g.players[pid]) base.me = { name: g.players[pid].name, score: g.players[pid].score };
    return base;
  }
  result(pid) {
    const g = this.g, q = g.qs[g.qi], rk = this.ranking(), me = pid ? rk.find((r) => r.id === pid) : null;
    const a = pid ? g.answers[pid] : null;
    return {
      q: q ? { i: g.qi, total: g.qs.length, text: q.text, opts: q.opts, correct: q.correct } : null,
      top: rk.slice(0, g.phase === 'final' ? 10 : 5).map(({ id, ...r }) => ({ ...r, me: id === pid })),
      mine: me ? { ...me, id: undefined, answered: !!a, ok: a ? a.ok : false, pick: a ? a.a : null } : null,
      n: rk.length,
    };
  }
  adminView() {
    const g = this.g, q = g.qs[g.qi];
    const dist = q ? q.opts.map((_, k) => Object.values(g.answers).filter((x) => x.a === k).length) : [];
    return { t: 'admin', mode: this.mode, lot: this.lotPublic(true), phase: g.phase, gameId: g.gameId, setId: g.setId, now: Date.now(), endsAt: g.endsAt, ...this.counts(),
      q: q ? { i: g.qi, total: g.qs.length, text: q.text, opts: q.opts, correct: q.correct, dur: q.dur } : null, dist,
      board: this.ranking().map(({ id, ...r }) => r), sets: this.sets };
  }

  broadcastState() {
    for (const ws of this.socks('player')) this.send(ws, this.stateFor((ws.deserializeAttachment() || {}).pid));
    this.pushAdmin(); this.pushScreens();
  }
  pushAdmin() { const v = this.adminView(); for (const ws of this.admins()) this.send(ws, v); }
  pushCounts() {
    const c = { t: 'count', ...this.counts() };
    for (const ws of this.socks('player')) this.send(ws, c);
    this.pushAdmin(); this.pushScreens();
  }

  // ---------- oyun axını ----------
  async startQuestion() {
    const g = this.g;
    if (g.qi + 1 >= g.qs.length) return this.finish();
    g.prevRank = g.qi < 0 ? {} : Object.fromEntries(this.ranking().map((r) => [r.id, r.rank]));
    for (const p of Object.values(g.players)) p.gain = 0;
    g.qi += 1; g.answers = {}; g.phase = 'q';
    g.startAt = Date.now() + 600;                 // telefonlar sualı göstərməyə hazırlaşsın
    g.endsAt = g.startAt + g.qs[g.qi].dur * 1000;
    await this.save();
    await this.ctx.storage.setAlarm(g.endsAt + 150);
    this.broadcastState();
  }
  async closeQuestion() {
    const g = this.g; if (g.phase !== 'q') return;
    const q = g.qs[g.qi];
    for (const [id, p] of Object.entries(g.players)) {
      const a = g.answers[id];
      if (a && a.ok) {
        const el = Math.min(1, Math.max(0, (a.at - g.startAt) / (q.dur * 1000)));
        p.streak = (p.streak || 0) + 1;
        p.gain = Math.round(1000 * (1 - el / 2)) + (p.streak >= 3 ? 100 : 0);
      } else { p.streak = 0; p.gain = 0; }
      p.score += p.gain;
    }
    g.phase = 'reveal';
    await this.ctx.storage.deleteAlarm();
    await this.save();
    this.broadcastState();
  }
  async finish() { this.g.phase = 'final'; await this.save(); this.broadcastState(); }
  async alarm() { if (this.g.phase === 'q') await this.closeQuestion(); }

  // ---------- mesajlar ----------
  async webSocketMessage(ws, raw) {
    let m; try { m = JSON.parse(raw); } catch (e) { return; }
    const at = ws.deserializeAttachment() || {};
    if (m.t === 'ping') return this.send(ws, { t: 'pong', now: Date.now(), c: m.c });
    if (at.role === 'screen') { if (m.t === 'hello') this.send(ws, this.screenView()); return; }
    return at.role === 'admin' ? this.onAdmin(ws, at, m) : this.onPlayer(ws, at, m);
  }

  async onPlayer(ws, at, m) {
    const g = this.g;
    if (m.t === 'hello') {               // qayıdan oyunçu (internet kəsilib-gəlib)
      const pid = clean(m.id, 40);
      if (pid && ((g.players[pid] && m.gameId === g.gameId) || this.L.entries[pid])) { at.pid = pid; ws.serializeAttachment(at); }
      return this.send(ws, this.stateFor(at.pid));
    }
    if (m.t === 'join') {
      const pid = clean(m.id, 40), name = clean(m.name, 24), phone = phoneOf(m.phone);
      if (!pid || name.length < 2) return this.send(ws, { t: 'err', e: 'name' });
      if (!g.players[pid] && !this.L.entries[pid]) {     // bu telefonda ilk dəfə: bəlkə əvvəl başqa brauzerdən yazılıb
        const r = this.findPerson(pid, name, phone, clean(m.field, 40));
        if (r === 'taken') return this.send(ws, { t: 'err', e: 'taken' });
        if (r) return this.reclaim(ws, at, pid, r, phone);
        if (!phone) return this.send(ws, { t: 'err', e: 'phone' });
      }
      if (!g.players[pid] && Object.keys(g.players).length >= MAX_PLAYERS) return this.send(ws, { t: 'err', e: 'full' });
      const taken = Object.entries(g.players).some(([id, p]) => id !== pid && p.name.toLowerCase() === name.toLowerCase());
      if (taken) return this.send(ws, { t: 'err', e: 'taken' });
      g.players[pid] = g.players[pid] ? { ...g.players[pid], name } : { name, score: 0, gain: 0, streak: 0 };
      if (phone) g.players[pid].phone = phone;
      const field = clean(m.field, 40);
      if (this.addLot(pid, name, field)) { if (phone) this.L.entries[pid].phone = phone; await this.saveL(); }
      else if (this.L.entries[pid] && (field.length >= 2 || phone)) { if (field.length >= 2) this.L.entries[pid].field = field; if (phone) this.L.entries[pid].phone = phone; await this.saveL(); }
      at.pid = pid; ws.serializeAttachment(at);
      await this.save();
      if (phone) { await this.saveLead({ phone, name, field, src: this.eventLabel() }); this.pushLeads(); }
      this.send(ws, this.stateFor(pid));
      return this.pushCounts();
    }
    if (m.t === 'ljoin') {                // lotereyaya yazılma: nikneym + sahə
      const L = this.L, pid = clean(m.id, 40), name = clean(m.name, 24), field = clean(m.field, 40), phone = phoneOf(m.phone);
      if (!pid || name.length < 2) return this.send(ws, { t: 'err', e: 'name' });
      if (field.length < 2) return this.send(ws, { t: 'err', e: 'field' });
      if (!L.entries[pid] && !g.players[pid]) {
        const r = this.findPerson(pid, name, phone, field);
        if (r === 'taken') return this.send(ws, { t: 'err', e: 'taken' });
        if (r) return this.reclaim(ws, at, pid, r, phone);
        if (!phone) return this.send(ws, { t: 'err', e: 'phone' });
      }
      if (!L.entries[pid]) {
        if (!L.open) return this.send(ws, { t: 'err', e: 'closed' });
        if (Object.keys(L.entries).length >= MAX_TICKETS) return this.send(ws, { t: 'err', e: 'full' });
        L.entries[pid] = { ticket: L.next++, name, field, at: Date.now() };
      } else Object.assign(L.entries[pid], { name, field });
      if (phone) L.entries[pid].phone = phone;
      at.pid = pid; ws.serializeAttachment(at);
      await this.saveL();
      if (phone) { await this.saveLead({ phone, name, field, src: this.eventLabel() }); this.pushLeads(); }
      if (this.addQuiz(pid, name)) { if (phone) g.players[pid].phone = phone; await this.save(); this.pushCounts(); }
      else if (phone && g.players[pid] && !g.players[pid].phone) { g.players[pid].phone = phone; await this.save(); }
      this.send(ws, this.stateFor(pid));
      this.pushAdmin(); return this.pushScreens();
    }
    if (m.t === 'ans' && g.phase === 'q' && at.pid && g.players[at.pid] && !g.answers[at.pid]) {
      const now = Date.now(), q = g.qs[g.qi], a = Number(m.a);
      if (m.i !== g.qi || now > g.endsAt + 300 || !(a >= 0 && a < q.opts.length)) return;
      g.answers[at.pid] = { a, at: Math.max(now, g.startAt), ok: a === q.correct };
      this.send(ws, { t: 'got', a });
      await this.save();
      if (Object.keys(g.answers).length >= Object.keys(g.players).length) return this.closeQuestion();
      return this.pushCounts();
    }
  }

  async onAdmin(ws, at, m) {
    if (m.t === 'auth') {
      if (!this.env.ADMIN_PIN || String(m.pin) !== String(this.env.ADMIN_PIN)) return this.send(ws, { t: 'err', e: 'pin' });
      at.authed = true; ws.serializeAttachment(at);
      return this.send(ws, this.adminView());
    }
    if (!at.authed) return this.send(ws, { t: 'err', e: 'pin' });
    const g = this.g;
    if (m.t === 'leads') return this.send(ws, { t: 'leads', list: await this.leads(), offer: await this.offer(), sheetAt: (await this.ctx.storage.get('sheetAt')) || 0, sheetLog: (await this.ctx.storage.get('sheetLog')) || [] });
    if (m.t === 'sheetReset') {   // admin paneldə düymə yoxdur; qalıb ki, lazım olsa əl ilə ayırmaq mümkün olsun
      await this.sheetLog('ayrıldı (admin)'); await this.ctx.storage.delete('sheetTok'); await this.ctx.storage.delete('sheetAt'); return this.pushLeads(); }
    if (m.t === 'offerSet') {
      const pct = Math.max(1, Math.min(90, Math.round(Number(m.pct) || 10)));
      const tx = {};
      for (const l of ['az', 'ru', 'en']) {
        const x = (m.tx && m.tx[l]) || {};
        tx[l] = { t: clean(x.t).slice(0, 90), s: clean(x.s).slice(0, 240), b: clean(x.b).slice(0, 30) };
      }
      await this.ctx.storage.put('offer', { on: !!m.on, pct, tx });
      return this.pushLeads();
    }
    if (m.t === 'leadAdd') {   // admin əl ilə kontakt əlavə edir
      const ph = phoneOf(m.phone); if (!ph) return this.send(ws, { t: 'err', msg: 'Nömrə düzgün deyil' });
      const extra = {}; for (const k of ['type', 'date', 'note']) if (m[k]) extra[k] = clean(m[k]).slice(0, k === 'note' ? 200 : 40);
      await this.saveLead({ phone: ph, name: clean(m.name).slice(0, 40), src: 'Əl ilə (admin)', extra });
      return this.pushLeads();
    }
    if (m.t === 'leadDel') { const ph = phoneOf(m.phone); if (ph) await this.ctx.storage.delete('lead:' + ph); return this.pushLeads(); }
    switch (m.t) {
      case 'saveSet': {
        const s = m.set || {};
        const qs = (Array.isArray(s.qs) ? s.qs : []).slice(0, 60).map((q) => ({
          text: clean(q.text, 200),
          opts: (Array.isArray(q.opts) ? q.opts : []).map((o) => clean(o, 80)).filter(Boolean).slice(0, 4),
          correct: Math.max(0, Number(q.correct) || 0),
          dur: [10, 15, 20, 30].includes(Number(q.dur)) ? Number(q.dur) : 20,
        })).filter((q) => q.text && q.opts.length >= 2 && q.correct < q.opts.length);
        const set = { id: clean(s.id, 20) || Date.now().toString(36), name: clean(s.name, 60) || 'Sual dəsti', qs };
        const i = this.sets.findIndex((x) => x.id === set.id);
        if (i >= 0) this.sets[i] = set; else this.sets.push(set);
        await this.ctx.storage.put('sets', this.sets);
        return this.pushAdmin();
      }
      case 'delSet':
        this.sets = this.sets.filter((x) => x.id !== m.id);
        await this.ctx.storage.put('sets', this.sets);
        return this.pushAdmin();
      case 'newGame': {
        const set = this.sets.find((x) => x.id === m.setId);
        if (!set || !set.qs.length) return this.send(ws, { t: 'err', e: 'set' });
        await this.ctx.storage.deleteAlarm();
        this.g = { ...this.fresh(), setId: set.id, qs: set.qs };
        this.sync();                      // lotereyadakılar yeni oyunda da qalır
        await this.save(); await this.saveL();
        for (const p of this.socks('player')) { const a = p.deserializeAttachment() || {}; if (!this.g.players[a.pid]) a.pid = null; p.serializeAttachment(a); }
        return this.broadcastState();
      }
      case 'next':
        if (g.phase === 'lobby' || g.phase === 'reveal') return this.startQuestion();
        if (g.phase === 'q') return this.closeQuestion();
        return;
      case 'end': return this.finish();
      case 'mode':
        if (!['quiz', 'lottery'].includes(m.m)) return;
        this.mode = m.m; await this.ctx.storage.put('mode', this.mode);
        return this.broadcastState();
      case 'lOpen': this.L.open = !!m.v; if (this.L.open) this.L.ended = false; await this.saveL(); return this.broadcastState();
      case 'lPrize': this.L.prize = clean(m.text, 60); await this.saveL(); this.pushAdmin(); return this.pushScreens();
      case 'lDraw': {
        const L = this.L, now = Date.now();
        if (L.draw && now < L.draw.startAt + L.draw.dur + 1500) return;            // çəkiliş hələ gedir
        if (L.ended) return this.send(ws, { t: 'err', e: 'ended' });
        const won = new Set(L.winners.map((w) => w.ticket));
        const pool = Object.values(L.entries).filter((e) => !won.has(e.ticket));
        if (!pool.length) return this.send(ws, { t: 'err', e: 'empty' });
        const rnd = new Uint32Array(2); crypto.getRandomValues(rnd);
        const e = pool[rnd[0] % pool.length];
        const code = String(1000 + (rnd[1] % 9000));
        L.draw = { id: now.toString(36), startAt: now + 900, dur: DRAW_MS, ticket: e.ticket, name: e.name, field: e.field, prize: L.prize, code, place: L.winners.length + 1 };
        L.winners.push({ ticket: e.ticket, name: e.name, field: e.field, prize: L.prize, code, at: now });
        await this.saveL();
        return this.broadcastState();
      }
      case 'lEnd': {                      // lotereyanı yekunlaşdır (v:false — davam et)
        const L = this.L; L.ended = m.v !== false; if (L.ended) L.open = false;
        await this.saveL(); return this.broadcastState();
      }
      case 'lUndo': {                     // son qalibi ləğv et (məs. zalda yoxdursa) — yenidən çəkmək olar
        const L = this.L; const w = L.winners.pop();
        if (w && L.draw && L.draw.ticket === w.ticket) L.draw = null;
        await this.saveL(); return this.broadcastState();
      }
      case 'lNew':                        // tam sıfırlama: qeydiyyat vahiddir, ona görə viktorina oyunçuları da silinir
        this.L = this.freshL(); await this.saveL();
        await this.ctx.storage.deleteAlarm();
        this.g = { ...this.fresh(), setId: g.setId, qs: g.qs }; await this.save();
        return this.broadcastState();
      case 'kick': {
        const id = m.name && Object.keys(g.players).find((x) => g.players[x].name === m.name);
        if (id) { delete g.players[id]; delete this.L.entries[id]; await this.saveL(); }
        await this.save(); return this.broadcastState();
      }
    }
  }

  async webSocketClose(ws) { /* oyunçu siyahıda qalır — geri qayıda bilər */ }
  async webSocketError(ws) {}
}
