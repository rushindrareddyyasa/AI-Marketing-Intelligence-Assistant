# SEO Audit Results

## Website selected
**Website:** [Shopify](https://www.shopify.com/)

Shopify was selected because it is a real product and commerce platform website with multiple public pages, product information, and marketing content. It provides a practical multi-page crawling target rather than a single static page.

## Audit configuration and outcome
| Setting / result | Value |
|---|---:|
| Starting URL | `https://www.shopify.com/` |
| Maximum pages | 5 |
| Maximum crawl depth | 1 |
| Pages crawled | 5 |
| Internal links discovered | 497 |
| Overall SEO score | **77.86 / 100** |
| Gemini status | Success |
| Gemini recommendations | 4 |

These values describe a recorded successful run. Website content and network responses can change, so a later audit may differ.

## Five-metric score
| Metric | Score | Interpretation |
|---|---:|---|
| Title tags | 8.00 / 20 | Some titles were outside the 30–60 character range. |
| Meta descriptions | 20.00 / 20 | All five successfully audited pages met the 70–160 character rule. |
| Broken internal links | 20.00 / 20 | No confirmed broken internal links were detected in this run. |
| H1 headings | 16.00 / 20 | Heading structure needs improvement on some pages. |
| Image alt coverage | 13.86 / 20 | Alt coverage was incomplete across the audited pages. |
| **Total** | **77.86 / 100** | **Calculated by application code** |

Each applicable metric contributes up to 20 points. The scoring module calculates the result; Gemini does not determine metric values or the overall score.

## Metric definitions and business relevance

### 1. Title tags
- **Why it matters:** Titles help users and search engines understand a page and influence how it may appear in search results.
- **Measurement:** Extract the HTML `<title>` text and count its characters.
- **Good/bad:** 30–60 characters passes; shorter or longer titles fail.

### 2. Meta descriptions
- **Why it matters:** A useful description communicates page relevance and can encourage search users to visit.
- **Measurement:** Extract the `content` value from the `meta` element with `name="description"` and count characters.
- **Good/bad:** 70–160 characters passes; missing, empty, shorter, or longer descriptions fail.

### 3. Broken internal links
- **Why it matters:** Broken links interrupt navigation and can prevent visitors and crawlers from reaching relevant content.
- **Measurement:** Check internal destinations and record confirmed HTTP 4xx/5xx responses with their source pages.
- **Good/bad:** Zero confirmed broken links is the target. Inaccessible and unverified checks are reported separately and are not treated as confirmed healthy or broken.

### 4. H1 heading structure
- **Why it matters:** A clear primary heading helps visitors understand a page and provides useful document structure.
- **Measurement:** Count non-empty H1 headings on each successfully fetched page.
- **Good/bad:** Exactly one passes; missing fails; multiple are flagged as a warning.

### 5. Image alt-text coverage
- **Why it matters:** Appropriate alternative text supports accessibility and describes meaningful images when they cannot be seen.
- **Measurement:** On pages containing images, calculate the percentage of images with a non-empty `alt` attribute; average page coverage for scoring.
- **Good/bad:** At least 90% passes; 70% to below 90% is a warning; below 70% fails.

## Additional diagnostic: canonical tags
Canonical tags are inspected separately from the five-metric score. The analyzer checks whether a page has one valid same-domain canonical URL and flags missing, invalid, external, or multiple declarations according to the project's diagnostic rules.

## AI-generated actions
Gemini successfully generated four recommendations from the audit findings. The recorded recommendations focused on:
- Improving image alt-text coverage on affected pages.
- Reviewing titles outside the configured character range.
- Correcting page-level heading issues where detected.

These recommendations are advisory. The crawler and deterministic analyzers produce the measured findings and score. A marketer should review suggestions before implementation.

**Accessibility note:** Empty `alt=""` attributes can be intentional for decorative images. They should not automatically be replaced with descriptive text. Review the purpose of each image first.

## Conclusion
In this run, meta descriptions and confirmed internal-link health performed well. Title lengths, H1 structure, and image alt coverage provide the clearest opportunities for review. Inspect affected pages, distinguish decorative from informative images, make appropriate corrections, and rerun the audit to measure changes.
