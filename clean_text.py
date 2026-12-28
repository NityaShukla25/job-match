import html

from bs4 import BeautifulSoup


def clean_text(raw):
    page = html.unescape(raw)
    text = BeautifulSoup(page, "html.parser").get_text(" ")
    return " ".join(text.split())
