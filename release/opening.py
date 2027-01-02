"""Lead with the observed answer changes and a direct link to the saved graph."""
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
evidence = Path("FINDINGS.md").read_text()
assert all(value in evidence for value in ("9 of 1,288", "28 of 4,088", "inconclusive", "49 sparse", "49 dense"))
start = html.index('          <p class="lede">')
end = html.index('\n        </div>', start)
background = html[start:end]
button = '          <button id="open-saved" type="button" class="primary">Open this graph on the bench</button>'
assert html.count(button) == 1
opening = '''          <p class="opening-result">Swapping TRAIL and ALL SHORTEST changed the answer for <strong>9 of 1,288</strong> eligible tuples on sparse graphs and <strong>28 of 4,088</strong> on dense graphs. The per-graph comparison was inconclusive about whether density increases that rate.</p>
          <p><button id="open-saved" type="button" class="primary">Compare a saved graph</button></p>
          <details>
            <summary>What the two orders do and how we tested them</summary>
''' + background + '''
          </details>'''
page.write_text((html[:start] + opening + html[end:]).replace(button + '\n', '', 1))
