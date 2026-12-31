"""Build the static homepage using only the Python standard library."""
import json
from shutil import copyfile
from html import escape
from pathlib import Path
from string import Template

HOME = Path(__file__).resolve().parent
IMAGES = {
    "https://rain.arcfog.com/": "rain",
    "https://eventsg.arcfog.com/": "events",
    "https://rvm.arcfog.com/": "recycling",
}


def link(label, url):
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def render(data):
    projects = data["projects"]
    items = projects["items"]
    nav = [
        link(label, url) for label, url in data["nav"]
        if items or url != "#projects"
    ]
    values = []
    for title, body in data["philosophy"]["values"]:
        if not items:
            body = body.split(". ", 1)[0] + "."
        values.append(f'<div><h3>{escape(title)}</h3><p>{escape(body)}</p></div>')

    features = ""
    if items:
        cards = []
        for item in items:
            if "symbol" in item:
                artwork = f'<span class="symbol" aria-hidden="true">{escape(item["symbol"])}</span>'
            else:
                image = IMAGES[item["url"]]
                artwork = f'<img src="/home/{image}.webp" alt="" width="109" height="109">'
            cards.append(f'''<article>
          <a class="project" href="{escape(item["url"])}">
            {artwork}
            <div><strong>{escape(item["title"])}</strong><p>{escape(item["body"])}</p></div>
          </a>
          <h3>{escape(item["question"])}</h3>
          <p>{escape(item["behind"])}</p>
        </article>''')
        story = data["story"]
        features = f'''<section id="projects" class="wrap">
      <h2>{escape(projects["title"])}</h2>
      <p class="lead">{escape(projects["intro"])}</p>
      <h3 class="label">{escape(projects["behindTitle"])}</h3>
      <div class="columns projects" role="group" aria-label="Side projects">
        {chr(10).join(cards)}
      </div>
    </section>
    <section id="story" class="wrap split">
      <div>
        <p class="label">{escape(story["label"])}</p>
        <h2>{escape(story["title"])}</h2>
      </div>
      <div>
        <p>{escape(story["body"])}</p>
        <div class="links">{" ".join(link(*pair) for pair in story["links"])}</div>
      </div>
    </section>'''

    fields = {
        f"{key}_{name}": escape(value)
        for key in ("meta", "hero", "philosophy", "about")
        for name, value in data[key].items() if isinstance(value, str)
    }
    first, second = data["hero"]["lines"]
    template = Template((HOME / "homepage.html.in").read_text())
    svg = (HOME.parent / "SVG/ArcFog-Mark-Dark.svg").read_text()
    mark = svg[svg.index("<g "):svg.index("</svg>")]
    return template.substitute(
        mark=mark,
        **fields, first=escape(first), second=escape(second),
        nav=" ".join(nav), values="\n".join(values), features=features,
        footer=escape(data["footer"]),
    )


if __name__ == "__main__":
    content = json.loads((HOME / "homepage.en.json").read_text())
    html = render(content)
    (HOME / "index.html").write_text(html)
    (HOME.parent / "arcfog-home" / "index.html").write_text(html)

    # GitHub Pages serves project sites below the repository name.
    docs = HOME.parent / "docs"
    (docs / "home").mkdir(parents=True, exist_ok=True)
    pages_html = html.replace('src="/home/', 'src="home/').replace("url('/home/", "url('home/")
    for icon in ("favicon.svg", "apple-touch-icon.png"):
        copyfile(HOME.parent / "arcfog-home" / icon, docs / icon)
        pages_html = pages_html.replace(f'href="/{icon}"', f'href="{icon}"')
    for asset in ("ArcFog-Horizontal-Color.svg", "bay.webp", "rain.webp", "events.webp", "recycling.webp"):
        copyfile(HOME / asset, docs / "home" / asset)
    (docs / "index.html").write_text(pages_html)
    (docs / ".nojekyll").touch()
