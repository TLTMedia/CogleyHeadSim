/**
 * Modular WebSocket Server & Static HTTP Server for Will Cogley Virtual Head
 * Bridges ARKit 52 sources (MediaPipe, Qwen-Omni, Python scripts) to the Virtual Head WebGL Viewer
 * and optional hardware bridges (Raspberry Pi Pico Serial).
 */

const http = require('http');
const fs = require('fs');
const path = require('path');
const { WebSocketServer, WebSocket } = require('ws');

const PORT = process.env.PORT || 8080;
const WEB_DIR = path.resolve(__dirname, '..', 'web');

// MIME types for static HTTP server
const MIME_TYPES = {
    '.html': 'text/html',
    '.js': 'application/javascript',
    '.css': 'text/css',
    '.json': 'application/json',
    '.glb': 'model/gltf-binary',
    '.gltf': 'model/gltf+json',
    '.bin': 'application/octet-stream',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.svg': 'image/svg+xml'
};

// 1. Static HTTP Server
const server = http.createServer((req, res) => {
    let reqPath = req.url.split('?')[0];
    if (reqPath === '/' || reqPath === '') reqPath = '/virtual_head.html';

    const safePath = path.normalize(reqPath).replace(/^(\.\.[\/\\])+/, '');
    const filePath = path.join(WEB_DIR, safePath);

    fs.stat(filePath, (err, stats) => {
        if (err || !stats.isFile()) {
            res.writeHead(404, { 'Content-Type': 'text/plain' });
            res.end(`404 Not Found: ${reqPath}`);
            return;
        }

        const ext = path.extname(filePath).toLowerCase();
        const contentType = MIME_TYPES[ext] || 'application/octet-stream';

        res.writeHead(200, {
            'Content-Type': contentType,
            'Access-Control-Allow-Origin': '*'
        });

        const stream = fs.createReadStream(filePath);
        stream.pipe(res);
    });
});

// 2. WebSocket Hub
const wss = new WebSocketServer({ server });

let clientCounter = 0;
const clients = new Map();
let packetsSent = 0;

wss.on('connection', (ws, req) => {
    const id = ++clientCounter;
    const ip = req.socket.remoteAddress;
    clients.set(ws, { id, ip, connectedAt: Date.now() });

    console.log(`[WebSocket] Client #${id} connected from ${ip} (Total clients: ${clients.size})`);

    // Send welcome packet
    ws.send(JSON.stringify({
        type: 'status',
        message: `Connected to Cogley Virtual Head Hub as Client #${id}`,
        activeClients: clients.size
    }));

    ws.on('message', (data, isBinary) => {
        packetsSent++;
        // Broadcast packet to all other connected clients
        for (const [client] of clients) {
            if (client !== ws && client.readyState === WebSocket.OPEN) {
                client.send(data, { binary: isBinary });
            }
        }
    });

    ws.on('close', () => {
        clients.delete(ws);
        console.log(`[WebSocket] Client #${id} disconnected (Remaining clients: ${clients.size})`);
    });

    ws.on('error', (err) => {
        console.error(`[WebSocket] Error on Client #${id}:`, err.message);
    });
});

// 3. Telemetry interval
setInterval(() => {
    if (clients.size > 0) {
        console.log(`[Hub Status] Active Clients: ${clients.size} | Packets Broadcast: ${packetsSent}`);
    }
}, 5000);

server.listen(PORT, () => {
    console.log(`=======================================================`);
    console.log(`  Will Cogley Virtual Head Server Running!`);
    console.log(`  - Web Viewer:        http://localhost:${PORT}/virtual_head.html`);
    console.log(`  - MediaPipe Sender:  http://localhost:${PORT}/mediapipe_sender.html`);
    console.log(`  - WebSocket Endpoint: ws://localhost:${PORT}`);
    console.log(`=======================================================`);
});
