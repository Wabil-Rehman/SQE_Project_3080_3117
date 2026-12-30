"""Helpers that read microblog's HTML in the route tests."""
import re
from html import unescape

POST_BODY = re.compile(r'<span id="post\d+">(.*?)</span>', re.S)
PAGE_LINK = re.compile(
    r'<li class="page-item([^"]*)">\s*<a class="page-link" href="([^"]*)">(.*?)</a>', re.S)


def post_texts(response):
    """Texts of the posts or messages on the page, in the order shown."""
    return [unescape(body) for body in POST_BODY.findall(response.text)]


def page_link(response, label):
    """Address of the "Older ..." or "Newer ..." link, or None if disabled."""
    for css_class, address, text in PAGE_LINK.findall(response.text):
        if label in text:
            return None if "disabled" in css_class else unescape(address)
    raise LookupError(f"No '{label}' link on the page")
