const { getAiEnabled } = require('../src/services/web');
const { mazharAiReply } = require('../src/services/ai');

function sendJson(res, statusCode, payload) {
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.statusCode = statusCode;
  res.end(JSON.stringify(payload));
}

module.exports = async function handler(req, res) {
  if (req.method === 'OPTIONS') {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
    res.statusCode = 204;
    res.end();
    return;
  }

  const url = req.url || '/';
  const pathname = url.split('?')[0];

  if (pathname === '/' || pathname === '/health' || pathname === '/healthz') {
    sendJson(res, 200, {
      ok: true,
      connected: false,
      aiEnabled: getAiEnabled(),
      mode: 'vercel',
      message: 'Backend handler is alive.'
    });
    return;
  }

  if (pathname === '/status') {
    sendJson(res, 200, { ok: true, connected: false, aiEnabled: getAiEnabled(), mode: 'vercel' });
    return;
  }

  if (req.method === 'POST' && pathname === '/ai-reply') {
    try {
      const body = await new Promise((resolve, reject) => {
        if (req.body && typeof req.body === 'object') {
          resolve(req.body);
          return;
        }
        const chunks = [];
        req.on('data', chunk => chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk)));
        req.on('end', () => {
          try {
            const raw = Buffer.concat(chunks).toString('utf8').trim();
            if (!raw) {
              resolve({});
              return;
            }
            resolve(JSON.parse(raw));
          } catch (err) {
            reject(err);
          }
        });
        req.on('error', reject);
      });

      const reply = await mazharAiReply(body.prompt || '', body.sender || 'dashboard', body.pushName || 'Mazhar');
      sendJson(res, 200, { success: true, reply });
      return;
    } catch (e) {
      sendJson(res, 500, { error: e.message });
      return;
    }
  }

  sendJson(res, 404, { error: 'Not found in Vercel handler', mode: 'vercel' });
};
