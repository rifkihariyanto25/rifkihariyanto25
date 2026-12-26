"""Draws assets/stats.svg from public GitHub data. Run weekly by .github/workflows/stats.yml."""
import collections, json, subprocess

USER = "rifkihariyanto25"
SKIP = {"medifytest", "skills-introduction-to-github", USER}
COLORS = ["#60a5fa", "#4ade80", "#fbbf24", "#f472b6", "#a78bfa", "#94a3b8"]


def get(path):
    return json.loads(subprocess.check_output(["gh", "api", path]))


# search lists only public, non-fork repositories; one page is enough below 100
found = get(f"search/repositories?q=user:{USER}+is:public&per_page=100")
assert found["total_count"] <= 100, "add pagination"
repos = [r for r in found["items"] if r["name"] not in SKIP]

langs = collections.Counter()
for r in repos:
    langs.update(get(f"repos/{USER}/{r['name']}/languages"))
del langs["Jupyter Notebook"]  # its size counts saved outputs, not code
langs["PHP"] += langs.pop("Hack", 0)  # GitHub mislabels some PHP files as Hack
total = sum(langs.values())
assert total, "no language data, keeping the old card"

numbers = [
    (len(repos), "public repositories"),
    (get(f"search/commits?q=author:{USER}&per_page=1")["total_count"], "public commits"),
    (len(langs), "languages used"),
]
top = langs.most_common(5)
top.append(("Other", total - sum(v for _, v in top)))


def text(x, y, s, size, fill, weight=400):
    return (f'<text x="{x}" y="{y}" font-family="-apple-system,\'Segoe UI\',Helvetica,Arial,sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>')


body = '<rect x="1" y="1" width="848" height="168" rx="14" fill="#0b1220" stroke="#24324d"/>'
for i, (n, label) in enumerate(numbers):
    x = 36 + i * 264
    body += text(x, 74, n, 34, "#f1f5f9", 700) + text(x, 98, label, 13, "#94a3b8")
x = 36.0
for (name, v), c in zip(top, COLORS):
    w = 778 * v / total
    body += f'<rect x="{x:.1f}" y="118" width="{w:.1f}" height="8" fill="{c}"/>'
    x += w
for i, ((name, v), c) in enumerate(zip(top, COLORS)):
    x = 36 + i * 132
    body += f'<circle cx="{x + 4}" cy="145" r="4" fill="{c}"/>' + text(x + 14, 149, f"{name} {100 * v / total:.0f}%", 12, "#f1f5f9")

alt = ", ".join(f"{n} {label}" for n, label in numbers)
with open("assets/stats.svg", "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="850" height="170" viewBox="0 0 850 170" role="img" aria-label="{alt}">{body}</svg>\n')
