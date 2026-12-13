import type { Scorecard } from '../types';

export function GradeBadge({ scorecard }: { scorecard: Scorecard }) {
  const grade = scorecard.grade;
  return (
    <div className={`grade-badge grade-${grade.toLowerCase()}`}>
      <span className="grade-letter">{grade}</span>
      <span className="grade-meta">
        <span>Overall</span>
        <strong>{scorecard.overall.toFixed(0)}/100</strong>
      </span>
    </div>
  );
}

export function ScoreBar({
  label,
  value,
  hint,
}: {
  label: string;
  value: number;
  hint?: string;
}) {
  const tone = value >= 80 ? 'good' : value >= 55 ? 'ok' : 'bad';
  return (
    <div className="score-row">
      <div className="score-label">
        <span>{label}</span>
        <span>{value.toFixed(0)}</span>
      </div>
      <div className="score-track">
        <div className={`score-fill ${tone}`} style={{ width: `${Math.max(2, value)}%` }} />
      </div>
      {hint ? <span className="score-hint">{hint}</span> : null}
    </div>
  );
}

export function Stat({
  label,
  value,
  sub,
  tone,
}: {
  label: string;
  value: string;
  sub?: string;
  tone?: 'good' | 'ok' | 'bad' | 'accent';
}) {
  return (
    <div className={`stat ${tone ? `stat-${tone}` : ''}`}>
      <span className="stat-label">{label}</span>
      <strong className="stat-value">{value}</strong>
      {sub ? <span className="stat-sub">{sub}</span> : null}
    </div>
  );
}

export function WarningList({ warnings }: { warnings: string[] }) {
  if (warnings.length === 0) {
    return <p className="no-warnings">No design warnings. Systems nominal.</p>;
  }
  return (
    <ul className="warning-list">
      {warnings.map((warning) => (
        <li key={warning}>{warning}</li>
      ))}
    </ul>
  );
}

export function PassPill({ label, pass }: { label: string; pass: boolean }) {
  return (
    <span className={`pass-pill ${pass ? 'pass' : 'fail'}`}>
      <span className="pass-dot" />
      {label}
    </span>
  );
}

export function Stars({ count }: { count: number }) {
  return (
    <span className="stars" aria-label={`${count} out of 5 stars`}>
      {[1, 2, 3, 4, 5].map((star) => (
        <span key={star} className={star <= count ? 'star on' : 'star'}>
          ★
        </span>
      ))}
    </span>
  );
}
