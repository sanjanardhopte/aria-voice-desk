import { AccessToken, RoomAgentDispatch, RoomConfiguration } from "livekit-server-sdk";

const ALLOWED = {
  tone: ["friendly", "formal", "empathetic"],
  voice: ["priya", "ritu"],
  language: ["auto", "english", "hindi", "hinglish"],
  reply_length: ["short", "detailed"],
} as const;

function safeSettings(value: unknown) {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    return {};
  }

  const input = value as Record<string, unknown>;
  const speed =
    typeof input.speed === "number" && Number.isFinite(input.speed)
      ? Math.min(1.3, Math.max(0.7, input.speed))
      : 1;

  function choice<K extends keyof typeof ALLOWED>(key: K) {
    const candidate = input[key];
    return ALLOWED[key].includes(candidate as never)
      ? candidate
      : undefined;
  }

  return {
    speed,
    tone: choice("tone"),
    voice: choice("voice"),
    language: choice("language"),
    reply_length: choice("reply_length"),
    custom_instructions:
      typeof input.custom_instructions === "string"
        ? input.custom_instructions.slice(0, 500)
        : "",
  };
}

export async function POST(request: Request) {
  const { LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET } = process.env;

  if (!LIVEKIT_URL || !LIVEKIT_API_KEY || !LIVEKIT_API_SECRET) {
    return Response.json(
      { error: "Voice service is not configured." },
      { status: 503, headers: { "Cache-Control": "no-store" } },
    );
  }

  // Reject cross-origin browser requests. Requests without Origin remain
  // possible for server-side health checks and trusted internal callers.
  const origin = request.headers.get("origin");
  if (origin && origin !== new URL(request.url).origin) {
    return Response.json(
      { error: "Request origin is not allowed." },
      { status: 403, headers: { "Cache-Control": "no-store" } },
    );
  }

  let body: unknown;
  try {
    const raw = await request.text();
    if (raw.length > 4096) {
      return Response.json(
        { error: "Settings payload is too large." },
        { status: 413, headers: { "Cache-Control": "no-store" } },
      );
    }
    body = JSON.parse(raw || "{}");
  } catch {
    return Response.json(
      { error: "Invalid request body." },
      { status: 400, headers: { "Cache-Control": "no-store" } },
    );
  }

  const metadata = JSON.stringify(safeSettings(body));
  const roomName = `call-${crypto.randomUUID()}`;

  const token = new AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET, {
    identity: `caller-${crypto.randomUUID()}`,
    ttl: "15m",
  });

  token.addGrant({ room: roomName, roomJoin: true });
  token.roomConfig = new RoomConfiguration({
    agents: [new RoomAgentDispatch({ agentName: "aria", metadata })],
  });

  return Response.json(
    { url: LIVEKIT_URL, token: await token.toJwt() },
    { headers: { "Cache-Control": "no-store" } },
  );
}
