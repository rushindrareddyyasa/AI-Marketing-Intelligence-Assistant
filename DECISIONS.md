# Decisions and Assumptions

## Assumptions and resolutions
| Area | Decision | Reason |
|---|---|---|
| Crawl scope | Crawl same-site internal pages within configurable page and depth limits. | Keeps the audit bounded and focused on the submitted website. |
| URL handling | Accept public HTTP/HTTPS URLs and validate destinations, including redirects. | Rejects unsupported schemes and reduces private-network request risks. |
| Page failures | Keep failed fetches visible; do not analyze them as successful HTML pages. | Avoids treating missing content as a passing result. |
| Mandatory thresholds | Use title 30–60 and description 70–160 characters. | These are specified in the assessment. |
| Broken links | Confirmed HTTP 4xx/5xx are broken; inaccessible and unverified checks are separate. | A timeout or blocked request does not prove a link is broken. |
| Additional metrics | H1 structure, image alt coverage, and canonical diagnostics. | They provide actionable structure, accessibility, and canonicalization signals. |
| Scoring | Five scored metrics have equal maximum weight (20 points each); redistribute non-applicable weight. | Transparent scoring without penalizing a metric that cannot apply. |
| Canonical tags | Report separately, outside the five-metric score. | Keeps the score limited to the selected five metrics. |
| AI boundary | Gemini generates recommendations from verified findings only. | Metric values and score must come from the crawler, never the LLM. |
| Persistence | No database; generate audits on request. | Persistent storage was not required for the workflow. |

## Ambiguities in the brief
1. **Choice of three additional metrics:** The brief leaves this to the developer. H1, image alt coverage, and canonical tags were selected as actionable page-level signals.
2. **Scoring formula:** No weights or non-applicable rule were specified. Equal weights were chosen, with redistribution for non-applicable metrics.
3. **Link-check failures:** The brief defines broken links as 4xx/5xx but does not specify timeouts, blocked requests, or DNS failures. These are reported as inaccessible or unverified, not confirmed broken.
4. **Decorative images:** The brief does not distinguish decorative from informative images. The analyzer measures alt attributes, but recommendations need human review because empty alt text can be correct for decorative images.

## Three decisions to revisit
1. Validate the equal-weight score and thresholds with SEO practitioners or marketing users; this score is a project-specific indicator, not a ranking prediction.
2. Consider JavaScript rendering, sitemap discovery, robots directives, and more advanced duplicate/canonical handling for broader crawl coverage.
3. Improve image analysis to distinguish decorative images and evaluate alt-text quality, rather than only checking whether an attribute is non-empty.
