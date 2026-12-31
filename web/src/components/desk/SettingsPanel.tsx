import { RotateCcw, SlidersHorizontal } from "lucide-react";

import { DEFAULTS, type Settings } from "@/hooks/useSettings";

const CHOICES = [
  ["tone", "Tone", ["friendly", "formal", "empathetic"]],
  ["voice", "Voice", ["priya", "ritu"]],
  ["language", "Language", ["auto", "english", "hindi", "hinglish"]],
  ["reply_length", "Reply length", ["short", "detailed"]],
] as const;

type Props = {
  settings: Settings;
  locked: boolean;
  live: boolean;
  livePending: boolean;
  liveMessage: string;
  onChange: (next: Settings) => void;
};

export function SettingsPanel({
  settings,
  locked,
  live,
  livePending,
  liveMessage,
  onChange,
}: Props) {
  const field =
    "mt-2 w-full rounded-lg border border-stone-200 bg-white px-3 py-2.5 text-sm capitalize text-stone-800 outline-none transition focus:border-teal-700 focus:ring-2 focus:ring-teal-700/10 disabled:bg-stone-100";

  const set = (key: keyof Settings, value: string | number) =>
    onChange({ ...settings, [key]: value });

  const liveDisabled = livePending || (locked && !live);

  return (
    <fieldset className="min-w-0 self-start rounded-2xl border border-stone-200 bg-white p-5 text-stone-800 shadow-sm">
      <div className="flex items-center gap-2">
        <SlidersHorizontal className="size-4 text-teal-800" aria-hidden />
        <h2 className="text-sm font-semibold tracking-tight">Agent configuration</h2>
      </div>

      <p className="mt-2 text-xs leading-5 text-stone-500">
        {live
          ? "Speed and tone can be changed during this call. Other settings apply to the next call."
          : locked
            ? "Settings are unavailable while the call is starting."
            : "Changes are saved in this browser and applied to the next call."}
      </p>

      {liveMessage && (
        <p role="status" aria-live="polite" className="mt-2 text-xs leading-5 text-teal-800">
          {liveMessage}
        </p>
      )}

      <div className="mt-5 space-y-5">
        <label className="block text-sm font-medium text-stone-700">
          Speaking speed
          <span className="float-right font-mono text-xs text-stone-500">
            {settings.speed.toFixed(1)}×
          </span>
          <input
            type="range"
            min={0.7}
            max={1.3}
            step={0.1}
            value={settings.speed}
            disabled={liveDisabled}
            onChange={(event) => set("speed", Number(event.target.value))}
            className="mt-3 w-full accent-teal-800 disabled:opacity-50"
          />
          <span className="mt-1 flex justify-between text-[11px] font-normal text-stone-400">
            <span>Slower · 0.7×</span>
            <span>Faster · 1.3×</span>
          </span>
        </label>

        {CHOICES.map(([key, label, options]) => (
          <label key={key} className="block text-sm font-medium text-stone-700">
            {label}
            <select
              value={settings[key]}
              disabled={key === "tone" ? liveDisabled : locked}
              onChange={(event) => set(key, event.target.value)}
              className={field}
            >
              {options.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </label>
        ))}

        <label className="block text-sm font-medium text-stone-700">
          Manager instructions
          <textarea
            rows={4}
            maxLength={500}
            value={settings.custom_instructions}
            disabled={locked}
            onChange={(event) => set("custom_instructions", event.target.value)}
            placeholder="Add guidance for Aria…"
            className={`${field} resize-y normal-case`}
          />
          <span className="mt-1 block text-right text-[11px] font-normal text-stone-400">
            {settings.custom_instructions.length}/500
          </span>
          <span className="mt-2 block text-xs font-normal leading-5 text-stone-500">
            Company policies and safety rules take priority over these instructions.
          </span>
        </label>
      </div>

      <button
        type="button"
        onClick={() => onChange(DEFAULTS)}
        disabled={locked || livePending}
        className="mt-5 inline-flex items-center gap-2 text-sm font-medium text-teal-800 hover:text-teal-950 disabled:cursor-not-allowed disabled:opacity-50"
      >
        <RotateCcw className="size-3.5" aria-hidden />
        Reset defaults
      </button>
    </fieldset>
  );
}
