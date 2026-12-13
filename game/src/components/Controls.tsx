import type { ReactNode } from 'react';

interface SliderProps {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  unit?: string;
  digits?: number;
  hint?: string;
  onChange: (value: number) => void;
}

export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  unit = '',
  digits = 0,
  hint,
  onChange,
}: SliderProps) {
  return (
    <label className="control">
      <span className="control-head">
        <span>{label}</span>
        <span className="control-value">
          {value.toLocaleString(undefined, {
            maximumFractionDigits: digits,
            minimumFractionDigits: digits,
          })}
          {unit ? ` ${unit}` : ''}
        </span>
      </span>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
      />
      {hint ? <span className="control-hint">{hint}</span> : null}
    </label>
  );
}

interface SelectProps<T extends string> {
  label: string;
  value: T;
  options: Array<{ value: T; label: string }>;
  hint?: string;
  onChange: (value: T) => void;
}

export function Select<T extends string>({
  label,
  value,
  options,
  hint,
  onChange,
}: SelectProps<T>) {
  return (
    <label className="control">
      <span className="control-head">
        <span>{label}</span>
      </span>
      <select value={value} onChange={(event) => onChange(event.target.value as T)}>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      {hint ? <span className="control-hint">{hint}</span> : null}
    </label>
  );
}

interface ToggleProps {
  label: string;
  checked: boolean;
  hint?: string;
  onChange: (checked: boolean) => void;
}

export function Toggle({ label, checked, hint, onChange }: ToggleProps) {
  return (
    <label className="control control-toggle">
      <span className="control-head">
        <span>{label}</span>
      </span>
      <button
        type="button"
        className={`toggle ${checked ? 'is-on' : ''}`}
        aria-pressed={checked}
        onClick={() => onChange(!checked)}
      >
        <span className="toggle-knob" />
        <span className="toggle-label">{checked ? 'On' : 'Off'}</span>
      </button>
      {hint ? <span className="control-hint">{hint}</span> : null}
    </label>
  );
}

export function ControlSection({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="control-section">
      <h3>{title}</h3>
      <div className="control-section-body">{children}</div>
    </section>
  );
}
