from html.parser import HTMLParser

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript', 'template'):
            self.hidden = True
        if tag in ('p', 'br', 'li', 'tr', 'div', 'article', 'section', 'hr', 'title', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript', 'template'):
            self.hidden = False
        if tag in ('p', 'li', 'tr', 'div', 'title', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.parts.append('\n')
        if tag in ('td', 'th'):
            self.parts.append(' ')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data.replace('\n', ' '))

def html_text(data):
    parser = VisibleText()
    try:
        source = data.decode('utf-8-sig')
    except UnicodeError:
        source = data.decode('cp1252', 'replace')
    parser.feed(source)
    parser.close()
    lines = (' '.join(line.split()) for line in ''.join(parser.parts).splitlines())
    return '\n'.join(filter(None, lines)) + '\n'
