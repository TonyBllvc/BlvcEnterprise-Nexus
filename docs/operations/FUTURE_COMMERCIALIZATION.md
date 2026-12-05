# Future commercialization readiness

Design for future online personal use and commercial deployment, but do not build paid infrastructure or public customer features now.

Reserve clear boundaries for organizations/tenants, tenant-scoped data access, role/permission policies, entitlements, subscription/billing adapters, licensing, customer onboarding, audit/compliance, notifications, support and public web content. Do not prematurely activate multi-tenancy or billing in the local single-operator release.

Keep configuration externalized, secrets managed separately, background jobs scalable, storage provider-abstracted, APIs versioned and soul packages modular. Public SEO pages can later use a separate Next.js application consuming the shared API; the private operator app remains React/Vite unless a future decision changes this.

All future paid providers or hosting services require separate owner approval and documented cost/security review.
