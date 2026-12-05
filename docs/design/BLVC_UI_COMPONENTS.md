# BLVC UI component system

Build a custom reusable component library inspired by Chakra UI v2's composability, variants and semantic status design. Do not install Chakra UI, MUI, Ant Design or another full component framework.

## Component families

Button, IconButton, Input, Textarea, Select, Combobox, Checkbox, RadioGroup, Switch, Field, FormField, Card, Badge, Alert, Toast, Tooltip, Popover, Dropdown, Tabs, Modal/Dialog, Drawer, Table, Pagination, Skeleton, Spinner, Progress, EmptyState, ErrorState, Avatar, Breadcrumb, Date/Time controls and file upload.

## Variant contract

- Button: primary, secondary, outline, ghost, danger, link; sizes; loading/disabled/pressed states.
- Semantic status: success, warning, error, info, pending, neutral.
- Inputs: default, focused, invalid, valid, disabled, read-only.
- Alerts/toasts: status variant, icon, title, message, optional action, dismissal and duration.
- Cards: standard, outlined, elevated, interactive and compact.
- Dialogs: size, placement, backdrop, close rules, header/body/footer slots.

## Behaviour settings

Provide an application settings tab for default toast position/direction, duration, stacking, maximum visible count, per-status sound and appearance, alert placement/persistence, modal size/position/animation/backdrop/close rules, drawer side/size and tooltip delay/placement. Runtime user preferences override defaults; invalid overrides fall back safely. Settings are persisted and audited.

## Accessibility and primitives

Use accessible semantics, labels, focus management, keyboard interactions and reduced-motion support. Use native dialog or a small accessible primitive (for example Radix Dialog or React Aria) where it is safer than reimplementing complex focus trapping. Tailwind owns all styling. The internal public API remains BLVC UI, not the underlying primitive's API.

## Form strategy

Use React Hook Form + Zod. Build reusable field wrappers, error display, helper text, field arrays and server-error mapping. Backend validation remains authoritative.
