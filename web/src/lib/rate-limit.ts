import { Ratelimit } from "@upstash/ratelimit";
import { Redis } from "@upstash/redis";

let tokenLimiter: Ratelimit | undefined;

function getTokenLimiter() {
  const url = process.env.UPSTASH_REDIS_REST_URL;
  const token = process.env.UPSTASH_REDIS_REST_TOKEN;

  if (!url || !token) {
    throw new Error("Upstash rate limiter is not configured.");
  }

  if (!tokenLimiter) {
    tokenLimiter = new Ratelimit({
      redis: new Redis({ url, token }),
      limiter: Ratelimit.slidingWindow(20, "10 m"),
      analytics: false,
      prefix: "aria:token",
    });
  }

  return tokenLimiter;
}

export async function limitTokenCreation(identifier: string) {
  return getTokenLimiter().limit(identifier);
}
