# BLVC Motion — custom motion system

Do not install Motion or Framer Motion by default. Build a restrained internal motion utility using Tailwind transitions/animation utilities, browser Web Animations API and selected React/browser transition capabilities where compatibility is verified.

Provide consistent tokens for duration, easing, delay and reduced-motion behaviour. Support page/soul transitions, drawer/modal enter/exit, expand/collapse, toast arrival/dismissal, chart reveal and progress/loading states.

Rules: animation must communicate state, not distract; respect `prefers-reduced-motion`; avoid flashing/pulsing; ensure exit animations do not delay critical controls; test keyboard and screen-reader behaviour; use CSS/Tailwind utilities for ordinary transitions and JavaScript only when interaction requires it.
