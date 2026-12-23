import { useCallback, useEffect, useMemo, useState } from 'react';
import { DEFAULT_DESIGN, MISSIONS } from './data';
import { evaluateDesign, scoreDesign, simulateMission } from './physics';
import type {
  AirshipDesign,
  MissionResult,
  SavedDesign,
  TabId,
} from './types';
import { HangarScreen } from './screens/HangarScreen';
import { WindTunnelScreen } from './screens/WindTunnelScreen';
import { FlightScreen } from './screens/FlightScreen';
import { MissionsScreen } from './screens/MissionsScreen';
import { CompareScreen } from './screens/CompareScreen';
import { HelpScreen } from './screens/HelpScreen';

const DESIGN_KEY = 'open-airship-lab.design.v1';
const SAVES_KEY = 'open-airship-lab.saves.v1';

const TABS: Array<{ id: TabId; label: string; kicker: string }> = [
  { id: 'hangar', label: 'Hangar', kicker: '01' },
  { id: 'tunnel', label: 'Wind tunnel', kicker: '02' },
  { id: 'flight', label: 'Flight', kicker: '03' },
  { id: 'missions', label: 'Missions', kicker: '04' },
  { id: 'compare', label: 'Compare', kicker: '05' },
  { id: 'help', label: 'Flight manual', kicker: '06' },
];

function readJson<T>(key: string, fallback: T): T {
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return fallback;
    return JSON.parse(raw) as T;
  } catch {
    return fallback;
  }
}

function mergeDesign(stored: Partial<AirshipDesign> | null): AirshipDesign {
  if (!stored) return { ...DEFAULT_DESIGN };
  return { ...DEFAULT_DESIGN, ...stored };
}

function initialTab(): TabId {
  const hash = window.location.hash.replace('#', '');
  return TABS.some((item) => item.id === hash) ? (hash as TabId) : 'hangar';
}

export default function App() {
  const [tab, setTab] = useState<TabId>(initialTab);
  const [design, setDesign] = useState<AirshipDesign>(() =>
    mergeDesign(readJson<Partial<AirshipDesign> | null>(DESIGN_KEY, null)),
  );
  const [savedDesigns, setSavedDesigns] = useState<SavedDesign[]>(() =>
    readJson<SavedDesign[]>(SAVES_KEY, []),
  );
  const [windSpeed, setWindSpeed] = useState(25);
  const [running, setRunning] = useState(false);
  const [selectedMissionId, setSelectedMissionId] = useState(MISSIONS[0].id);
  const [result, setResult] = useState<MissionResult | null>(null);

  const metrics = useMemo(() => evaluateDesign(design), [design]);
  const scorecard = useMemo(() => scoreDesign(design, metrics), [design, metrics]);

  useEffect(() => {
    try {
      window.localStorage.setItem(DESIGN_KEY, JSON.stringify(design));
    } catch {
      /* storage may be unavailable; the app still works in memory */
    }
  }, [design]);

  useEffect(() => {
    try {
      window.localStorage.setItem(SAVES_KEY, JSON.stringify(savedDesigns));
    } catch {
      /* ignore quota or privacy errors */
    }
  }, [savedDesigns]);

  useEffect(() => {
    const nextHash = `#${tab}`;
    if (window.location.hash !== nextHash) {
      window.history.replaceState(null, '', nextHash);
    }
  }, [tab]);

  // Back/forward and manual hash edits should also switch screens.
  useEffect(() => {
    const onHashChange = () => setTab(initialTab());
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  const handleChange = useCallback(
    <K extends keyof AirshipDesign>(key: K, value: AirshipDesign[K]) => {
      setDesign((current) => ({ ...current, [key]: value }));
      setResult(null);
    },
    [],
  );

  const handleSave = useCallback(() => {
    const entry: SavedDesign = {
      id:
        typeof crypto !== 'undefined' && 'randomUUID' in crypto
          ? crypto.randomUUID()
          : `save-${Date.now()}`,
      savedAt: new Date().toISOString(),
      design: { ...design },
    };
    setSavedDesigns((current) => [entry, ...current].slice(0, 12));
  }, [design]);

  const handleLoad = useCallback((saved: SavedDesign) => {
    setDesign(mergeDesign(saved.design));
    setResult(null);
    setTab('hangar');
  }, []);

  // Load without leaving the current screen (the flight sim's model picker).
  const handleLoadInPlace = useCallback((saved: SavedDesign) => {
    setDesign(mergeDesign(saved.design));
    setResult(null);
  }, []);

  const handleDelete = useCallback((id: string) => {
    setSavedDesigns((current) => current.filter((entry) => entry.id !== id));
  }, []);

  const handleReset = useCallback(() => {
    setDesign({ ...DEFAULT_DESIGN });
    setResult(null);
  }, []);

  const handleSelectMission = useCallback((id: string) => {
    setSelectedMissionId(id);
    setResult(null);
  }, []);

  const handleRunMission = useCallback(() => {
    const mission = MISSIONS.find((item) => item.id === selectedMissionId) ?? MISSIONS[0];
    setResult(simulateMission(design, mission));
  }, [design, selectedMissionId]);

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <img
            className="brand-mark"
            src="/openairship-mark.png"
            alt=""
            aria-hidden="true"
          />
          <div>
            <span className="brand-title">Open Airship Lab</span>
            <span className="brand-sub">Reduced-order lighter-than-air design sandbox</span>
          </div>
        </div>
        <nav className="tabs" aria-label="Sections">
          {TABS.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`tab ${tab === item.id ? 'active' : ''}`}
              aria-current={tab === item.id ? 'page' : undefined}
              onClick={() => setTab(item.id)}
            >
              <span className="tab-kicker">{item.kicker}</span>
              {item.label}
            </button>
          ))}
        </nav>
        <div className="header-grade" title="Overall design grade">
          <span className={`header-grade-letter grade-${scorecard.grade.toLowerCase()}`}>
            {scorecard.grade}
          </span>
          <span className="header-grade-meta">
            {scorecard.overall.toFixed(0)}/100
          </span>
        </div>
      </header>

      <main className="app-main">
        {tab === 'hangar' ? (
          <HangarScreen
            design={design}
            metrics={metrics}
            scorecard={scorecard}
            savedDesigns={savedDesigns}
            onChange={handleChange}
            onSave={handleSave}
            onLoad={handleLoad}
            onDelete={handleDelete}
            onReset={handleReset}
          />
        ) : null}

        {tab === 'tunnel' ? (
          <WindTunnelScreen
            design={design}
            metrics={metrics}
            windSpeed={windSpeed}
            running={running}
            onWindSpeedChange={setWindSpeed}
            onRunningChange={setRunning}
          />
        ) : null}

        {tab === 'flight' ? (
          <FlightScreen
            design={design}
            metrics={metrics}
            savedDesigns={savedDesigns}
            onLoadDesign={handleLoadInPlace}
          />
        ) : null}

        {tab === 'missions' ? (
          <MissionsScreen
            design={design}
            metrics={metrics}
            selectedMissionId={selectedMissionId}
            result={result}
            onSelect={handleSelectMission}
            onRun={handleRunMission}
          />
        ) : null}

        {tab === 'compare' ? (
          <CompareScreen design={design} metrics={metrics} scorecard={scorecard} />
        ) : null}

        {tab === 'help' ? <HelpScreen onRestart={handleReset} /> : null}
      </main>

      <footer className="app-footer">
        <span>
          Local-only prototype · reduced-order physics · historical figures are
          approximate public specifications
        </span>
        <span className="footer-design">
          {design.name || 'Untitled'} · {scorecard.grade} ·{' '}
          {metrics.cruiseSpeed.toFixed(0)} m/s
        </span>
      </footer>
    </div>
  );
}
