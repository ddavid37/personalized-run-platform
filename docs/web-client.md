# Web client

React 19 with a hand-written build setup: no framework CLI, so every piece is visible.

| Tool | Role | File |
|---|---|---|
| **Webpack 5** | bundling, dev server with `/api` proxy, content-hashed output, vendor chunk split | `web/webpack.config.js` |
| **Babel** | JSX + modern JS for the browsers in `defaults` | `web/babel.config.js` |
| **ESLint 9** (flat config) | `@eslint/js`, React and React Hooks rules | `web/eslint.config.js` |
| **Jest + Testing Library** | reducer unit tests, component tests with a fake API client | `web/src/**/*.test.js(x)` |
| **npm scripts** | `start`, `build`, `lint`, `test` | `web/package.json` |

## Patterns

- **Reducer + Context (Flux-style state).** All state changes go through one pure `reducer` (`state/reducer.js`), which is unit-tested on its own.
- **Facade.** `AppProvider` exposes `actions.saveGoal / addRun / makePlan`, so components never touch fetch or dispatch directly.
- **Adapter.** `api/client.js` is the only place that calls `fetch`. Tests inject a fake client through `<AppProvider client={...}>` (dependency injection).
- **Custom hook.** `useForm` holds form state for both forms.
- **Container and presentational components.** For example, `PlanPanel` owns behaviour and `CoachSteps` only renders.

## Performance

- `React.lazy` + `Suspense` load the plan panel as its own chunk.
- `splitChunks` puts React in a vendor chunk with a long cache lifetime (content hash in the file name, `max-age=1y`). `index.html` uses `no-cache`.
- `memo` on the weekly bar chart, `useMemo`/`useCallback` for the context value and actions, so typing in a form doesn't re-render unrelated panels.
- The production CSS is extracted to its own file (`mini-css-extract-plugin`).
