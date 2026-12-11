# Stack: Universal app with One (trial, 2026-12-11)

- **What:** [One](https://onestack.dev) (`onejs/one`, by the Tamagui/Takeout makers). React with HTML, CSS and Tailwind v4 on its own C++ engine over real native views (UIKit, Material 3), DOM on the web, Bun AOT machine code, signed OTA updates, `one check` / `one verify` / `one mcp` for agents. Claims React Native apps run on it as they are.
- **When:** one codebase for web (incl. Telegram Mini Apps) + iOS + Android where web weight matters. Default for that case is still `mobile-expo.md` until One is proven in a project.
- **Risk:** the v3 engine first shipped 2026-12-08; pin the exact version. Keep domain logic, API contract and strings in plain TypeScript packages so falling back to Expo rewrites screens only.
- **First project:** SelfEng (2026-12-11). Move to default after it ships to both stores.
