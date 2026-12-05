# Five-soul registry and extension contract

## Registered souls

1. BLVCTrader — stock exchange trading; Coming Soon.
2. BLVCVision — basketball analytics/betting; active build focus; CourtVision engine.
3. BLVCScope — future football analytics/betting; Coming Soon.
4. Soul 04 — reserved, undefined.
5. Soul 05 — reserved, undefined.

## Ownership boundaries

Each soul has a manifest, status, routes, permissions, configuration namespace, theme inheritance, asset ID, domain services, data ownership and tests. Coming Soon entries are visible in the soul switcher but cannot load unavailable features.

## Shared platform services

Identity/access, config, theme engine, brand registry, UI component library, notifications/sounds, audit, jobs, storage, operational intelligence, LLM provider interface and help/manual.

## Extension rules

A new soul must use approved platform interfaces; must not import another soul's internal modules; must not change another soul's data schema without an approved cross-domain contract; must provide isolated tests and explicit migration ownership. Shared packages are changed only when the change is genuinely cross-soul and approved.

## Reserved structure

Create reserved soul folders/manifests only where needed for stable extension boundaries. Do not build placeholder domain logic or invent Soul 04/05 product requirements. New soul implementation requires a separate owner-approved PRD and stage plan.
