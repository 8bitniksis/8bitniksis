"""Render public GitHub totals, excluding forks from repository and language counts."""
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
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="152" viewBox="0 0 1000 152">',
       '<rect width="1000" height="152" fill="#0b2419"/>',
       '<path d="M250 25V127M500 25V127M750 25V127" stroke="#917043"/>',
       '<g text-anchor="middle" font-family="Georgia,serif">']
for i, (count, label) in enumerate(zip(counts, labels, strict=True)):
    x = 125 + 250 * i
    svg.append(f'<text x="{x}" y="80" fill="#f3d399" font-size="66">{count}</text>')
    svg.append(f'<text x="{x}" y="124" fill="#eee5d3" font-size="27">{label}</text>')
svg.append("</g></svg>")
Path("assets/stats.svg").write_bytes(("\n".join(svg) + "\n").encode())
