// Lokalny serwer Bomby Słownej: serwuje stronę i przekazuje wiadomości gry (WebSocket).
// Uruchom: node server.js   (albo kliknij start-serwer.bat)
const http = require("http");
const fs = require("fs");
const path = require("path");
const os = require("os");
const { WebSocketServer } = require("ws");

const PORT = +process.env.PORT || 3000;
const ROOT = __dirname;
const TYPES = { ".html":"text/html; charset=utf-8", ".js":"application/javascript; charset=utf-8", ".css":"text/css", ".png":"image/png", ".ico":"image/x-icon", ".md":"text/plain; charset=utf-8", ".txt":"text/plain; charset=utf-8" };

const server = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split("?")[0]);
  if (p === "/") p = "/index.html";
  if (p === "/lan.js") { res.writeHead(200, {"Content-Type":TYPES[".js"], "Cache-Control":"no-store"}); return res.end("window.BP_LAN=true;"); }
  const file = path.join(ROOT, path.normalize(p));
  if (!file.startsWith(ROOT) || file.includes("node_modules") || !/^\/(index\.html|words\/[a-z]{2}\.js|words\/[a-z]{2}\/\d{1,4}\.txt)$/.test(p)) { res.writeHead(404); return res.end("404"); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end("404"); }
    res.writeHead(200, {"Content-Type": TYPES[path.extname(file)] || "application/octet-stream", "Cache-Control": p==="/index.html" ? "no-store" : "max-age=3600"});
    res.end(data);
  });
});

// prosty pub/sub: {sub:"temat"} zapisuje, {pub:"temat", d:"..."} wysyła do subskrybentów
const topics = new Map(); // temat -> Set(ws)
const wss = new WebSocketServer({ server, path: "/ws", maxPayload: 64 * 1024 });
wss.on("connection", ws => {
  ws.subs = new Set();
  ws.on("message", raw => {
    let x; try { x = JSON.parse(raw.toString()); } catch { return; }
    if (typeof x.sub === "string" && x.sub.length < 200) {
      if (!topics.has(x.sub)) topics.set(x.sub, new Set());
      topics.get(x.sub).add(ws); ws.subs.add(x.sub);
    } else if (typeof x.pub === "string" && typeof x.d === "string") {
      const set = topics.get(x.pub); if (!set) return;
      const out = JSON.stringify({ t: x.pub, d: x.d });
      for (const c of set) if (c.readyState === 1) c.send(out);
    }
  });
  ws.on("close", () => {
    for (const t of ws.subs) { const s = topics.get(t); if (s) { s.delete(ws); if (!s.size) topics.delete(t); } }
  });
});

server.listen(PORT, "0.0.0.0", () => {
  const ips = Object.values(os.networkInterfaces()).flat().filter(i => i && i.family === "IPv4" && !i.internal).map(i => i.address);
  console.log("\n  💣 Bomba Słowna działa!\n");
  console.log("  Na tym komputerze:   http://localhost:" + PORT);
  for (const ip of ips) console.log("  W tej samej sieci:   http://" + ip + ":" + PORT);
  console.log("\n  Nie zamykaj tego okna podczas gry.\n");
});
