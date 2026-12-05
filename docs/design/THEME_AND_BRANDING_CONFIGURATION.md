# Theme and branding configuration

## 1. Single source of truth

Tailwind CSS v4 is the sole styling system. Use a central theme/token file with CSS custom properties and Tailwind `@theme` integration. This is configuration, not a license to scatter handwritten CSS through components.

## 2. Inheritance order

1. Built-in safe defaults.
2. Platform default theme.
3. Soul-specific palette override.
4. Operator's saved platform/soul appearance preferences.
5. Active runtime tokens.

A soul with no custom palette inherits platform defaults. Default all five souls to the approved purple/gold palette until the owner changes them.

## 3. Theme scopes

- Platform: brand, common surfaces, typography, semantic colours, spacing/radius/motion tokens and dark/light/system mode.
- Soul: primary/secondary accents, optional surface accents and soul logo selection.
- Component preferences: toast/alert/modal/drawer positions, sizes, durations, animations and variants are managed through an application settings page and persisted as overrides.

## 4. Appearance page

Provide a live preview with platform/soul selector; colour picker/input; dark/light/system control; logo preview; representative buttons, cards, badges, alerts, charts and forms; reset-to-inherited-default; cancel and save. Validate colour syntax and maintain accessible contrast warnings.

## 5. Runtime application

Theme switching must not require component-by-component edits or reloads of the entire application. Apply tokens centrally and ensure charts, SVG, notifications and custom components consume the same semantic tokens.

## 6. Configuration integrity

Validate saved configuration. Keep a safe default. If an override is invalid, reject it and fall back to the last valid configuration while notifying the operator. Record configuration changes in audit history.
