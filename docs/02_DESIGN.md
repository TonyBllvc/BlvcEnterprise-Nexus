# Design system and experience specification

## 1. Brand direction

Master brand: **BlvcEnterprise Nexus**. Descriptor: **Intelligence & Decision Platform**. Active soul: **BLVCVision**. Internal basketball engine: **CourtVision**.

Preserve the supplied BlvcEnterprise and soul marks as the fallback. Logo refinement is a separate reviewable design exercise; do not silently replace supplied marks. The owner supplies/approves the final logo files and icons.

## 2. Colour direction

Original references: purple `#3D1352`, gold `#AD8754`, dark purple `#2A0D3A`, light gold `#C9A86C`.

Approved design direction: refined purple `#48205E` as the primary identity colour and refined gold `#C09A60` as the accent, with deep plum backgrounds and restrained gold use. The defaults are centrally declared and editable; the owner's later configuration takes precedence. Keep readable contrast in dark and light modes.

## 3. Theme system

One token system must govern all application styling. Tailwind CSS is the only styling system. Tailwind v4 theme declarations and CSS custom properties are allowed as the centralized token mechanism; do not add handwritten component styles, Sass, CSS Modules, styled-components or a competing styling framework.

Support platform defaults, per-soul palettes, dark/light/system modes and saved appearance preferences. See `design/THEME_AND_BRANDING_CONFIGURATION.md`.

## 4. Layout pattern

Use a persistent platform shell with product/soul switcher, global status, notifications, theme control, operator menu and contextual help. The active soul determines its own navigation and workspace. Desktop uses compact side navigation and a generous content canvas; smaller screens use responsive navigation and mobile drawers/sheets. See `design/LAYOUT_AND_NAVIGATION.md`.

## 5. Component system

Build custom BLVC UI components, inspired by Chakra UI v2's composability and variant approach. The system owns variants, events, accessibility, status colours and responsive behaviour. Use accessible primitives where this avoids fragile hand-written focus management; do not adopt a full component framework. See `design/BLVC_UI_COMPONENTS.md`.

## 6. Charts and motion

Build BLVC Charts in-house with SVG first and Canvas for suitable high-volume rendering. Do not install Recharts. Build BLVC Motion with Tailwind transitions, Web Animations API and controlled React utilities; do not install Motion/Framer Motion by default. See the dedicated specifications.

## 7. Sound and notifications

Short original local audio assets are supplied in `assets/notification-sounds/`. Sound is off by default. Per-event toggles, sound selection, volume, preview and quiet-hour controls are specified in `design/SOUND_AND_NOTIFICATION_DESIGN.md`.

## 8. Visual quality

Professional, analytical, calm, high-information-density without clutter. Purple is dominant; gold is an accent. Avoid hype, casino-like presentation, flashing/urgent decoration and unnecessary animation. Status and uncertainty must be visually clear.
