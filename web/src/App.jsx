import { lazy, Suspense } from "react";
import GoalCard from "./components/GoalCard";
import QuickAddBar from "./components/QuickAddBar";
import RunLog from "./components/RunLog";
import WeeklyStats from "./components/WeeklyStats";
import { useApp } from "./state/AppContext";

// The plan panel is the heaviest part of the UI, so it loads as its own chunk.
const PlanPanel = lazy(() => import("./components/PlanPanel"));

export default function App() {
  const { state } = useApp();
  return (
    <div className="page">
      <header className="top">
        <div className="brand">
          <span aria-hidden="true">🏃</span> Run Coach
        </div>
        <p className="tagline">Set a goal. Get a week you can actually do. Reach it.</p>
      </header>

      {state.error && (
        <div className="alert" role="alert">
          {state.error}
        </div>
      )}

      {state.loading ? (
        <p className="muted">Loading…</p>
      ) : (
        <main className="grid">
          <QuickAddBar />
          <GoalCard />
          <Suspense fallback={<section className="card">Loading plan…</section>}>
            <PlanPanel />
          </Suspense>
          <WeeklyStats />
          <RunLog />
        </main>
      )}
      <footer className="muted small">
        Claude on Amazon Bedrock plans your week. Bedrock Guardrails filter every message in and out.
      </footer>
    </div>
  );
}
