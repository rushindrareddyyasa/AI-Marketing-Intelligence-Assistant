# AI Usage

## Tools used
| Tool | Purpose |
|---|---|
| ChatGPT | Planning, architecture discussions, edge-case analysis, code/test review, debugging support, and documentation drafting. |
| Google Gemini | Generating short, prioritized marketing recommendations from crawler findings. |
| AI coding assistance | Supporting implementation and debugging; suggested changes were reviewed and tested before being retained. |

## AI use in the application
Gemini receives structured findings from the crawler and SEO analyzers and generates recommendations for a marketer. It does not crawl pages, measure character lengths, classify HTTP status codes, or calculate the overall SEO score. The audit remains available if AI generation fails.

## AI output that needed human review

1. **Overly broad alt-text recommendation:** Gemini recommended adding descriptive alt text to all images with empty alt attributes. This is too broad: empty alt text can be intentional for decorative images. The issue was caught by comparing the recommendation with accessibility principles and the actual analyzer output. The action should be limited to meaningful images that need a text alternative; decorative images may correctly retain empty alt text.

2. **Unsupported day-by-day timelines:** Gemini assigned day-based timelines to recommendations without verified estimates of implementation effort, team capacity, or dependencies. These were treated as suggestions rather than a reliable delivery plan. A better version would prioritize by impact and effort, or omit timelines unless sufficient planning information is available.

## Work checked without relying on AI
Crawler measurements and the SEO score were checked through application code and automated tests rather than accepting an LLM's interpretation. This enforces the assessment requirement that metric values and the score come from the crawler, not the LLM.

## What I would improve with one more day
- Add integration tests for larger sites, redirects, rate limiting, and partially inaccessible websites.
- Improve crawl efficiency and make unverified-link outcomes more visible.
- Distinguish decorative images from informative images before recommending alt-text changes.
- Refine prompts to require evidence-linked findings and avoid arbitrary timelines.
- Add before-and-after reports to compare audits after website changes.
