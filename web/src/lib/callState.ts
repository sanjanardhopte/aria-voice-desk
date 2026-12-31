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

export function callView(input: Input) {
  if (input.handedOff) {
    return {
      link: "Handoff prepared",
      status: "Human support integration required",
    };
  }

  if (input.failure) {
    return { link: "Unavailable", status: input.failure };
  }

  if (input.starting) {
    return { link: "Connecting", status: "Starting your call…" };
  }

  if (!input.connected) {
    return {
      link: "Offline",
      status: input.hasCall ? "Call ended" : "Ready to start",
    };
  }

  if (input.agent === "speaking") {
    return { link: "Connected", status: "Aria is speaking" };
  }

  if (input.agent === "thinking") {
    return { link: "Connected", status: "Aria is thinking" };
  }

  if (input.agent === "listening") {
    return {
      link: "Connected",
      status: input.speaking ? "Listening to you" : "Waiting for you",
    };
  }

  return { link: "Connected", status: "Waiting for Aria…" };
}
