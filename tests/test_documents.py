import re

from screener_mcp.tools.documents import (
    _parse_concall_ai_summary,
    _parse_earnings_calls,
)


def test_parse_latest_recording_only_concall_ai_summary():
    html = """
    <section id="documents">
      <div class="concalls">
        <ul class="list-links">
          <li>
            <div class="ink-600 font-size-15">Oct 2026</div>
            <div class="button-chip">Transcript</div>
            <button data-url="/concalls/summary/23336015/"
                    class="button-chip">AI Summary</button>
          </li>
          <li>
            <div class="ink-600 font-size-15">Jul 2026</div>
            <a href="/transcripts/jul-2026.pdf" title="Raw Transcript">Transcript</a>
            <button data-url="/concalls/summary/23248824/"
                    class="button-chip">AI Summary</button>
          </li>
        </ul>
      </div>
    </section>
    """

    calls = _parse_earnings_calls(html)

    assert calls[0]["quarter"] == "Oct 2026"
    assert calls[0]["url"] is None
    assert calls[0]["ai_summary_url"] == "/concalls/summary/23336015/"


def test_parse_earnings_calls_sorts_any_period_latest_first():
    html = """
    <section id="documents">
      <div class="concalls">
        <ul class="list-links">
          <li>
            <div class="ink-600">Jan 2025</div>
            <button data-url="/concalls/summary/101/">AI Summary</button>
          </li>
          <li>
            <div class="ink-600">Sep 2026</div>
            <button data-url="/concalls/summary/303/">AI Summary</button>
          </li>
          <li>
            <div class="ink-600">Mar 2026</div>
            <button data-url="/concalls/summary/202/">AI Summary</button>
          </li>
        </ul>
      </div>
    </section>
    """

    calls = _parse_earnings_calls(html)

    assert calls[0]["quarter"] == "Sep 2026"
    assert calls[0]["ai_summary_url"] == "/concalls/summary/303/"


def test_parse_concall_ai_summary_returns_text_not_html():
    html = """
    <html>
      <body>
        <h1 class="h2">Concall Summary - CEAT - Oct 2026</h1>
        <article>
          <h1>Margin outlook</h1>
          <ul>
            <li><strong>Q3 price hikes</strong> will continue:
              <ul><li>frequent but in <strong>low doses</strong></li></ul>
            </li>
          </ul>
          <hr>
          <h1>Actionable takeaways</h1>
          <p>Margin restoration is the central agenda.</p>
        </article>
      </body>
    </html>
    """

    parsed = _parse_concall_ai_summary(html)

    assert parsed["title"] == "Concall Summary - CEAT - Oct 2026"
    assert not re.search(r"<[^>]+>", parsed["summary"])
    assert "# Margin outlook" in parsed["summary"]
    assert "- **Q3 price hikes** will continue:" in parsed["summary"]
    assert "  - frequent but in **low doses**" in parsed["summary"]
    assert "Margin restoration is the central agenda." in parsed["summary"]
