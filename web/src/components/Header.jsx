import { useApp } from "../state/AppContext";

export default function Header({ onEditProfile }) {
  const { state } = useApp();
  const name = state.goal?.name || "";
  return (
    <header className="masthead">
      <a className="wordmark" href="/" aria-label="Run Coach home">
        <svg viewBox="0 0 32 32" aria-hidden="true">
          <path d="M3 24 C 10 24, 12 8, 19 8 S 27 16, 29 16" />
          <circle cx="29" cy="16" r="2.4" />
        </svg>
        Run Coach
      </a>
      <button className="profile-chip" onClick={onEditProfile} aria-label="Edit your profile and goal">
        <span className="avatar" aria-hidden="true">
          {name ? name[0].toUpperCase() : "?"}
        </span>
        <span>{name || "Your profile"}</span>
      </button>
    </header>
  );
}
