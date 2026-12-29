import { lazy, Suspense, useState } from "react";
import GoalCard from "./components/GoalCard";
import Header from "./components/Header";
import QuickAddBar from "./components/QuickAddBar";
import RunLog from "./components/RunLog";
import WeeklyStats from "./components/WeeklyStats";
import { useApp } from "./state/AppContext";

// The plan panel is the heaviest part of the UI, so it loads as its own chunk.
const PlanPanel = lazy(() => import("./components/PlanPanel"));

export default function App() {
  const { state } = useApp();
  const [editingGoal, setEditingGoal] = useState(false);
  return (
    <div className="app">
      <Header onEditProfile={() => setEditingGoal(true)} />
      {process.env.DEMO === "1" && (
        <p className="demo-note">Demo from a snapshot of your training sheet. “Plan my week” here shows the plan from your sheet, not live AI.</p>
      )}
      {state.error && (
        <div className="alert" role="alert">
          {state.error}
        </div>
      )}
      {state.loading ? (
        <p className="muted loading">Loading your training…</p>
      ) : (
        <main>
          <QuickAddBar />
          <div className="hero">
            <GoalCard editing={editingGoal} setEditing={setEditingGoal} />
            <Suspense fallback={<section className="panel plan">Loading your week…</section>}>
              <PlanPanel />
            </Suspense>
          </div>
          <div className="lower">
            <WeeklyStats />
            <RunLog />
          </div>
        </main>
      )}
      <footer>Claude on Amazon Bedrock plans your week. Bedrock Guardrails check every message in and out.</footer>
    </div>
  );
}
