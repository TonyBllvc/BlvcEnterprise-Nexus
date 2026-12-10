# Frontend module map — implementation-maintained

Status: implemented for Stage 1 and Stage 2 remediation.

Actual modules:

- `apps/web/src/main.tsx`: React bootstrap and Redux/Router providers.
- `apps/web/src/app/store.ts`: Redux store and RTK Query middleware.
- `apps/web/src/shared/api/platformApi.ts`: typed native-Fetch RTK Query API.
- `apps/web/src/routeTree.tsx`: shell routes.
- `apps/web/src/platform/shell/Shell.tsx`: responsive application shell.
- `apps/web/src/platform/souls/ComingSoon.tsx`: reserved/coming-soon surface.
- `apps/web/src/souls/vision/VisionHome.tsx`: active BLVCVision/CourtVision surface.
- `apps/web/src/souls/vision/VisionDataWorkspace.tsx`: import, quarantine, reconciliation, apply and raw-recovery workspace.
- `apps/web/src/shared/api/visionApi.ts`: typed RTK Query contracts for canonical data, imports, decisions, operations and orphans.
- `apps/web/src/theme/tokens.css`: Tailwind and centralized design tokens.
