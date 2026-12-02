# DESIGN.md — Consumer Tactile Minimalism (Default)

> Reference feel: **Cash App · Apple iOS/macOS · Family Wallet · HeroUI v3**.
> Goal: **Few, large, deliberate elements. Understood in 3 seconds without reading.**

## 1. Visual Geometry & Surfaces

- **Generous rounded geometry:** Primary cards `rounded-3xl` (24px–28px), nested containers use **concentric radii** (`outerRadius - padding`), primary buttons & chips are full pills (`rounded-full`).
- **Soft depth over harsh hairlines:** Prefer tonal surface separation, subtle semi-transparent elevation, or soft glass over rigid `1px` boxy admin borders.
- **Breathing room:** Generous outer padding and vertical rhythm; never cram dense mini-badges, micro-KPIs, or nested bordered boxes onto one screen.
- **Typography:** Crisp sans-serif (`Inter`, `Figtree`, `SF Pro`, or `Geist`), bold oversized display numerals (`tabular-nums`), short scannable headings, zero filler paragraphs.

## 2. Interaction & Motion

- **Spring physics by default:** Short, snappy, interruptible transitions (`ease-out` / spring curves — never sluggish `ease-in` enters).
- **Functional motion only:** Numbers roll when changing (`NumberFlow`), tabs glide (`Segmented Control`), drawers track gestures, icons morph (`Morphicons` / `@lucide-animated`).
- **Reduced motion:** Always honor `prefers-reduced-motion`.
- **No dead waits:** Show structured skeletons or refined indicators (`loading.dev`), never empty white boxes or generic browser spinners.

## 3. Copy & Data Presentation (Show, Don't Tell)

- Replace numbers buried in sentences with visual bars, rings, logos, flags, or oversized figures.
- Hide technical artifacts (raw URLs, UUIDs, UTM parameters, internal IDs) from end-user views.
- Keep labels to 1–3 plain words; put optional explanations behind an info popover/icon.

## 4. Strict Anti-Slop Blacklist (NEVER use)

- **NO** boxy sharp-cornered enterprise/admin grid templates (`@kibo-ui`, `@reui`).
- **NO** AI-slop skeuomorphic/bevel gimmicks (`@bevel`).
- **NO** generic purple-neon SaaS gradients, gratuitous glowing borders on every card, or multi-badge clutter.
- **NO** raw browser fallbacks (`<input type="date">`, native `alert()`, unstyled selects) in consumer UI — always use the curated stack in `UI-CATALOG.md`.

## 5. Verification Bar (Before Done)

- Inspect real rendered views at **`390px` (mobile)**, **`768px` (tablet)**, and **`1440px` (desktop)**.
- Verify keyboard tab focus ring, `Escape` dismissal on dialogs/drawers/popovers, and dark/light contrast.
