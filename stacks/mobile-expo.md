# Stack: Mobile App (Expo / React Native)

- **UI & Motion:** `beUI` React Native (76 Reanimated + Gesture Handler + Uniwind components), `HeroUI Native` (`@heroui/native-mcp`), `morphicons/react-native`.
- **Skills:** `emilkowalski/skills` (`animate-expo`, `apple-design`, `gestures`), `eas-update-insights` (install per-project when using EAS).
- **MCP profile:** attach `--profile mobile` (`mobile-mcp`) only inside mobile repos.
- **Android end-to-end checks (candidate, untested, 2026-12-09):** [`google/artemis`](https://github.com/google/artemis) drives a real Android phone or emulator from a plain-language task and returns screenshots, Logcat and a report. Android only, and its own model needs an API key, so `mobile-mcp` stays for iOS and for step-by-step control. Set it up inside the project (clone, `uv run artemis mcp --generate-config <client>`), never with `./start.sh`, which writes a global MCP server and its own rules into every agent. It joins the `mobile` profile once it has beaten `mobile-mcp` on one real flow.
- **QA gate:** Verify gesture interruption, keyboard avoidance, safe-area insets, and 60fps UI-thread animations.
