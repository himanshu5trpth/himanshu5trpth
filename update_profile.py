"""Generate dark and light SVG profile cards for GitHub.

This script collects GitHub account statistics through the GraphQL API.
It renders two SVG files: dark_mode.svg and light_mode.svg.
"""

import html
import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone

USER = "himanshu5trpth"
JOINED_YEAR = 2020
CARD_WIDTH = 940
CARD_HEIGHT = 734
RIGHT_X = 418
LINE_WIDTH = 61

# Use GITHUB_TOKEN for contribution counts and ACCESS_TOKEN for private repo stats.
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("ACCESS_TOKEN") or ""
PRIV_TOKEN = os.environ.get("ACCESS_TOKEN") or TOKEN


def graphql(query, variables=None, token=None):
    """Run a GraphQL query against the GitHub API and return the data object."""
    active_token = token or TOKEN
    payload = {"query": query, "variables": variables or {}}

    if active_token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {active_token}",
                "Accept": "application/vnd.github+json",
            },
        )
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode("utf-8") or "{}")
    else:
        proc = subprocess.run(
            ["gh", "api", "graphql", "--input", "-"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=True,
        )
        body = json.loads(proc.stdout or "{}")

    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


LOC_QUERY = """
query($owner: String!, $name: String!, $id: ID!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef {
      target {
        ... on Commit {
          history(first: 100, author: {id: $id}, after: $cursor) {
            pageInfo { hasNextPage endCursor }
            nodes { additions deletions }
          }
        }
      }
    }
  }
}
"""


def count_lines_of_code(repo_names, user_id):
    """Count total added, deleted, and net lines across default branches."""
    added = 0
    deleted = 0
    for name in repo_names:
        cursor = None
        try:
            while True:
                data = graphql(
                    LOC_QUERY,
                    {"owner": USER, "name": name, "id": user_id, "cursor": cursor},
                    token=PRIV_TOKEN,
                )
                ref = data["repository"]["defaultBranchRef"]
                if ref is None:
                    break
                history = ref["target"]["history"]
                added += sum(node["additions"] for node in history["nodes"])
                deleted += sum(node["deletions"] for node in history["nodes"])
                if not history["pageInfo"]["hasNextPage"]:
                    break
                cursor = history["pageInfo"]["endCursor"]
        except Exception as err:
            print(f"Skip LOC count for {name}: {err}")
    return {"loc_add": added, "loc_del": deleted, "loc": added - deleted}


def fetch_stats():
    """Collect commit, repository, and line-of-code counts."""
    current_year = datetime.now(timezone.utc).year
    year_blocks = "\n".join(
        f'y{year}: contributionsCollection(from: "{year}-01-01T00:00:00Z", '
        f'to: "{year + 1}-01-01T00:00:00Z") '
        "{ totalCommitContributions restrictedContributionsCount }"
        for year in range(JOINED_YEAR, current_year + 1)
    )
    contrib = graphql(
        f'query {{ user(login: "{USER}") {{ {year_blocks} }} }}',
        token=PRIV_TOKEN,
    )["user"]
    commits = sum(
        entry["totalCommitContributions"] + entry["restrictedContributionsCount"]
        for entry in contrib.values()
    )

    repo_nodes = []
    repo_total = 0
    user_id = None
    cursor = None
    while True:
        user_data = graphql(
            """
            query($login: String!, $cursor: String) {
              user(login: $login) {
                id
                repositories(first: 100, ownerAffiliations: OWNER, after: $cursor) {
                  totalCount
                  pageInfo { hasNextPage endCursor }
                  nodes { name isFork stargazerCount }
                }
              }
            }
            """,
            {"login": USER, "cursor": cursor},
            token=PRIV_TOKEN,
        )["user"]
        user_id = user_data["id"]
        repos_page = user_data["repositories"]
        repo_total = repos_page["totalCount"]
        repo_nodes.extend(repos_page["nodes"])
        if not repos_page["pageInfo"]["hasNextPage"]:
            break
        cursor = repos_page["pageInfo"]["endCursor"]

    stats = {
        "repos": repo_total,
        "stars": sum(node["stargazerCount"] for node in repo_nodes),
        "commits": commits,
    }
    owned_repos = [node["name"] for node in repo_nodes if not node["isFork"]]
    stats.update(count_lines_of_code(owned_repos, user_id))
    return stats


PALETTES = {
    "dark": {
        "bg": "#0d1117",
        "bar": "#161b22",
        "pill": "#161b22",
        "border": "#30363d",
        "art": "#8b949e",
        "h": "#58a6ff",
        "k": "#ffa657",
        "v": "#c9d1d9",
        "d": "#484f58",
        "g": "#3fb950",
        "r": "#f85149",
        "dot1": "#f85149",
        "dot2": "#d29922",
        "dot3": "#3fb950",
    },
    "light": {
        "bg": "#ffffff",
        "bar": "#f6f8fa",
        "pill": "#f6f8fa",
        "border": "#d0d7de",
        "art": "#57606a",
        "h": "#0969da",
        "k": "#953800",
        "v": "#24292f",
        "d": "#afb8c1",
        "g": "#1a7f37",
        "r": "#cf222e",
        "dot1": "#cf222e",
        "dot2": "#9a6700",
        "dot3": "#1a7f37",
    },
}


def render_diagram(mode, p):
    """Build the closed-loop cognitive, multi-agent, NeSy, world-model, and governance SVG."""
    h = p["h"]
    k = p["k"]
    g = p["g"]
    d = p["d"]
    v = p["v"]
    art = p["art"]
    bg = p["bg"]
    pill = p["pill"]

    return f"""
<defs>
  <marker id="arr-h-{mode}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M1 1 L9 5 L1 9 Z" fill="{h}"/>
  </marker>
  <marker id="arr-k-{mode}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M1 1 L9 5 L1 9 Z" fill="{k}"/>
  </marker>
  <marker id="arr-g-{mode}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M1 1 L9 5 L1 9 Z" fill="{g}"/>
  </marker>
</defs>
<g id="closed-loop-architecture-{mode}">
  <!-- 1. META-COGNITION (Executive Control & Routing) -->
  <rect x="78" y="56" width="286" height="46" rx="9" fill="{pill}" stroke="{k}" stroke-width="1.6"/>
  <text x="221" y="75" text-anchor="middle" fill="{k}" font-size="11px" font-weight="700">META-COGNITION</text>
  <text x="221" y="92" text-anchor="middle" fill="{art}" font-size="10px">Task Routing · Epistemic Gate (NR ≠ NO)</text>

  <!-- Arrow: Meta-Cognition -> Multi-Agent -->
  <line x1="221" y1="102" x2="221" y2="128" stroke="{k}" stroke-width="1.6" marker-end="url(#arr-k-{mode})"/>
  <text x="230" y="119" fill="{art}" font-size="9.5px">route &amp; steer</text>

  <!-- 2. MULTI-AGENT SYSTEM -->
  <rect x="78" y="132" width="286" height="54" rx="9" fill="{pill}" stroke="{h}" stroke-width="1.6"/>
  <text x="221" y="150" text-anchor="middle" fill="{h}" font-size="11px" font-weight="700">MULTI-AGENT SYSTEM</text>
  <rect x="92" y="158" width="58" height="20" rx="5" fill="{bg}" stroke="{h}" stroke-width="1.2"/>
  <text x="121" y="172" text-anchor="middle" fill="{v}" font-size="10px">Agent₁</text>
  <text x="160" y="172" text-anchor="middle" fill="{k}" font-size="10px">⇄</text>
  <rect x="170" y="158" width="58" height="20" rx="5" fill="{bg}" stroke="{h}" stroke-width="1.2"/>
  <text x="199" y="172" text-anchor="middle" fill="{v}" font-size="10px">Agent₂</text>
  <text x="238" y="172" text-anchor="middle" fill="{k}" font-size="10px">⇄</text>
  <rect x="248" y="158" width="58" height="20" rx="5" fill="{bg}" stroke="{h}" stroke-width="1.2"/>
  <text x="277" y="172" text-anchor="middle" fill="{v}" font-size="10px">Agentₙ</text>
  <text x="334" y="172" text-anchor="middle" fill="{g}" font-size="9.5px">AII</text>

  <!-- Arrows: Multi-Agent -> Neural Cortex (propose) & Symbolic Circuit (verify) -->
  <line x1="158" y1="186" x2="158" y2="216" stroke="{k}" stroke-width="1.6" marker-end="url(#arr-k-{mode})"/>
  <text x="148" y="205" text-anchor="end" fill="{k}" font-size="9.5px">propose</text>
  <line x1="284" y1="186" x2="284" y2="216" stroke="{h}" stroke-width="1.6" marker-end="url(#arr-h-{mode})"/>
  <text x="294" y="205" fill="{h}" font-size="9.5px">verify</text>

  <!-- 3. NEURO-SYMBOLIC SPLIT BRAIN (Neural Cortex Left <-> PCB Circuit Right) -->
  <!-- Left Hemisphere: Organic Brain Cortex -->
  <path d="M214 222
           C184 220, 156 238, 146 266
           C124 276, 112 304, 118 332
           C102 350, 102 386, 118 408
           C112 432, 124 462, 148 474
           C158 498, 184 510, 204 512
           C210 512, 214 506, 214 498 Z"
        fill="{k}" fill-opacity="0.12" stroke="{k}" stroke-width="2.3" stroke-linejoin="round"/>
  <g fill="none" stroke="{k}" stroke-width="2" stroke-linecap="round">
    <path d="M206 246 C182 246, 170 260, 174 278 C178 292, 194 292, 204 284"/>
    <path d="M148 274 C158 286, 154 306, 136 310"/>
    <path d="M124 338 C144 332, 166 342, 172 360 C178 376, 160 390, 142 384"/>
    <path d="M206 320 C186 320, 180 340, 194 356 C202 366, 204 382, 188 394 C174 404, 154 402, 138 414"/>
    <path d="M124 428 C142 438, 164 436, 180 426 C194 418, 204 432, 198 448 C192 462, 172 462, 158 456"/>
    <path d="M152 478 C172 476, 188 486, 186 500"/>
  </g>
  <text x="158" y="528" text-anchor="middle" fill="{k}" font-size="9.5px" font-weight="600">NEURAL (LLM · ITI)</text>

  <!-- Right Hemisphere: PCB Circuit & Symbolic Logic -->
  <path d="M228 222
           L262 226 L290 248 L302 278 L322 308 L326 350
           L334 374 L322 414 L318 454 L294 484 L268 506 L236 512 L228 504 Z"
        fill="{h}" fill-opacity="0.09" stroke="{h}" stroke-width="2.3" stroke-linejoin="round"/>
  <g fill="none" stroke="{h}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M228 254 H256 L274 272 V304"/>
    <path d="M256 254 L270 240"/>
    <path d="M228 292 H250 L264 306 H300"/>
    <path d="M274 304 L292 322 V350 L306 364"/>
    <path d="M228 338 H258 L274 354"/>
    <path d="M228 372 H254"/>
    <path d="M298 372 H322"/>
    <path d="M228 410 H258 L274 394"/>
    <path d="M274 394 L294 414 V444 L276 462"/>
    <path d="M228 448 H256 L270 462 V490"/>
    <path d="M256 448 L274 430 H304"/>
    <path d="M228 484 H248 L262 498"/>
  </g>
  <rect x="254" y="355" width="44" height="34" rx="5" fill="{bg}" stroke="{h}" stroke-width="1.9"/>
  <text x="276" y="376" text-anchor="middle" fill="{h}" font-size="10.5px" font-weight="700">IF→✓</text>
  <g stroke="{h}" stroke-width="1.8">
    <circle cx="270" cy="240" r="3.5" fill="{bg}"/>
    <circle cx="274" cy="272" r="3.5" fill="{h}"/>
    <circle cx="300" cy="306" r="3.5" fill="{bg}"/>
    <circle cx="322" cy="372" r="3.5" fill="{h}"/>
    <circle cx="304" cy="430" r="3.5" fill="{bg}"/>
    <circle cx="276" cy="462" r="3.5" fill="{h}"/>
    <circle cx="270" cy="490" r="3.5" fill="{bg}"/>
  </g>
  <text x="284" y="528" text-anchor="middle" fill="{h}" font-size="9.5px" font-weight="600">SYMBOLIC (Fuzzy)</text>

  <!-- Corpus Callosum: Bidirectional Neural <-> Symbolic Sync -->
  <g stroke="{v}" stroke-width="1.6">
    <line x1="214" y1="292" x2="228" y2="292"/>
    <line x1="214" y1="372" x2="228" y2="372"/>
    <line x1="214" y1="448" x2="228" y2="448"/>
  </g>
  <circle cx="221" cy="292" r="2.8" fill="{g}"/>
  <circle cx="221" cy="372" r="3.2" fill="{g}"/>
  <circle cx="221" cy="448" r="2.8" fill="{g}"/>

  <!-- Bidirectional Arrow: Neuro-Symbolic <-> World Model -->
  <line x1="221" y1="538" x2="221" y2="564" stroke="{h}" stroke-width="1.6" marker-start="url(#arr-h-{mode})" marker-end="url(#arr-h-{mode})"/>
  <text x="230" y="555" fill="{art}" font-size="9.5px">ground ⇅ rollout s&#x27;</text>

  <!-- 4. WORLD MODEL -->
  <rect x="78" y="568" width="286" height="44" rx="9" fill="{pill}" stroke="{h}" stroke-width="1.6"/>
  <text x="221" y="586" text-anchor="middle" fill="{h}" font-size="11px" font-weight="700">WORLD MODEL</text>
  <text x="221" y="602" text-anchor="middle" fill="{art}" font-size="10px">State s_t · Transition T(s,a) · 3D KG</text>

  <!-- Arrow: World Model -> Governance Gate -->
  <line x1="221" y1="612" x2="221" y2="636" stroke="{g}" stroke-width="1.6" marker-end="url(#arr-g-{mode})"/>
  <text x="230" y="628" fill="{g}" font-size="9.5px">enforce policy</text>

  <!-- 5. GOVERNANCE GATE -->
  <rect x="78" y="640" width="286" height="46" rx="9" fill="{pill}" stroke="{g}" stroke-width="1.7"/>
  <text x="221" y="659" text-anchor="middle" fill="{g}" font-size="11px" font-weight="700">GOVERNANCE &amp; SAFETY GATE</text>
  <text x="221" y="675" text-anchor="middle" fill="{art}" font-size="10px">ABAC · HIPAA · PHI · Audit → Clinical AI</text>

  <!-- CLOSED-LOOP AUDIT FEEDBACK RAIL: Governance -> Meta-Cognition -->
  <path d="M78 663 H36 V79 H72" fill="none" stroke="{g}" stroke-width="1.6" stroke-dasharray="4 3" marker-end="url(#arr-g-{mode})"/>
  <text x="26" y="374" text-anchor="middle" fill="{g}" font-size="9.5px" transform="rotate(-90 26 374)">audit · compliance · epistemic feedback</text>

  <!-- Bottom caption -->
  <text x="221" y="708" text-anchor="middle" fill="{art}" font-size="10px">Closed-Loop Governed Cognitive Architecture</text>
</g>
"""


def kv(key, val, width=LINE_WIDTH):
    """Format one key-value line with dot leaders."""
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(f"{key}: ", "k"), (dots + " ", "d"), (str(val), "v")]


def kv_pair(k1, v1, k2, v2):
    """Format two key-value entries on one row."""
    left = kv(k1, v1, 29)
    right = kv(k2, v2, LINE_WIDTH - 32)
    return left + [(" | ", "d")] + right


def kv_triple(k1, v1, k2, v2, k3, v3):
    """Format three key-value entries on one row."""
    left = kv(k1, v1, 20)
    mid = kv(k2, v2, 16)
    right = kv(k3, v3, LINE_WIDTH - 42)
    return left + [(" | ", "d")] + mid + [(" | ", "d")] + right


def section_rule(title):
    """Format a section header with a horizontal rule."""
    label = f"─ {title} "
    return [(label, "h"), ("─" * max(LINE_WIDTH - len(label), 1), "d")]


def info_lines(stats):
    """Build the ordered rows for the right-hand profile panel."""
    fmt = lambda value: f"{value:,}"
    header = f"{USER.lower()}@github "
    return [
        [(header, "h"), ("─" * (LINE_WIDTH - len(header)), "d")],
        [],
        kv("Role", "Ph.D. Student, Computer Science"),
        kv("Host", "The University of Alabama"),
        kv("Labs", "PATENT Lab & BRAINS Lab"),
        kv("Focus.Core", "Clinical AI, Neuro-Symbolic, Agents"),
        kv("Focus.LLM", "Interpretability & Activation Steering"),
        kv("Focus.Gov", "Compliance, Observability & Safety"),
        [],
        section_rule("Research & Technology Stack"),
        kv("Cognition", "Meta-Cognition, Task Routing, Epistemic"),
        kv("WorldModel", "Healthcare World Models, 3D KGs, JSON-LD"),
        kv("LLMs.NLP", "MedGemma, Small LLMs, ClinicalBERT, PEFT"),
        kv("Steering", "Gated ITI, Causal Heads, Runtime Probes"),
        kv("NeuroSym", "Sugeno/Mamdani Fuzzy, PageRank, MYCIN CF"),
        kv("Agents", "Multi-Agent, Tool Repair, Rubric, Token"),
        kv("Retrieval", "FAISS, BM25, CrossEncoder, RAGAS, SOAP"),
        kv("Security", "ABAC, HIPAA, PHI Redaction, MITRE ATLAS"),
        kv("Safety", "AII, FiT Collapse, Prompt-Injection Def"),
        kv("Quantum", "QAE, Bayesian Nets, Fault-Tolerant Cost"),
        kv("Vision.RL", "Attention MIL, Retinex, EDA/HRV, Deep RL"),
        kv("Theory.Sim", "Max-Entropy, Siamese, MIMIC-IV, Unity"),
        [(" " * (LINE_WIDTH - 11), "d"), ("and more ..", "art")],
        [],
        section_rule("Links"),
        kv("Website", "himanshu5trpth.github.io"),
        kv("Scholar", "scholar.google.com/citations?user=1m6a2tAAAAAJ"),
        kv("HuggingFace", "huggingface.co/himanshu5trpth"),
        kv("LinkedIn", "linkedin.com/in/himanshu-tripathi-154a80274"),
        kv("ORCID", "orcid.org/0009-0009-0380-0736"),
        kv("DBLP", "dblp.org/pid/214/2915.html"),
        kv("OpenReview", "openreview.net/profile?id=~Himanshu_Tripathi2"),
        kv("alphaXiv", "alphaxiv.org/@himanshu-tripathi"),
        [],
        section_rule("GitHub Activity (Auto-Updated)"),
        kv_triple(
            "Repositories", fmt(stats["repos"]),
            "Stars", fmt(stats["stars"]),
            "Commits", fmt(stats["commits"]),
        ),
        [
            ("Lines of Code: ", "k"),
            (fmt(stats["loc"]), "v"),
            (" ( ", "d"),
            (fmt(stats["loc_add"]) + "++", "g"),
            (", ", "d"),
            (fmt(stats["loc_del"]) + "--", "r"),
            (" )", "d"),
        ],
    ]


def render(mode, stats):
    """Render one SVG profile card for the selected color theme."""
    p = PALETTES[mode]
    font = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_WIDTH}" height="{CARD_HEIGHT}" '
        f'viewBox="0 0 {CARD_WIDTH} {CARD_HEIGHT}" font-family="{font}" font-size="12.5px">',
        f'<rect x="0.5" y="0.5" width="{CARD_WIDTH - 1}" height="{CARD_HEIGHT - 1}" '
        f'rx="12" fill="{p["bg"]}" stroke="{p["border"]}"/>',
        f'<path d="M12.5 0.5 H{CARD_WIDTH - 12.5} A12 12 0 0 1 {CARD_WIDTH - 0.5} 12.5 '
        f'V32 H0.5 V12.5 A12 12 0 0 1 12.5 0.5 Z" fill="{p["bar"]}"/>',
        f'<line x1="0.5" y1="32" x2="{CARD_WIDTH - 0.5}" y2="32" stroke="{p["border"]}"/>',
        f'<circle cx="20" cy="16" r="5" fill="{p["dot1"]}" opacity="0.85"/>',
        f'<circle cx="38" cy="16" r="5" fill="{p["dot2"]}" opacity="0.85"/>',
        f'<circle cx="56" cy="16" r="5" fill="{p["dot3"]}" opacity="0.85"/>',
        f'<text x="{CARD_WIDTH // 2}" y="20" text-anchor="middle" fill="{p["art"]}" '
        'font-size="12px">himanshu5trpth@github — profile</text>',
        render_diagram(mode, p),
    ]

    for i, segments in enumerate(info_lines(stats)):
        if not segments:
            continue
        spans = "".join(
            f'<tspan fill="{p[color]}">{html.escape(text)}</tspan>'
            for text, color in segments
        )
        out.append(
            f'<text x="{RIGHT_X}" y="{58 + i * 18}" xml:space="preserve">{spans}</text>'
        )

    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    """Verify line-width alignment before writing SVG files."""
    sample = {
        "repos": 25,
        "stars": 66,
        "commits": 111,
        "loc": 1776474,
        "loc_add": 3450764,
        "loc_del": 1674290,
    }
    for row in info_lines(sample):
        if not row:
            continue
        line_text = "".join(text for text, _ in row)
        assert len(line_text) <= LINE_WIDTH, f"Line exceeds {LINE_WIDTH} chars: {line_text}"


if __name__ == "__main__":
    selfcheck()
    profile_stats = fetch_stats()
    print("stats:", profile_stats)
    for theme in PALETTES:
        with open(f"{theme}_mode.svg", "w", encoding="utf-8") as handle:
            handle.write(render(theme, profile_stats))
    print("Wrote dark_mode.svg and light_mode.svg.")
