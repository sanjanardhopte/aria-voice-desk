"use client";

import {
  type AgentState,
  RoomAudioRenderer,
  useIsSpeaking,
  useLocalParticipant,
  useTranscriptions,
  useVoiceAssistant,
} from "@livekit/components-react";
import { useEffect, useRef } from "react";

import type { Handoff, Line, OrderInfo } from "@/lib/types";

type Props = {
  onState: (state: AgentState) => void;
  onSpeaking: (speaking: boolean) => void;
  onLines: (lines: Line[]) => void;
  onOrder: (order: OrderInfo) => void;
  onHandoff: (handoff: Handoff) => void;
  onFinished: () => void;
  onFail: (message: string) => void;
};

export function CallFeed(props: Props) {
  const {
    onState,
    onSpeaking,
    onLines,
    onOrder,
    onHandoff,
    onFinished,
    onFail,
  } = props;

  const { state, agentAttributes } = useVoiceAssistant();
  const { localParticipant } = useLocalParticipant();
  const speaking = useIsSpeaking(localParticipant);
  const transcriptions = useTranscriptions();
  const handoffEvent = useRef<Line | null>(null);

  const order = agentAttributes?.order;
  const handoff = agentAttributes?.handoff;
  const ready =
    state === "listening" || state === "thinking" || state === "speaking";

  useEffect(() => onState(state), [state, onState]);
  useEffect(() => onSpeaking(speaking), [speaking, onSpeaking]);

  useEffect(() => {
    if (!transcriptions.length) return;

    const lines: Line[] = transcriptions.map((entry) => ({
      id: entry.streamInfo.attributes?.["lk.segment_id"] ?? entry.streamInfo.id,
      speaker: entry.participantInfo.identity.startsWith("caller-")
        ? "customer"
        : "aria",
      text: entry.text,
      at: entry.streamInfo.timestamp,
    }));

    const unique = [...new Map(lines.map((line) => [line.id, line])).values()];
    onLines(handoffEvent.current ? [...unique, handoffEvent.current] : unique);
  }, [transcriptions, onLines]);

  useEffect(() => {
    if (!order) return;

    try {
      onOrder(JSON.parse(order) as OrderInfo);
    } catch {
      onFail("Aria sent an invalid order update. Please check the call logs.");
    }
  }, [order, onOrder, onFail]);

  useEffect(() => {
    if (!handoff) return;

    try {
      const parsed = JSON.parse(handoff) as Partial<Handoff>;

      if (
        typeof parsed.reason !== "string" ||
        typeof parsed.summary !== "string"
      ) {
        throw new Error("Invalid handoff payload");
      }

      handoffEvent.current = {
        id: "handoff-prepared",
        speaker: "system",
        text: "Human support handoff prepared. Live agent connection is not available in this demo.",
        at: Date.now(),
      };

      onHandoff({
        reason: parsed.reason,
        summary: parsed.summary,
        customer: parsed.customer ?? null,
        order_id: parsed.order_id ?? null,
        customer_verified: parsed.customer_verified === true,
      });

      // Keep the handoff event visible alongside the conversation transcript.
      // The demo has no staffed support queue. Stop accepting customer audio
      // and close this voice session after Aria has had time to speak.
      void localParticipant.setMicrophoneEnabled(false);
      const timer = window.setTimeout(onFinished, 12000);
      return () => window.clearTimeout(timer);
    } catch {
      onFail("The support handoff could not be displayed. Please end the call.");
    }
  }, [handoff, localParticipant, onHandoff, onFinished, onFail]);

  useEffect(() => {
    if (ready) return;

    const timer = window.setTimeout(
      () => onFail("Aria did not respond. Please try starting the call again."),
      45000,
    );

    return () => window.clearTimeout(timer);
  }, [ready, onFail]);

  return <RoomAudioRenderer />;
}
