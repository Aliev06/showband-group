// Showband Oyun — serverlə əlaqə (WebSocket, avtomatik yenidən qoşulma, saat sinxronu)
(function () {
  const q = new URLSearchParams(location.search);
  const local = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) || location.protocol === 'file:';
  const APIS = q.get('api') ? [q.get('api')] : local ? ['ws://127.0.0.1:8787/ws'] : ['wss://oyun.showbandgroup.az/ws', 'wss://showband-oyun.murad-f6f.workers.dev/ws'];
  let ai = 0;

  window.Net = function (role, onMsg, onStatus) {
    let ws = null, tries = 0, alive = false, pingT = null, queue = [];
    const self = { off: 0, rtt: 0, open: false };
    function connect() {
      let opened = false;
      try { ws = new WebSocket(APIS[ai % APIS.length] + '?role=' + role); } catch (x) { ai++; return setTimeout(connect, 500); }
      const guard = setTimeout(() => { if (!opened) { try { ws.close(); } catch (x) {} } }, 5000);
      ws.onopen = () => {
        opened = true; clearTimeout(guard);
        tries = 0; self.open = true; onStatus && onStatus(true);
        self.onopen && self.onopen();
        queue.splice(0).forEach((m) => ws.send(m));
        ping(); clearInterval(pingT); pingT = setInterval(ping, 15000);
      };
      ws.onmessage = (e) => {
        let m; try { m = JSON.parse(e.data); } catch (x) { return; }
        if (m.t === 'pong') {
          const rtt = performance.now() - m.c;
          if (!self.rtt || rtt < self.rtt * 1.5) { self.rtt = rtt; self.off = m.now + rtt / 2 - performance.now(); }
          return;
        }
        if (m.now && !self.rtt) self.off = m.now - performance.now();
        onMsg(m);
      };
      ws.onclose = () => {
        clearTimeout(guard); if (!opened) ai++;
        self.open = false; clearInterval(pingT); onStatus && onStatus(false);
        const wait = Math.min(4000, 300 * Math.pow(1.6, tries++));
        setTimeout(connect, wait);
      };
      ws.onerror = () => { try { ws.close(); } catch (x) {} };
    }
    function ping() { self.send({ t: 'ping', c: performance.now() }); }
    self.send = (o) => { const s = JSON.stringify(o); if (ws && ws.readyState === 1) ws.send(s); else queue.push(s); };
    self.now = () => performance.now() + self.off;   // serverin saatı (cihazın saatından asılı deyil)
    document.addEventListener('visibilitychange', () => { if (!document.hidden && ws && ws.readyState > 1) connect(); });
    connect();
    return self;
  };
})();
