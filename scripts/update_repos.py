"""Rewrite the README block with the 5 most recently pushed public, non-fork repos.

Palette: #0E1726 (chocolate), #F59E0B (copper), #F1F5F9 (cream).
"""
import hashlib, html, json, os, re, textwrap, urllib.request

USER = os.environ.get("GH_USER", "peter14l")
START, END = "<!-- FAB:START -->", "<!-- FAB:END -->"
COUNT = 5


def fetch():
    req = urllib.request.Request(
        f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=100",
        headers={"Accept": "application/vnd.github+json"},
    )
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def card(i, r):
    d = " ".join((r["description"] or "Fresh off the bench. Datasheet pending.").split())
    lines = textwrap.wrap(d, 92)[:2]
    body = "".join(f'<text x="96" y="{66 + n * 20}" font-size="14" fill="#F1F5F9" fill-opacity=".72">{html.escape(t)}</text>'
                   for n, t in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 118" font-family="ui-monospace,Menlo,Consolas,monospace">
<style>.s{{stroke-dasharray:60 2000;animation:s 5s linear infinite {i * .4}s}}@keyframes s{{from{{stroke-dashoffset:2060}}to{{stroke-dashoffset:0}}}}@media (prefers-reduced-motion:reduce){{.s{{display:none}}}}</style>
<rect x="2" y="2" width="896" height="114" rx="14" fill="#0E1726" stroke="#F59E0B" stroke-opacity=".4"/>
<rect class="s" x="2" y="2" width="896" height="114" rx="14" fill="none" stroke="#F59E0B" stroke-width="3"/>
<text x="46" y="70" font-size="30" text-anchor="middle" fill="#F59E0B">0{i}</text>
<text x="96" y="38" font-size="19" font-weight="700" fill="#F1F5F9">{html.escape(r["name"])}</text>
{body}
<text x="872" y="36" font-size="13" text-anchor="end" fill="#F59E0B">{html.escape(r["language"] or "mixed")}</text>
<text x="872" y="102" font-size="12" text-anchor="end" fill="#F59E0B">pushed {r["pushed_at"][:10]}</text></svg>'''


def render(repos):
    picked = [r for r in repos
              if not (r["fork"] or r["private"]) and r["name"].lower() != USER.lower()][:COUNT]
    os.makedirs("assets/lots", exist_ok=True)
    out = []
    for i, r in enumerate(picked, 1):
        image = card(i, r)
        with open(f"assets/lots/lot-{i}.svg", "w", encoding="utf-8") as f:
            f.write(image)
        v = hashlib.md5(image.encode()).hexdigest()[:8]
        out.append(f'<a href="{r["html_url"]}"><img src="assets/lots/lot-{i}.svg?v={v}" '
                   f'width="100%" alt="{html.escape(r["name"])}"></a>')
    return "\n".join(out)


def main():
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    if START not in readme or END not in readme:
        raise SystemExit("README markers missing")
    block = f"{START}\n{render(fetch())}\n{END}"
    new = re.sub(f"{START}.*?{END}", lambda _: block, readme, flags=re.S)
    if new != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(new)


if __name__ == "__main__":
    main()
