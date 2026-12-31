import {
  AccessToken,
  RoomAgentDispatch,
  RoomConfiguration,
} from "livekit-server-sdk";
import { limitTokenCreation } from "@/lib/rate-limit";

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

  // Reject cross-origin browser requests.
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

  // Vercel sets x-real-ip to the visitor's public IP.
  // Local development uses one shared local identifier.
  const clientIp =
    request.headers.get("x-real-ip")?.trim() ||
    (process.env.NODE_ENV !== "production" ? "127.0.0.1" : null);

  if (!clientIp) {
    return Response.json(
      { error: "Unable to identify request source." },
      { status: 503, headers: { "Cache-Control": "no-store" } },
    );
  }

  // Fail closed: do not issue a LiveKit token if Redis is unavailable.
  try {
    const result = await limitTokenCreation(clientIp);

    if (!result.success) {
      const retryAfter = Math.max(
        1,
        Math.ceil((result.reset - Date.now()) / 1000),
      );

      return Response.json(
        { error: "Too many call requests. Please try again later." },
        {
          status: 429,
          headers: {
            "Cache-Control": "no-store",
            "Retry-After": String(retryAfter),
            "X-RateLimit-Limit": String(result.limit),
            "X-RateLimit-Remaining": "0",
          },
        },
      );
    }
  } catch (error) {
    console.error("Token rate limiter unavailable:", error);

    return Response.json(
      { error: "Voice service is temporarily unavailable." },
      { status: 503, headers: { "Cache-Control": "no-store" } },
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
