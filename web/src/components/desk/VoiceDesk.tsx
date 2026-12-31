"use client";

import { type AgentState, LiveKitRoom } from "@livekit/components-react";
import { Mic, MicOff, Phone, PhoneOff } from "lucide-react";
import { useCallback, useEffect, useState } from "react";

import { CallFeed } from "@/components/call/CallFeed";
import { HandoffPanel } from "@/components/call/HandoffPanel";
import { Transcript } from "@/components/call/Transcript";
import { useCall } from "@/hooks/useCall";
import { useRecordCall } from "@/hooks/useCallHistory";
import type { Handoff, Line, OrderInfo } from "@/lib/types";

import { CallHistory } from "./CallHistory";
import { OrderPanel } from "./OrderPanel";
import { SampleOrders } from "./SampleOrders";

import { useSettings } from "@/hooks/useSettings";
import { callView } from "@/lib/callState";

import { SettingsPanel } from "./SettingsPanel";

export function VoiceDesk() {
  const { connection, error, starting, start, end, fail } = useCall();
  const [agent, setAgent] = useState<AgentState>("disconnected");
  const [speaking, setSpeaking] = useState(false);
  const [lines, setLines] = useState<Line[]>([]);
  const [order, setOrder] = useState<OrderInfo | null>(null);
  const [handoff, setHandoff] = useState<Handoff | null>(null);
  const [seconds, setSeconds] = useState(0);
  const [history, setHistory] = useState(false);
  useRecordCall(connection !== null, { lines, order, handoff });

  const { settings, save } = useSettings();
  const failAgent = useCallback(
    () => fail("Aria unavailable", "Aria did not join. Check that the agent is running."),
    [fail],
  );

  const updateLines = useCallback((next: Line[]) => {
    setLines((old) => (JSON.stringify(old) === JSON.stringify(next) ? old : next));
  }, []);

  useEffect(() => {
    if (!connection) return;
    const timer = setInterval(() => setSeconds((value) => value + 1), 1000);
    return () => clearInterval(timer);
  }, [connection]);

  function startCall() {
    setLines([]);
    setOrder(null);
    setSeconds(0);
    setAgent("disconnected");
    void start(settings);
  }

  const ready = agent === "listening" || agent === "thinking" || agent === "speaking";
  const { link, status } = callView({
    failure: error?.title ?? null,
    handedOff: handoff !== null,
    starting,
    connected: connection !== null,
    agent,
    speaking,
    hasCall: lines.length > 0,
  });
  const active = !connection ? null : agent === "speaking" ? "aria" : speaking ? "customer" : null;
  const clock = `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
  const button = "flex items-center gap-2 rounded-lg px-5 py-2 font-medium disabled:opacity-50";

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 px-6 py-4">
        <div>
          <h1 className="text-lg font-semibold">Aria Voice Desk</h1>
          <p className="text-sm text-slate-400">Aura Skincare support</p>
        </div>
        <div className="flex items-center gap-3 text-sm">
          <button
            onClick={() => setHistory(!history)}
            className="rounded-lg border border-white/10 px-3 py-1 hover:bg-white/10"
          >
            {history ? "Back to live call" : "Call history"}
          </button>
          <p className="flex items-center gap-2 rounded-full border border-white/10 px-3 py-1">
            <span
              className={`size-2 rounded-full ${link === "Connected" ? "bg-emerald-400" : error ? "bg-red-400" : "bg-slate-500"}`}
              aria-hidden
            />
            {link}
          </p>
        </div>
      </header>

      {history && <CallHistory />}

      <div hidden={history}>
      <main className="mx-auto grid max-w-7xl gap-4 p-4 lg:grid-cols-[16rem_minmax(0,1fr)_18rem]">
        <SettingsPanel settings={settings} locked={connection !== null || starting} onChange={save} />
        <div className="order-first min-w-0 space-y-4 lg:order-none">
          {handoff && <HandoffPanel handoff={handoff} />}
          {error && <p role="alert" className="text-red-400">{error.message}</p>}
          <section className="rounded-xl border border-white/10 bg-white/5">
            <div className="flex items-center justify-between border-b border-white/10 p-4">
              <h2 className="font-semibold">Conversation · {clock}</h2>
              <p role="status" className="text-sm font-medium text-violet-300">{status}</p>
            </div>
            <Transcript lines={lines} active={active} />
          </section>

          {!handoff && (
            <div className="flex items-center justify-between rounded-xl border border-white/10 bg-white/5 p-4">
              <p className="flex items-center gap-2 text-sm text-slate-300">
                {connection && ready ? <Mic className="size-4" /> : <MicOff className="size-4" />}
                {connection && ready ? "Microphone on" : "Microphone off"}
              </p>
              {connection ? (
                <button onClick={end} className={`${button} bg-red-600`}>
                  <PhoneOff className="size-4" /> End Call
                </button>
              ) : (
                <button onClick={startCall} disabled={starting} className={`${button} bg-violet-600`}>
                  <Phone className="size-4" /> {starting ? "Starting…" : "Start Call"}
                </button>
              )}
            </div>
          )}
        </div>

        <aside className="space-y-4">
          <OrderPanel order={order} />
          <SampleOrders />
        </aside>
      </main>
      </div>

      {connection && (
        <LiveKitRoom
          serverUrl={connection.url}
          token={connection.token}
          connect
          audio
          onDisconnected={end}
          onError={() => fail("Connection error", "Check your network and try again.")}
          onMediaDeviceFailure={() => fail("Microphone blocked", "Allow microphone access and try again.")}
        >
          <CallFeed
            onState={setAgent}
            onSpeaking={setSpeaking}
            onLines={updateLines}
            onOrder={setOrder}
            onHandoff={setHandoff}
            onFinished={end}
            onFail={failAgent}
          />
        </LiveKitRoom>
      )}
    </div>
  );
}
