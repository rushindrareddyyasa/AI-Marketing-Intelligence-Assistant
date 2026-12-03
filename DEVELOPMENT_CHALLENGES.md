# Development Challenges and Issues Encountered

This document records the main technical issues, debugging difficulties,
and implementation decisions encountered while building the **AI
Marketing Intelligence Assistant**. It distinguishes issues that were
resolved from limitations or intermittent problems that remained
relevant during testing.

## 1. Environment and Dependency Setup

### 1.1 Python environment and dependency management

-   The project was configured to use Python 3.12 with `uv` for
    dependency and virtual-environment management.
-   We had to verify that commands were executed inside the project
    environment and that the required packages were installed through
    the project configuration.
-   **Resolution:** Use the project-managed environment and run commands
    with `uv`, for example `uv sync` and `uv run ...`.

### 1.2 University proxy configuration

-   The development machine had university proxy environment variables
    configured.
-   When the network changed to a mobile hotspot, the old proxy settings
    remained active and interfered with outbound requests.
-   This affected connectivity tests and requests to external websites.
-   **Resolution:** Temporarily unset the proxy variables for the
    terminal session when using a network that does not require the
    university proxy. The variables can be configured again when
    returning to the university network.
-   **Additional application safeguard:** HTTP sessions used by the
    crawler and link checker were configured with `trust_env=False` so
    that Requests would not silently inherit proxy settings from the
    environment.

## 2. GitHub and Secret-Scanning Issues

### 2.1 GitHub push protection

-   A push was rejected by GitHub secret scanning because a
    credential-like Google Cloud service-account key was detected in a
    committed environment example file.
-   This demonstrated that example configuration files must contain
    placeholders only and must never contain real credentials.
-   **Resolution:** Replace sensitive values with placeholders, ensure
    the real `.env` file is ignored by Git, amend the affected commit,
    and push the corrected commit.
-   The repository uses `.gitignore` rules to exclude `.env` while
    allowing `.env.example` to be committed.
-   **Lesson:** Never bypass secret scanning. Check staged files and
    commit history for credentials before pushing.

## 3. Website Crawling and Network Challenges

### 3.1 Intermittent website timeouts

-   During live testing, a Shopify request timed out on one attempt.
-   Separate checks using `curl`, Python Requests, and the project's
    `fetch_page` function subsequently returned HTTP 200 responses.
-   This indicated an intermittent network or remote-server response
    issue rather than a consistently reproducible crawler failure.
-   **Mitigation:** Keep request timeouts, handle connection and timeout
    errors, and report crawl failures clearly instead of treating an
    unsuccessful fetch as a valid SEO result.

### 3.2 DNS resolution failures

-   During the Notion audit, several link checks failed because
    hostnames could not be resolved.
-   These destinations were classified as **unverified**, not as
    confirmed broken links.
-   **Mitigation implemented:** Add a short-lived, bounded DNS cache to
    reduce repeated DNS lookups for the same hostname. Cache only
    validated public addresses and revalidate cached results before use.
-   **Remaining limitation:** DNS and remote-host availability can still
    vary between requests. A DNS cache reduces repeated lookups but
    cannot guarantee that every external destination will be reachable.

### 3.3 Large numbers of discovered links

-   A multi-page Shopify crawl discovered hundreds of internal links.
    Checking a large set of unique destinations increased the time and
    network work required by an audit.
-   The Notion test also showed that a large proportion of discovered
    destinations could remain unverified because of DNS failures or
    timeouts.
-   **Engineering response:** Link-checking performance was reviewed,
    including the use of concurrent checks and reusable sessions. These
    changes must be validated by the automated test suite before being
    treated as stable.
-   **Important reporting decision:** Unverified destinations are kept
    separate from confirmed broken links. They must not be reported as
    healthy or broken without evidence.

### 3.4 Redirect and SSRF protection

-   Crawling user-supplied URLs creates a risk that a URL or redirect
    could point to localhost, a private network, or another non-public
    destination.
-   **Mitigation implemented:** Validate the destination before fetching
    and validate redirect destinations rather than automatically
    following redirects without inspection.
-   The crawler also restricts accepted schemes to HTTP and HTTPS and
    rejects URLs containing credentials.
-   **Remaining consideration:** DNS validation followed by a separate
    HTTP connection can still have a time-of-check/time-of-use gap. The
    current validation reduces risk but should not be described as a
    complete defense against every DNS-rebinding scenario.

## 4. Broken-Link Classification Challenges

-   A failed request does not always mean that a link is broken. A
    destination may reject automated requests, time out, fail DNS
    resolution, or return a response that cannot be verified.
-   HTTP 4xx and 5xx responses are tracked as broken according to the
    project's link-checking rules.
-   Responses such as 403, timeouts, connection failures, and DNS errors
    are treated separately as inaccessible or unverified where
    appropriate.
-   Redirects are checked through their destination, and duplicate
    destinations are checked once while retaining the source pages that
    reference them.
-   **Key decision:** Do not label an unverified destination as a
    confirmed broken link. This avoids presenting uncertain network
    failures as factual SEO defects.

## 5. SEO Scoring and Interpretation Challenges

### 5.1 Distinguishing zero from unavailable

-   An audit with successful pages can legitimately receive a score of
    zero when all applicable metrics fail.
-   A crawl with no usable page results cannot produce a meaningful
    score.
-   **Resolution:** The response distinguishes an available score of `0`
    from a score that is `not_available`. The latter is represented
    without inventing a numeric score.

### 5.2 Not-applicable metrics

-   Some pages have no images or no links to check. Treating these cases
    as failures would unfairly reduce the score.
-   **Resolution:** Not-applicable metric results are excluded from the
    score denominator, and the remaining applicable metrics are
    redistributed across the score.

### 5.3 Unverified links and score interpretation

-   In the Notion audit, many destinations were unverified. Since
    unverified destinations are excluded from the healthy-versus-broken
    calculation, the broken-link metric could still receive a full
    score.
-   This is consistent with the scoring rule, but a full score must not
    be interpreted as proof that every discovered link was reachable.
-   **Reporting consideration:** Always display the healthy, broken,
    inaccessible, and unverified counts alongside the metric score.

### 5.4 Empty image alt attributes

-   An empty `alt=""` attribute can be intentional for a decorative
    image.
-   A simple count of empty alt attributes does not prove that every
    such image needs descriptive alternative text.
-   **Resolution in interpretation:** Treat image-alt coverage as an
    audit signal, not as a claim that every empty alt attribute is an
    error. Recommendations should distinguish decorative images from
    informative images.

## 6. Gemini Integration Challenges

### 6.1 API configuration

-   The Gemini API requires a valid API key and model configuration.
-   Standalone test commands initially required the environment file to
    be loaded explicitly, while the FastAPI application loads it at
    startup.
-   **Resolution:** Keep credentials in the local `.env` file, provide
    placeholder values in `.env.example`, and ensure the application
    loads environment configuration before invoking the recommendation
    generator.

### 6.2 AI service failures

-   During the Notion audit, Gemini recommendations were unavailable.
    The SEO audit itself still completed and returned its
    crawler-derived results.
-   **Resolution:** Keep the AI recommendation stage separate from the
    deterministic audit pipeline. If Gemini fails, preserve the SEO
    results and report the recommendation service as unavailable.

### 6.3 Preventing unsupported AI claims

-   SEO measurements and the overall score must be calculated by the
    crawler and scoring logic, not generated by the language model.
-   The recommendation generator should use verified audit findings and
    should not invent URLs, metric values, or issues.
-   **Design decision:** Gemini is used to explain and prioritize
    findings, while the application remains responsible for measurement
    and scoring.

### 6.4 Recommendation quality

-   One recommendation observed during testing suggested adding
    descriptive alt text to all images with empty alt attributes. This
    can be too broad because decorative images may correctly use empty
    alt text.
-   Generated day-based timelines can also imply implementation
    estimates that the audit does not actually know.
-   **Improvement:** Ask the model to distinguish decorative and
    informative images, avoid unsupported effort estimates, and
    prioritize actions using the severity and evidence supplied by the
    audit.

## 7. Testing and Debugging

-   The project uses automated tests for the crawler, site crawler, SEO
    analyzers, scoring, recommendation generation, audit pipeline, and
    API.
-   Network-dependent behavior was tested using controlled or mocked
    responses so that expected outcomes such as 404, 500, redirects,
    timeouts, and connection errors could be checked without relying on
    live websites.
-   After network-related changes, both the focused test module and the
    complete test suite should be run.
-   Example commands:

``` bash
uv run pytest tests/test_broken_link_analyzer.py -v
uv run pytest -v
```

-   A successful live audit alone is not sufficient evidence that all
    edge cases work. Automated tests are needed to make network behavior
    reproducible.

## 8. Live Website Testing Observations

### 8.1 Example Domain

-   The Example Domain test verified the basic audit flow and showed
    that a page can legitimately fail title, meta-description, and H1
    checks.
-   It also exercised not-applicable cases for metrics such as images
    and links.
-   The test helped verify that a low score is different from an
    unavailable score.

### 8.2 Shopify

-   A five-page Shopify audit completed successfully.
-   It crawled five pages and discovered 497 internal links.
-   The reported overall SEO score was **77.86/100**.
-   Gemini successfully generated four recommendations.
-   The results exposed title-length, H1, and image-alt improvement
    opportunities and provided a realistic example for the project
    documentation.

### 8.3 Notion

-   The Notion audit crawled ten pages, with nine successful page
    results and one page that could not be connected to.
-   It discovered 168 links. A large number of link destinations
    remained unverified because of DNS-resolution failures or timeouts.
-   Gemini recommendations were unavailable for this run.
-   This test was useful for checking how the application handles
    partial crawl failures, unverified links, and AI-service failure
    without discarding the rest of the audit.

## 9. Lessons Learned

1.  Network failures must be classified carefully; a timeout or DNS
    failure is not automatically a broken link.
2.  External websites can behave inconsistently, so the application must
    handle timeouts, redirects, and partial crawl failures.
3.  Proxy environment variables can affect local development even after
    the network has changed.
4.  Real credentials must never be committed, including in example
    configuration files.
5.  SEO scoring must distinguish a genuine zero score from an
    unavailable result and must handle not-applicable metrics fairly.
6.  AI should explain and prioritize measured findings, not replace
    deterministic crawling, measurement, or scoring.
7.  A successful live run should be supported by automated tests and
    transparent reporting of limitations.

------------------------------------------------------------------------

**Note:** This document records the issues observed during development
and testing. It does not claim that every external network failure has
been eliminated. Performance-related concurrency changes should only be
described as completed after the focused and full test suites pass.
