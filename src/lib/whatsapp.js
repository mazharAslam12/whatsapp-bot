const {
    default: makeWASocket,
    useMultiFileAuthState,
    fetchLatestBaileysVersion,
    DisconnectReason,
    Browsers,
    makeCacheableSignalKeyStore,
} = require("@whiskeysockets/baileys");
const Pino = require("pino");
const qrcodeTerm = require("qrcode-terminal");
const QRCode = require("qrcode");
const path = require("path");
const fs = require("fs");

async function connectToWhatsApp(authPath = "auth") {
    const { state, saveCreds } = await useMultiFileAuthState(authPath);
    const { version } = await fetchLatestBaileysVersion();

    const sock = makeWASocket({
        version,
        auth: {
            creds: state.creds,
            // Use cacheable signal key store to reduce session conflicts
            keys: makeCacheableSignalKeyStore(state.keys, Pino({ level: "silent" })),
        },
        logger: Pino({ level: "silent" }),

        // ── STABLE SESSION CONFIG (prevents 440 conflicts) ──
        // Use desktop browser fingerprint — most stable, least replaced
        browser: Browsers.macOS("Desktop"),

        // Don't compete with phone for "online" status
        markOnlineOnConnect: false,

        // Disable full history sync — reduces session replacement triggers
        syncFullHistory: false,

        // Keep connection alive aggressively
        keepAliveIntervalMs: 10_000,

        // Don't generate link previews — reduces server load & session stress
        generateHighQualityLinkPreview: false,

        // Retry messages on decryption failure instead of crashing
        retryRequestDelayMs: 250,

        // Don't emit events for messages we send ourselves
        emitOwnEvents: false,

        // Increase connection timeout
        connectTimeoutMs: 60_000,

        // Don't load all messages at startup
        getMessage: async () => undefined,
    });

    sock.ev.on("creds.update", saveCreds);

    // Only handle QR and basic logging here
    sock.ev.on("connection.update", async (update) => {
        const { connection, qr } = update;

        if (qr) {
            console.log("\n📱 [SYSTEM] NEW QR CODE DETECTED!");
            console.log("👉 Terminal View:");
            qrcodeTerm.generate(qr, { small: true });

            try {
                const qrDir = path.join(process.cwd(), "user_files");
                if (!fs.existsSync(qrDir)) {
                    fs.mkdirSync(qrDir, { recursive: true });
                }
                const qrPath = path.join(qrDir, "login-qr.png");
                await QRCode.toFile(qrPath, qr, {
                    color: { dark: "#000000", light: "#ffffff" },
                    width: 500,
                });
                console.log("📸 [SYSTEM] QR saved → user_files/login-qr.png");
                console.log(`🔗 [SYSTEM] Browser QR: http://localhost:${process.env.PORT || 3000}/qr`);
            } catch (err) {
                console.error("❌ [SYSTEM] QR image failed:", err.message);
            }
        }

        if (connection === "open") {
            console.log("🚀 [SYSTEM] WhatsApp Bot is ONLINE and ready!");
        }

        if (connection === "close") {
            const statusCode =
                update.lastDisconnect?.error?.output?.statusCode ||
                update.lastDisconnect?.error?.statusCode;
            console.log("⚠️ [SYSTEM] Connection closed. Reason ID:", statusCode);
        }
    });

    return sock;
}

module.exports = { connectToWhatsApp };
