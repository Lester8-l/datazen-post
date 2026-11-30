"""Read card text and its source fields from the actual HTML structure."""

from dataclasses import dataclass, field
from html.parser import HTMLParser


VOID = set("area base br col embed hr img input link meta param source track wbr".split())
BLOCK = set("address article aside blockquote br dd div dl dt figcaption figure footer h1 h2 h3 h4 h5 h6 header hr li main nav ol p pre section table td th tr ul".split())
HIDDEN = {"head", "noscript", "script", "style", "template"}


@dataclass
class Card:
    filename: str
    text: list[str] = field(default_factory=list)
    sources: list[list[str]] = field(default_factory=list)

    def visible_text(self):
        return compact(self.text)

    def source_texts(self):
        return [compact(source) for source in self.sources]


def compact(parts):
    return " ".join("".join(parts).split())


@dataclass
class Context:
    tag: str
    card: Card | None
    source: list[str] | None
    hidden: bool


class CardParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cards = []
        self.stack = [Context("", None, None, False)]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        parent = self.stack[-1]
        hidden = parent.hidden or tag in HIDDEN or "hidden" in attrs
        card, source = parent.card, parent.source
        if "card" in classes and not hidden:
            card = Card(attrs.get("data-filename") or "")
            self.cards.append(card)
            source = None
        if card is not None and "src" in classes and not hidden and source is None:
            source = []
            card.sources.append(source)
        self.stack.append(Context(tag, card, source, hidden))
        if tag in BLOCK:
            self.handle_data(" ")
        if tag in VOID:
            self.stack.pop()

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                if tag in BLOCK:
                    self.handle_data(" ")
                del self.stack[i:]
                break

    def handle_data(self, data):
        context = self.stack[-1]
        if context.hidden or context.card is None:
            return
        context.card.text.append(data)
        if context.source is not None:
            context.source.append(data)


def read_cards(raw):
    parser = CardParser()
    parser.feed(raw)
    parser.close()
    if not parser.cards:
        raise ValueError("找不到可檢查嘅 .card 卡片，請核對 deck HTML 結構。")
    return parser.cards
