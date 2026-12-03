import requests
import streamlit as st

from urllib.parse import urlparse


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Marketing Intelligence | SEO Audit",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM THEME
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #080F1C;
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] {
        background-color: #0D1726;
        border-right: 1px solid #1E3048;
    }

    h1, h2, h3 {
        color: #FFFFFF;
    }

    p, label, span {
        color: #D4DFED;
    }

    .dashboard-header {
        padding: 20px 0;
        border-bottom: 1px solid #24364D;
        margin-bottom: 25px;
    }

    .dashboard-subtitle {
        color: #91A6C0;
        font-size: 15px;
    }

    div.stButton > button {
        background-color: #147CE5;
        color: white;
        border: none;
        border-radius: 8px;
        height: 45px;
        font-weight: 600;
        width: 100%;
    }

    div.stButton > button:hover {
        background-color: #0866C5;
        color: white;
    }

    div[data-testid="stMetric"] {
        background-color: #111E30;
        border: 1px solid #24364D;
        padding: 18px;
        border-radius: 10px;
    }

    .section-heading {
        border-bottom: 1px solid #24364D;
        padding-bottom: 10px;
        margin-bottom: 15px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_score(value):
    """Format a numeric score while preserving unavailable values."""
    if value is None:
        return "N/A"

    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return "N/A"


def display_status(status):
    """Render a status returned by the backend."""
    status = str(status or "unknown").lower()

    if status == "pass":
        st.success("PASS")
    elif status == "warning":
        st.warning("WARNING")
    elif status == "fail":
        st.error("FAIL")
    elif status == "not_applicable":
        st.info("NOT APPLICABLE")
    else:
        st.caption(status.replace("_", " ").upper())


def get_score_color(score):
    """Return an indicator for the overall score."""
    if score is None:
        return "⚪"

    try:
        score = float(score)
    except (TypeError, ValueError):
        return "⚪"

    if score >= 80:
        return "🟢"
    if score >= 60:
        return "🟡"
    return "🔴"


def render_page_metric(page, key, label):
    """Render one page-level analyzer result."""
    metric = page.get(key, {})

    if not isinstance(metric, dict):
        st.write(f"**{label}:** No result returned.")
        return

    st.markdown(f"**{label}**")
    display_status(metric.get("status", "unknown"))

    # Show useful fields in a readable form instead of dumping
    # the complete nested object for every analyzer.
    if key == "title":
        st.write(f"Title: {metric.get('title') or 'Missing'}")
        st.write(f"Length: {metric.get('length', 0)} characters")

    elif key == "meta_description":
        st.write(
            f"Description: "
            f"{metric.get('meta_description') or 'Missing'}"
        )
        st.write(f"Length: {metric.get('length', 0)} characters")

    elif key == "h1":
        st.write(f"H1 elements: {metric.get('h1_count', 0)}")
        headings = metric.get("h1_headings", [])
        if headings:
            for heading in headings:
                st.write(f"- {heading}")
        else:
            st.caption("No non-empty H1 headings found.")

    elif key == "image_alt":
        st.write(f"Total images: {metric.get('total_images', 0)}")
        st.write(
            f"Images with non-empty alt: "
            f"{metric.get('images_with_alt', 0)}"
        )
        st.write(
            f"Images with empty alt: "
            f"{metric.get('images_with_empty_alt', 0)}"
        )
        st.write(
            f"Images missing alt attribute: "
            f"{metric.get('images_missing_alt', 0)}"
        )
        coverage = metric.get("alt_coverage_percentage", 0)
        st.write(f"Alt coverage: {format_score(coverage)}%")

    elif key == "canonical":
        st.write(
            f"Canonical URL: {metric.get('canonical_url') or 'Missing'}"
        )
        st.write(f"Canonical tags found: {metric.get('canonical_count', 0)}")

    message = metric.get("message")
    if message:
        st.caption(message)


# --------------------------------------------------
# SIDEBAR CONFIGURATION
# --------------------------------------------------

with st.sidebar:
    st.title("⚙️ Configuration")
    st.caption("SEO audit settings")

    api_url = st.text_input(
        "Backend API URL",
        value="http://127.0.0.1:8000",
    ).strip().rstrip("/")

    max_pages = st.number_input(
        "Maximum Pages",
        min_value=1,
        max_value=20,
        value=5,
        step=1,
    )

    max_depth = st.number_input(
        "Crawl Depth",
        min_value=0,
        max_value=2,
        value=1,
        step=1,
    )

    st.divider()
    st.caption("AI Marketing Intelligence Assistant")
    st.caption("Powered by FastAPI and Gemini")


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="dashboard-header">
        <h1>🚀 Marketing Intelligence</h1>
        <p class="dashboard-subtitle">
            Website SEO analysis and AI-powered marketing recommendations
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# WEBSITE AUDIT INPUT
# --------------------------------------------------

st.subheader("Website SEO Audit")

website_url = st.text_input(
    "Enter Website URL",
    placeholder="https://www.example.com/",
)

st.caption(
    "Enter a publicly accessible website URL to start the SEO audit."
)

run_audit = st.button(
    "🔍 Run SEO Audit",
    use_container_width=True,
)


# --------------------------------------------------
# BACKEND API REQUEST
# --------------------------------------------------

if run_audit:
    parsed_url = urlparse(website_url.strip())
    parsed_api_url = urlparse(api_url)

    if not website_url.strip():
        st.error("Please enter a website URL.")

    elif (
        parsed_url.scheme not in ("http", "https")
        or not parsed_url.hostname
        or parsed_url.username
        or parsed_url.password
    ):
        st.error("Please enter a valid HTTP or HTTPS website URL.")

    elif (
        parsed_api_url.scheme not in ("http", "https")
        or not parsed_api_url.hostname
        or parsed_api_url.username
        or parsed_api_url.password
    ):
        st.error("Please enter a valid backend API URL.")

    else:
        payload = {
            "website_url": website_url.strip(),
            "max_pages": int(max_pages),
            "max_depth": int(max_depth),
        }

        backend_host = parsed_api_url.hostname
        local_hosts = {"localhost", "127.0.0.1", "::1"}

        # Remove the previous result so a failed new request cannot
        # leave an old audit displayed as if it were the latest one.
        st.session_state.pop("audit_data", None)

        try:
            with requests.Session() as session:
                # Local FastAPI connections should not use stale
                # university proxy environment variables.
                if backend_host in local_hosts:
                    session.trust_env = False

                with st.spinner(
                    "Crawling website and analyzing SEO metrics..."
                ):
                    response = session.post(
                        f"{api_url}/audit",
                        json=payload,
                        timeout=300,
                    )

                if response.status_code == 200:
                    try:
                        result = response.json()
                    except ValueError:
                        st.error("The backend returned an invalid JSON response.")
                    else:
                        st.session_state["audit_data"] = result
                        st.success("SEO audit request completed.")

                else:
                    try:
                        error_details = response.json()
                    except ValueError:
                        error_details = response.text

                    st.error(
                        f"Audit failed ({response.status_code}): "
                        f"{error_details}"
                    )

        except requests.exceptions.Timeout:
            st.error(
                "The audit request timed out. "
                "Try reducing the maximum number of pages."
            )

        except requests.exceptions.ConnectionError:
            st.error(
                "Could not connect to the backend. "
                "Make sure the FastAPI server is running."
            )

        except requests.exceptions.RequestException as error:
            st.error(f"Request failed: {error}")


# --------------------------------------------------
# DISPLAY AUDIT RESULTS
# All result sections must remain inside this condition.
# --------------------------------------------------

if "audit_data" in st.session_state:
    audit_data = st.session_state["audit_data"]

    seo_data = audit_data.get("seo", {})
    crawl_data = audit_data.get("crawl", {})
    ai_data = audit_data.get("ai", {})

    score_data = seo_data.get("overall_score", {})

    if isinstance(score_data, dict):
        overall_score = score_data.get("overall_score")
        metric_results = score_data.get("metric_scores", {})
        metric_details = score_data.get("metric_details", {})
        applicable_metrics = score_data.get("applicable_metrics", [])
        not_applicable_metrics = score_data.get(
            "not_applicable_metrics", []
        )
        score_status = score_data.get("score_status", "unknown")
    else:
        overall_score = score_data
        metric_results = seo_data.get("metric_scores", {})
        metric_details = {}
        applicable_metrics = []
        not_applicable_metrics = []
        score_status = "unknown"

    st.divider()

    # --------------------------------------------------
    # AUDIT OVERVIEW
    # --------------------------------------------------

    st.subheader("📌 Audit Overview")

    st.write(
        f"**Website:** {audit_data.get('website', 'Unknown')}"
    )

    overview_col1, overview_col2, overview_col3 = st.columns(3)

    with overview_col1:
        st.metric("Pages Crawled", crawl_data.get("pages_crawled", 0))

    with overview_col2:
        st.metric(
            "Discovered Links",
            crawl_data.get("discovered_links_count", 0),
        )

    with overview_col3:
        st.metric("Maximum Pages", crawl_data.get("max_pages", 0))

    failed_pages = [
        page for page in crawl_data.get("pages", [])
        if page.get("status_code") is None
        or page.get("error") is not None
    ]

    if failed_pages:
        with st.expander("Crawl errors", expanded=True):
            for page in failed_pages:
                st.write(f"**{page.get('url', 'Unknown URL')}**")
                st.error(page.get("error") or "Page could not be fetched.")

    # --------------------------------------------------
    # OVERALL SEO SCORE
    # --------------------------------------------------

    st.divider()
    st.subheader("📊 Overall SEO Performance")

    if overall_score is not None:
        score_value = float(overall_score)

        score_col, progress_col = st.columns([1, 2])

        with score_col:
            st.metric(
                "Overall SEO Score",
                f"{get_score_color(score_value)} "
                f"{format_score(score_value)} / 100",
            )

        with progress_col:
            st.progress(max(0.0, min(score_value / 100.0, 1.0)))
            st.caption("Score calculated by the backend SEO scoring engine.")

    else:
        st.warning("An overall SEO score is currently unavailable.")
        st.caption(f"Score status: {score_status}")

    # --------------------------------------------------
    # FIVE SEO METRICS
    # --------------------------------------------------

    st.divider()
    st.subheader("🔍 SEO Metrics")

    metric_names = {
        "title": "Title Analysis",
        "meta_description": "Meta Description",
        "broken_links": "Broken Links",
        "h1": "H1 Headings",
        "image_alt": "Image Alt Text",
    }

    metric_columns = st.columns(3)

    for index, (key, label) in enumerate(metric_names.items()):
        with metric_columns[index % 3]:
            st.markdown(f"**{label}**")

            metric_value = metric_results.get(key)

            if key in not_applicable_metrics or metric_value is None:
                st.metric("Score", "N/A")
                st.info("Not applicable for this audit.")
                continue

            st.metric("Score", f"{float(metric_value):.2f} / 20")

            # The scoring engine returns a score, while page analyzers
            # return pass/warning/fail. This score-based label is only
            # a visual summary; the numeric score remains authoritative.
            if float(metric_value) >= 20:
                st.success("FULL SCORE")
            elif float(metric_value) > 0:
                st.warning("PARTIAL SCORE")
            else:
                st.error("ZERO SCORE")

            details = metric_details.get(key, {})
            if details:
                valid_pages = details.get("valid_pages")
                total_pages = details.get("total_pages")
                if valid_pages is not None and total_pages is not None:
                    st.caption(f"Valid pages: {valid_pages} / {total_pages}")

    st.caption(
        "Each applicable metric contributes up to 20 points. "
        "Not-applicable metrics are handled by the backend scoring engine."
    )

    # --------------------------------------------------
    # PAGE-LEVEL FINDINGS
    # --------------------------------------------------

    st.divider()
    st.subheader("📄 Page-Level Analysis")

    page_results = seo_data.get("page_results", [])

    if page_results:
        for index, page in enumerate(page_results, start=1):
            page_url = page.get("url", "Unknown URL")

            with st.expander(f"Page {index}: {page_url}"):
                st.write(f"**HTTP Status:** {page.get('status_code', 'Unknown')}")

                render_page_metric(page, "title", "Title Analysis")
                st.divider()

                render_page_metric(
                    page,
                    "meta_description",
                    "Meta Description",
                )
                st.divider()

                render_page_metric(page, "h1", "H1 Analysis")
                st.divider()

                render_page_metric(
                    page,
                    "image_alt",
                    "Image Alt Text Analysis",
                )
                st.divider()

                render_page_metric(
                    page,
                    "canonical",
                    "Canonical Tag Analysis",
                )
    else:
        st.info("No successful pages are available for page-level analysis.")

    # --------------------------------------------------
    # BROKEN LINK ANALYSIS
    # --------------------------------------------------

    st.divider()
    st.subheader("🔗 Broken Link Analysis")

    broken_link_data = seo_data.get("broken_links", {})

    link_columns = st.columns(4)

    link_metrics = [
        ("Total Unique", "total_unique_links"),
        ("Healthy", "healthy_links"),
        ("Broken", "broken_links"),
        ("Inaccessible", "inaccessible_links"),
    ]

    for column, (label, key) in zip(link_columns, link_metrics):
        with column:
            st.metric(label, broken_link_data.get(key, 0))

    st.caption(
        f"Unverified links: "
        f"{broken_link_data.get('unverified_links', 0)}"
    )

    total_unique_links = broken_link_data.get("total_unique_links", 0)

    if total_unique_links == 0:
        st.info(
            "No internal links were discovered. "
            "Broken-link evaluation is not applicable."
        )
    else:
        broken_details = broken_link_data.get(
            "broken_link_details",
            [],
        )

        if broken_details:
            st.markdown("#### Broken Link Details")

            for item in broken_details:
                with st.expander(item.get("url", "Unknown URL")):
                    st.write(
                        f"HTTP Status: {item.get('status_code', 'Unknown')}"
                    )
                    st.write("Source Pages:")
                    for source in item.get("source_pages", []):
                        st.write(f"- {source}")
        else:
            st.success("No broken links were detected.")

        for category, heading in [
            ("inaccessible_link_details", "Inaccessible Links"),
            ("unverified_link_details", "Unverified Links"),
        ]:
            details = broken_link_data.get(category, [])

            if details:
                st.markdown(f"#### {heading}")
                for item in details:
                    st.write(f"- {item.get('url', 'Unknown URL')}")
                    if item.get("error"):
                        st.caption(item["error"])

    # --------------------------------------------------
    # AI RECOMMENDATIONS
    # --------------------------------------------------

    st.divider()
    st.subheader("🤖 AI Marketing Recommendations")

    ai_status = ai_data.get("status", "unknown")
    recommendations = ai_data.get("recommendations", [])

    if ai_status == "success" and recommendations:
        for index, recommendation in enumerate(recommendations, start=1):
            priority = str(
                recommendation.get("priority", "medium")
            ).upper()

            with st.container(border=True):
                st.markdown(
                    f"### {index}. "
                    f"{recommendation.get('issue', 'SEO improvement')}"
                )
                st.caption(f"Priority: {priority}")

                st.write(
                    recommendation.get(
                        "reason",
                        "No explanation provided.",
                    )
                )

                st.markdown("**Recommended Action**")
                st.write(
                    recommendation.get(
                        "recommended_action",
                        "No action provided.",
                    )
                )

                st.caption(
                    "Suggested timeline: "
                    + recommendation.get(
                        "suggested_timeline",
                        "Not specified",
                    )
                )

                affected_pages = recommendation.get("affected_pages", [])
                if affected_pages:
                    st.markdown("**Affected Pages**")
                    for page_url in affected_pages:
                        st.write(f"- {page_url}")

    elif ai_status == "success":
        st.info("No actionable AI recommendations were generated.")

    else:
        st.warning(
            "AI recommendations are currently unavailable. "
            "The SEO audit results are still available."
        )
        ai_error = ai_data.get("error") or ai_data.get("message")
        if ai_error:
            st.caption(f"Reason: {ai_error}")
        else:
            st.caption("Check your Gemini API key and model configuration.")

    # --------------------------------------------------
    # DEBUG RESPONSE
    # --------------------------------------------------

    with st.expander("View Raw API Response"):
        st.json(audit_data)