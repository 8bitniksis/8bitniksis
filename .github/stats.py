"""Render public GitHub totals, excluding forks from repository and language counts."""
import base64
import json
import subprocess
from pathlib import Path


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))


def pull_requests(query):
    data = api("search/issues?q=is:public+is:pr+author:8bitniksis" + query + "&per_page=1")
    if data["incomplete_results"]:
        raise RuntimeError("Incomplete pull request search")
    return data["total_count"]


repos = []
page = 1
while True:
    batch = api(f"users/8bitniksis/repos?type=owner&per_page=100&page={page}")
    repos.extend(repo for repo in batch if not repo["fork"] and not repo["private"])
    if len(batch) < 100:
        break
    page += 1

counts = [len(repos), len({repo["language"] for repo in repos if repo["language"]}),
          pull_requests(""), pull_requests("+is:merged")]
assert counts[0] > 0 and counts[2] >= counts[3] >= 0
labels = ["Original repos", "Languages", "Pull requests", "Merged PRs"]
frame = base64.b64encode(Path(__file__).with_name("frame.jpg").read_bytes()).decode()
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="202" viewBox="0 0 1000 202">',
       '<defs><linearGradient id="gold" x2="0" y2="1">'
       '<stop stop-color="#fff5d5"/><stop offset=".6" stop-color="#f2d394"/>'
       '<stop offset="1" stop-color="#c88a48"/></linearGradient>',
       f'<image id="frame" width="244" height="202" preserveAspectRatio="none" href="data:image/jpeg;base64,{frame}"/></defs>',
       '<g text-anchor="middle" font-family="Georgia,serif">']
for i, (count, label) in enumerate(zip(counts, labels, strict=True)):
    size = min(90, 300 // len(str(count)))
    svg.append(f'<g transform="translate({252 * i} 0)"><use href="#frame"/>')
    svg.append(f'<text x="122" y="90" dominant-baseline="central" fill="url(#gold)" font-family="Times New Roman,serif" font-size="{size}" font-weight="bold">{count}</text>')
    svg.append(f'<text x="122" y="181" fill="#fff0cf" font-size="29">{label}</text></g>')
svg.append("</g></svg>")
Path("assets/stats.svg").write_bytes(("\n".join(svg) + "\n").encode())
