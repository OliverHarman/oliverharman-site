"""Post-render step for the paper archive (run by Quarto after every render).

Each archive page holds a paper's summary and citation, with the full text as a PDF
beside it. Quarto's google-scholar option labels the page's own URL
citation_fulltext_html_url, which would tell Google Scholar the page is the full text.
This relabels it citation_abstract_html_url, so Scholar takes citation_pdf_url as the
full text.
"""
import os
import pathlib

out_dir = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
for page in (out_dir / "archive").glob("*/index.html"):
    html = page.read_bytes()
    fixed = html.replace(b'name="citation_fulltext_html_url"', b'name="citation_abstract_html_url"')
    # Quarto escapes a straight apostrophe in citation tags twice ("&amp;amp;#039;"),
    # which Scholar would read literally; use a typographic apostrophe instead.
    fixed = fixed.replace(b"&amp;amp;#039;", "\u2019".encode("utf-8"))
    if fixed != html:
        page.write_bytes(fixed)
