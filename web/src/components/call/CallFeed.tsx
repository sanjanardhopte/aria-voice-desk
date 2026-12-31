
"use client";

import {
  type AgentState,
  RoomAudioRenderer,
  useIsSpeaking,
  useLocalParticipant,
  useTranscriptions,
  useVoiceAssistant,
} from "@livekit/components-react";
import { useEffect } from "react";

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
  const { onState, onSpeaking, onLines, onOrder, onHandoff, onFinished, onFail } = props;
  const { state, agentAttributes } = useVoiceAssistant();
  const { localParticipant } = useLocalParticipant();
  const speaking = useIsSpeaking(localParticipant);
  const transcriptions = useTranscriptions();
  const order = agentAttributes?.order;
  const handoff = agentAttributes?.handoff;
  const ready = state === "listening" || state === "thinking" || state === "speaking";

  useEffect(() => onState(state), [state, onState]);
  useEffect(() => onSpeaking(speaking), [speaking, onSpeaking]);

  useEffect(() => {
    if (!transcriptions.length) return;
    const lines: Line[] = transcriptions.map((entry) => ({
      id: entry.streamInfo.attributes?.["lk.segment_id"] ?? entry.streamInfo.id,
      speaker: entry.participantInfo.identity.startsWith("caller-") ? "customer" : "aria",
      text: entry.text,
      at: entry.streamInfo.timestamp,
    }));
    onLines([...new Map(lines.map((line) => [line.id, line])).values()]);
  }, [transcriptions, onLines]);

  useEffect(() => {
    if (order) onOrder(JSON.parse(order));
  }, [order, onOrder]);

  useEffect(() => {
    if (!handoff) return;
    onHandoff(JSON.parse(handoff));
    void localParticipant.setMicrophoneEnabled(false);
    const timer = setTimeout(onFinished, 12000);
    return () => clearTimeout(timer);
  }, [handoff, localParticipant, onHandoff, onFinished]);

  useEffect(() => {
    if (ready) return;
    const timer = setTimeout(() => onFail("Aria did not respond. Please try again."), 45000);
    return () => clearTimeout(timer);
  }, [ready, onFail]);

  return <RoomAudioRenderer />;
}
