import { useState } from "react";
import { StatusBanner } from "./components/StatusBanner";
import { useDemoMode } from "./hooks/useDemoMode";
import { AboutPage } from "./pages/AboutPage";
import { EvaluationPage } from "./pages/EvaluationPage";
import { MatchPage } from "./pages/MatchPage";
import { ModelCallsPage } from "./pages/ModelCallsPage";
import { StoriesPage } from "./pages/StoriesPage";

type Tab = "match" | "stories" | "eval" | "calls" | "about";

const TABS: Array<{ id: Tab; label: string }> = [
  { id: "match", label: "Match" },
  { id: "stories", label: "Stories" },
  { id: "eval", label: "Evaluation" },
  { id: "calls", label: "Model Calls" },
  { id: "about", label: "About" },
];

export function App() {
  const [tab, setTab] = useState<Tab>("match");
  const { health, demoMode, setDemoMode, examples } = useDemoMode();

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <span className="brand" style={{ display: "inline-flex", alignItems: "center", gap: 10 }}>
            <img src="/icon.png" alt="" width={28} height={28} style={{ borderRadius: 6 }} />
            BahuBhasha Claim Match
          </span>
          <nav className="nav" aria-label="Main navigation">
            {TABS.map((t) => (
              <button
                key={t.id}
                type="button"
                aria-current={tab === t.id ? "page" : undefined}
                onClick={() => setTab(t.id)}
              >
                {t.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="container">
        <StatusBanner health={health} demoMode={demoMode} error={null} />

        {tab === "match" ? (
          <MatchPage
            examples={examples}
            onSwitchToDemo={() => setDemoMode(true)}
            onNavigateEval={() => setTab("eval")}
          />
        ) : null}
        {tab === "stories" ? <StoriesPage onSwitchToDemo={() => setDemoMode(true)} /> : null}
        {tab === "eval" ? <EvaluationPage /> : null}
        {tab === "calls" ? <ModelCallsPage /> : null}
        {tab === "about" ? <AboutPage /> : null}
      </main>
    </>
  );
}

export default App;
