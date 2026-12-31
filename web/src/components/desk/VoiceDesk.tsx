"use client";

import { type AgentState, LiveKitRoom } from "@livekit/components-react";
import { Activity, Clock3, Headphones, Mic, MicOff, Phone, PhoneOff } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";

import { CallFeed } from "@/components/call/CallFeed";
import { HandoffPanel } from "@/components/call/HandoffPanel";
import { Transcript } from "@/components/call/Transcript";
import { useCall } from "@/hooks/useCall";
import { useRecordCall } from "@/hooks/useCallHistory";
import type { Handoff, Line, OrderInfo } from "@/lib/types";
import { callView } from "@/lib/callState";

import { useSettings, type Settings } from "@/hooks/useSettings";
import { CallHistory } from "./CallHistory";
import { OrderPanel } from "./OrderPanel";
import { SampleOrders } from "./SampleOrders";
import { SettingsPanel } from "./SettingsPanel";

type LiveSettingsRequest = {
  id: number;
  speed: number;
  tone: Settings["tone"];
};

export function VoiceDesk() {
  const { connection, error, starting, start, end, fail } = useCall();
  const [agent, setAgent] = useState<AgentState>("disconnected");
  const [speaking, setSpeaking] = useState(false);
  const [lines, setLines] = useState<Line[]>([]);
  const [order, setOrder] = useState<OrderInfo | null>(null);
  const [handoff, setHandoff] = useState<Handoff | null>(null);
  const [seconds, setSeconds] = useState(0);
  const [history, setHistory] = useState(false);
  const [latency, setLatency] = useState("");
  const [reset, setReset] = useState(0);

  const { settings, save } = useSettings();
  const [liveSettingsRequest, setLiveSettingsRequest] = useState<LiveSettingsRequest | null>(null);
  const [liveSettingsPending, setLiveSettingsPending] = useState(false);
  const [liveSettingsMessage, setLiveSettingsMessage] = useState("");
  const liveSettingsId = useRef(0);
  useRecordCall(connection !== null, { lines, order, handoff });

  const failAgent = useCallback(
    () => fail("Aria unavailable", "Aria did not join. Check that the voice agent is running."),
    [fail],
  );

  const updateLines = useCallback((next: Line[]) => {
    setLines((old) => (JSON.stringify(old) === JSON.stringify(next) ? old : next));
  }, []);

  const updateHandoff = useCallback((next: Handoff) => {
    setHandoff(next);
    setLines((old) =>
      old.some((line) => line.id === "handoff-prepared")
        ? old
        : [
            ...old,
            {
              id: "handoff-prepared",
              speaker: "system",
              text: "Human support handoff prepared. Live agent connection is not available in this demo.",
              at: Date.now(),
            },
          ],
    );
  }, []);

  const handleSettingsChange = useCallback(
    (next: Settings) => {
      if (!connection) {
        save(next);
        return;
      }

      if (liveSettingsPending) return;

      const request = {
        id: ++liveSettingsId.current,
        speed: next.speed,
        tone: next.tone,
      };

      setLiveSettingsMessage("Applying live settings…");
      setLiveSettingsPending(true);
      setLiveSettingsRequest(request);
    },
    [connection, liveSettingsPending, save],
  );

  const handleLiveSettingsResult = useCallback(
    (id: number, ok: boolean, message: string) => {
      setLiveSettingsRequest((current) => {
        if (!current || current.id !== id) return current;

        if (ok) {
          save({
            ...settings,
            speed: current.speed,
            tone: current.tone,
          });
        }

        setLiveSettingsMessage(message);
        setLiveSettingsPending(false);
        return null;
      });
    },
    [save, settings],
  );

  useEffect(() => {
    if (!connection) return;
    const timer = window.setInterval(() => setSeconds((value) => value + 1), 1000);
    return () => window.clearInterval(timer);
  }, [connection]);

  const startCall = useCallback(() => {
    if (starting) return;

    setLines([]);

    setOrder(null);
    setHandoff(null);
    setSeconds(0);
    setLatency("");
    setSpeaking(false);
    setAgent("disconnected");
    void start(settings);
  }, [settings, start, starting]);

  const ready =
    agent === "listening" || agent === "thinking" || agent === "speaking";

  const { link, status } = callView({
    failure: error?.title ?? null,
    handedOff: handoff !== null,
    starting,
    connected: connection !== null,
    agent,
    speaking,
    hasCall: lines.length > 0,
  });

  const active = !connection
    ? null
    : agent === "speaking"
      ? "aria"
      : speaking
        ? "customer"
        : null;

  const clock = `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(
    seconds % 60,
  ).padStart(2, "0")}`;

  return (
    <div className="min-h-screen bg-[#f5f4ef] text-stone-800">
      <header className="border-b border-stone-200 bg-white">
        <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-[#e9f3ef] text-teal-900">
              <Headphones className="size-5" aria-hidden />
            </div>
            <div>
              <p className="text-base font-semibold tracking-tight text-stone-900">
                Aria Voice Desk
              </p>
              <p className="text-xs text-stone-500">
                Aura Skincare · Customer support operations
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 rounded-full border border-stone-200 bg-stone-50 px-3 py-2 text-xs font-medium text-stone-600">
              <span
                className={`size-2 rounded-full ${
                  connection
                    ? "bg-emerald-600"
                    : handoff
                      ? "bg-amber-600"
                      : error
                        ? "bg-red-600"
                        : "bg-stone-400"
                }`}
                aria-hidden
              />
              {link}
            </div>
            <button
              type="button"
              onClick={() => setHistory((value) => !value)}
              className="rounded-lg border border-stone-200 bg-white px-3.5 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
            >
              {history ? "Return to desk" : "Call history"}
            </button>
          </div>
        </div>
      </header>

      {history ? (
        <main className="mx-auto max-w-[1500px] px-4 py-6 sm:px-6 lg:px-8">
          <CallHistory />
        </main>
      ) : (
        <main className="mx-auto grid max-w-[1600px] gap-5 px-4 py-5 sm:px-6 lg:grid-cols-[17rem_minmax(0,1fr)_19rem] lg:px-8">
          <aside className="min-w-0">
            <SettingsPanel
              settings={settings}
              locked={connection !== null || starting}
              live={connection !== null}
              livePending={liveSettingsPending}
              liveMessage={liveSettingsMessage}
              onChange={handleSettingsChange}
            />
          </aside>

          <section className="min-w-0 space-y-4">
            {handoff && <HandoffPanel handoff={handoff} />}

            {error && (
              <div
                role="alert"
                className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800"
              >
                <p className="font-semibold">{error.title}</p>
                <p className="mt-1">{error.message}</p>
              </div>
            )}

            <section className="overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-stone-200 px-4 py-4 sm:px-6">
                <div>
                  <h2 className="text-sm font-semibold text-stone-900">
                    Live conversation
                  </h2>
                  <p className="mt-1 text-xs text-stone-500">
                    Customer and assistant transcript
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <span className="flex items-center gap-1.5 text-xs tabular-nums text-stone-500">
                    <Clock3 className="size-3.5" aria-hidden />
                    {clock}{latency && ` · last reply ${latency}s`}
                  </span>
                  <span
                    role="status"
                    className="flex items-center gap-1.5 rounded-full bg-[#e9f3ef] px-3 py-1.5 text-xs font-semibold text-[#17443b]"
                  >
                    <Activity className="size-3.5" aria-hidden />
                    {status}
                  </span>
                </div>
              </div>

              <Transcript lines={lines} active={active} />

              <div className="flex flex-wrap items-center justify-between gap-3 border-t border-stone-200 bg-[#fbfaf7] px-4 py-4 sm:px-6">
                <p className="flex items-center gap-2 text-xs text-stone-500">
                  {connection && ready && !handoff ? (
                    <Mic className="size-4 text-teal-800" aria-hidden />
                  ) : (
                    <MicOff className="size-4 text-stone-400" aria-hidden />
                  )}
                  {handoff
                    ? "Microphone disabled for this handoff"
                    : connection && ready
                      ? "Microphone active"
                      : connection
                        ? "Waiting for the voice agent"
                        : "Microphone inactive"}
                </p>

                {!handoff &&
                  (connection ? (
                    <button
                      type="button"
                      onClick={end}
                      className="inline-flex items-center gap-2 rounded-lg bg-[#8b3430] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[#702923]"
                    >
                      <PhoneOff className="size-4" aria-hidden />
                      End call
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={startCall}
                      disabled={starting}
                      className="inline-flex items-center gap-2 rounded-lg bg-teal-800 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-teal-900 disabled:cursor-wait disabled:opacity-60"
                    >
                      <Phone className="size-4" aria-hidden />
                      {starting ? "Starting call…" : "Start a call"}
                    </button>
                  ))}

                {handoff && !connection && (
                  <button
                    type="button"
                    onClick={startCall}
                    disabled={starting}
                    className="rounded-lg border border-stone-300 bg-white px-4 py-2.5 text-sm font-semibold text-stone-700 transition hover:bg-stone-50 disabled:opacity-60"
                  >
                    Start a new demo call
                  </button>
                )}
              </div>
            </section>
          </section>

          <aside className="min-w-0 space-y-4">
            <OrderPanel order={order} />
            <SampleOrders />
            <button
              type="button"
              onClick={() => setReset((value) => value + 1)}
              disabled={!connection || !ready}
              className="w-full rounded-lg border border-stone-300 bg-white p-2 text-sm disabled:opacity-50"
            >
              Reset demo data (during a call)
            </button>
          </aside>
        </main>
      )}

      {connection && (
        <LiveKitRoom
          serverUrl={connection.url}
          token={connection.token}
          connect
          audio
          onDisconnected={end}
          onError={() =>
            fail("Connection error", "Check your network and try again.")
          }
          onMediaDeviceFailure={() =>
            fail("Microphone blocked", "Allow microphone access and try again.")
          }
        >
          <CallFeed
            onState={setAgent}
            onSpeaking={setSpeaking}
            onLines={updateLines}
            onOrder={setOrder}
            onHandoff={updateHandoff}
            onFinished={end}
            onFail={failAgent}
            onLatency={setLatency}
            reset={reset}
            liveSettingsRequest={liveSettingsRequest}
            onLiveSettingsResult={handleLiveSettingsResult}
          />
        </LiveKitRoom>
      )}
    </div>
  );
}
