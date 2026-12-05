# Layout and navigation specification

## Platform shell

- Brand/logo area for BlvcEnterprise Nexus.
- Five-soul switcher with clear active state and Coming Soon state for reserved souls.
- Global service-health indicator, notification entry, theme control, operator/profile/settings and contextual help.
- No bottom soul switcher on desktop. Use responsive mobile navigation and bottom-sheet/drawer patterns where appropriate.

## Active BLVCVision navigation (initial proposal)

- Overview
- Research workspace
- Fixtures / Match portfolio
- Team and player analysis
- Predictions
- Market intelligence / Odds
- Betting decisions / Paper tickets
- Simulations
- Post-match review
- Learning and model performance
- Datasets / Imports
- CourtVision model board

Platform-level navigation: Operations, System Advisor, Notifications, Appearance & Branding, Component Behaviour, Help/Manual, Logs/Audit, Settings.

## Page composition

Use a persistent responsive shell, page title/breadcrumb, contextual actions, status area and content canvas. Data-heavy pages support filters, saved views, sorting and pagination/virtualization where justified. Match analysis is organized into overview, team, players, matchup, models, market, scenarios and post-match sections.

## Responsive behaviour

Desktop: compact side navigation and wide analytical canvas. Tablet: collapsible navigation and two-column cards. Mobile: drawer/bottom-sheet navigation, stacked cards and touch-friendly controls. Do not simply shrink dense desktop tables; provide responsive presentation or a deliberate horizontal/virtualized table treatment.

## Navigation state

Soul availability comes from the soul registry, not hard-coded scattered conditions. Future souls remain visible as Coming Soon but cannot open nonexistent features.
