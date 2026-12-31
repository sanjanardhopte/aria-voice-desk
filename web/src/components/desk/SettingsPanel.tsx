import { DEFAULTS, type Settings } from "@/hooks/useSettings";

const CHOICES = [
  ["tone", "Tone", ["friendly", "formal", "empathetic"]],
  ["voice", "Voice", ["priya", "ritu"]],
  ["language", "Language", ["auto", "english", "hindi", "hinglish"]],
  ["reply_length", "Reply length", ["short", "detailed"]],
] as const;

type Props = { settings: Settings; locked: boolean; onChange: (next: Settings) => void };

export function SettingsPanel({ settings, locked, onChange }: Props) {
  const field = "mt-1 w-full rounded-md border border-white/10 bg-slate-900 p-2 capitalize";
  const set = (key: keyof Settings, value: string | number) =>
    onChange({ ...settings, [key]: value });

  return (
    <fieldset
        disabled={locked}
        title={locked ? "Settings are locked during a call" : undefined}
        className="min-w-0 self-start space-y-3 rounded-xl border border-white/10 bg-white/5 p-4 text-sm disabled:opacity-60 [&:disabled_*]:cursor-not-allowed"
        >
      <h2 className="text-base font-semibold">Voice settings</h2>
      <p className="text-slate-400">{locked ? "Locked during a call." : "Applies from next call."}</p>
      <label className="block">
        Speed {settings.speed.toFixed(1)}×
        <input
          type="range" min={0.7} max={1.3} step={0.1} value={settings.speed}
          onChange={(event) => set("speed", Number(event.target.value))}
          className="w-full accent-violet-500"
        />
      </label>
      {CHOICES.map(([key, label, options]) => (
        <label key={key} className="block">
          {label}
          <select value={settings[key]} onChange={(e) => set(key, e.target.value)} className={field}>
            {options.map((option) => <option key={option}>{option}</option>)}
          </select>
        </label>
      ))}
      <label className="block">
        Custom instructions
        <textarea
          rows={3} maxLength={500} value={settings.custom_instructions}
          onChange={(event) => set("custom_instructions", event.target.value)}
          className={`${field} normal-case`}
        />
      </label>
      <button onClick={() => onChange(DEFAULTS)} className="text-violet-300 underline">
        Reset to default
      </button>
    </fieldset>
  );
}
