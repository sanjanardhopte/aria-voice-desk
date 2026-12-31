import type { AgentState } from "@livekit/components-react";

type Input = {
  failure: string | null;
  handedOff: boolean;
  starting: boolean;
  connected: boolean;
  agent: AgentState;
  speaking: boolean;
  hasCall: boolean;
};

const ACTIVITY: Partial<Record<AgentState, string>> = {
  listening: "Waiting for you",
  thinking: "Thinking",
  speaking: "Aria is speaking",
};

export function callView(input: Input) {
  const { failure, handedOff, starting, connected, agent, speaking, hasCall } = input;
  if (handedOff) {
    return { link: connected ? "Connected" : "Call closed", status: "Handed to human support" };
  }
  if (failure) return { link: failure, status: "Call not active" };
  if (starting) return { link: "Connecting", status: "Starting call" };
  if (!connected) return { link: "Not connected", status: hasCall ? "Call ended" : "Ready to call" };

  const activity = agent === "listening" && speaking ? "Listening" : ACTIVITY[agent];
  if (!activity) return { link: "Connecting", status: "Waking Aria, this can take up to 20 seconds" };
  return { link: "Connected", status: activity };
}
