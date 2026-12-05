# In-app manual, contextual help and dynamic FAQ

## 1. Product manual

Provide a searchable, versioned manual covering platform navigation, five souls, BLVCVision workflows, research requests/imports, predictions, market analysis, tickets, post-match review, model status, settings, sounds and operational health. The manual describes actual released behaviour; planned features are labelled as planned.

## 2. Contextual assistance

Tooltips, field hints, information icons, examples, validation guidance, empty-state instructions, warning explanations and inline links to relevant manual sections. Help must be concise by default with optional deeper detail.

## 3. Dynamic FAQ

Search indexed documentation and verified platform knowledge. Initial answers may use deterministic templates and current database/health facts. Optional local LLM can turn retrieved material into natural-language answers, but must cite the underlying help page/record and never invent a feature or system state.

## 4. Example questions

- Why is a fixture awaiting result verification?
- Why is this recommendation NO BET?
- Why is this dataset quarantined?
- Which field failed validation?
- Why is a model unavailable or degraded?
- What does calibration or model drift mean?
- Why was a background job interrupted?
- What should I do to resume this research task?

## 5. Documentation accuracy

After each accepted implementation stage, the coding agent updates relevant help content based on verified UI/API behaviour. The app displays the documentation version matching the application release. Do not claim help is dynamic or context-aware until implemented and tested.
