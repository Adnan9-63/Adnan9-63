<!-- Replace this header block with a custom dual-theme SVG banner if you want a visual upgrade -->
<div align="center">

<h1>Md Adnan</h1>

<p>
  <strong>Applied AI, Formal Verification & Security Systems</strong><br />
  BS-MS AI &amp; Cyber Security @ IIT Patna · Winter Research Intern @ FOSSEE Osdag (IIT Bombay)
</p>

<p>
  <a href="https://www.linkedin.com/in/md-adnan96">LinkedIn</a> ·
  <a href="https://github.com/Buildingcoolstuff">@Buildingcoolstuff</a> ·
  <a href="https://www.kaggle.com/mdadnan96">Kaggle</a> ·
  <a href="mailto:muhammad1414114@gmail.com">Email</a>
</p>

</div>

---

### Now

- **Research Intern @ FOSSEE Osdag (IIT Bombay):** Auditing engineering bounds (`validator.py`), expanding OpenSees analyzer test suites, and hardening GitHub Actions CI/CD workflows.
- **Open Source:** Contributing PRs to [`kubeflow/mcp-server`](https://github.com/kubeflow/mcp-server), [`kubeflow/sdk`](https://github.com/kubeflow/sdk), [`aboutcode-org/univers`](https://github.com/aboutcode-org/univers), and [`aboutcode-org/vulnerablecode`](https://github.com/aboutcode-org/vulnerablecode).
- **Building:** Neuro-symbolic verification layers, calibrated anomaly detectors, and Model Context Protocol (MCP) infrastructure.
- **300 Days of AI/ML:** Wrapping up **[Day 294 / 300](https://github.com/Adnan9-63/300-Days-of-AI-ML)** (`98%`) — moving from scratch implementations into production AI systems.

---

### Selected Systems

#### [KayaGraph MCP](https://github.com/Adnan9-63/kayagraph-mcp) — Neuro-Symbolic Procurement Verification Server
Air-gapped MCP v2 server that pairs local LLM extraction with formal constraint solving instead of trusting raw model outputs.
<details>
<summary>Architecture &amp; Stack</summary>

- **Verification:** Z3 SMT solver for hard policy/budget constraints + 10,000-trial NumPy Monte Carlo (PERT/Beta) risk simulation.
- **Document &amp; Inference Pipeline:** Docling TableFormer parsing, ONNX NLI checks, and local Ollama (`qwen3:4b`) inference with zero external API dependency.

</details>

#### [AgentLens](https://github.com/Buildingcoolstuff/agentlens) — Open-Source GEO &amp; Agentic Web MCP Server
TypeScript MCP server and tooling for evaluating how autonomous agents discover, parse, and transact with web services *(indexed on M8ven Trust Index · Startup Buildathon India 2026 Shortlist)*.
<details>
<summary>Architecture &amp; Stack</summary>

- **Protocol Support:** Built around agentic commerce and discovery standards (UCP, ACP, ONDC Beckn) with scoped npm packages (`@agentlens/core`, `@agentlens/schema`).
- **Engineering:** TypeScript monorepo, Node 24, Changesets release automation, and unit-tested schema validation.

</details>

#### [UNSW-NB15 Flow False-Alarm Baseline](https://github.com/Adnan9-63/unsw-flow-false-alarm-baseline) — Calibrated Network Intrusion Detection
Reproducible IDS pipeline focused on eliminating alert fatigue rather than chasing raw leaderboard accuracy.
<details>
<summary>Benchmarks &amp; Method</summary>

- **Pipeline:** Benign-only Isolation Forest anomaly scoring stacked with `HistGradientBoostingClassifier` (**0.9849 ROC-AUC**).
- **Calibration:** Threshold tuning reduced benign false-positive rate from **26.58% down to 2.06%**, backed by Clopper-Pearson precision bounds and feature-ablation checks.

</details>

#### [Sentinel](https://github.com/Adnan9-63/Sentinel) — Explainable Fraud &amp; Risk Engine
Multi-stage merchant abuse detector with a tamper-evident audit trail *(Razorpay AI Buildathon 2026)*.
<details>
<summary>Architecture &amp; Verification</summary>

- **Detection:** Isolation Forest + GBDT ensemble paired with graph clustering for coordinated fraud rings.
- **Safety:** `Pydantic`-constrained LLM reasoning triggers only on ambiguous edge cases, logged to a hash-chained audit ledger and tested against a **21-test adversarial suite**.

</details>

---

### Upstream Open Source

<!-- OSS-PULSE:START -->
| Project | Area | Focus |
| :--- | :--- | :--- |
| **[Kubeflow](https://github.com/kubeflow)** | `mcp-server` · `sdk` | MCP tooling, SDK enhancements, type safety &amp; test coverage |
| **[AboutCode](https://github.com/aboutcode-org)** | `univers` · `vulnerablecode` | Version range parsing &amp; vulnerability intelligence pipelines |
| **[FOSSEE Osdag](https://github.com/osdag-admin)** | Engineering &amp; QA | Validator bounds, OpenSees test suites &amp; CI/CD pipelines |
| **[@Buildingcoolstuff](https://github.com/Buildingcoolstuff)** | Maintainer | AgentLens, developer tooling &amp; applied AI infrastructure |
<!-- OSS-PULSE:END -->

---

### Foundations &amp; Other Builds

| Repository | What It Is |
| :--- | :--- |
| **[300-Days-of-AI-ML](https://github.com/Adnan9-63/300-Days-of-AI-ML)** | 300-day public log from classical ML to PyTorch architectures from scratch (`294/300`) |
| **[deep-ml-journey](https://github.com/Adnan9-63/deep-ml-journey)** | From-scratch NumPy &amp; PyTorch implementations of linear algebra, optimization &amp; neural nets |
| **[Kaggriculture-agent](https://github.com/Adnan9-63/Kaggriculture-agent)** | Autonomous multi-turn simulation agent in Python &amp; OpenSpiel over a 720-turn stochastic horizon |
| **[ats-resume-system](https://github.com/Adnan9-63/ats-resume-system)** | Hybrid BM25 + dense embedding retrieval microservice (`FastAPI`, `React`, `Docker`) |

---

### Benchmarks &amp; Recognition

- **1st Place — RookieCTF 2026 (IIT Patna):** 3,648 pts across Crypto, Forensics, OSINT, and Web *(The Cypher Crew)*.
- **1st Place — BYTEHACK 2026:** Real-time multimodal CV &amp; audio telemetry system (`YOLOv8`, `MediaPipe`, `Whisper`).
- **1st Place (Software) — 29th National Youth Festival 2026:** Built [CampusGigs](https://campusgigs-dragondevz.netlify.app/).
- **Top ~9% — Adobe University Hackathon 2026:** Qualified for Round 2 out of 301,082 teams.

---

### Stack

```text
Languages    Python · TypeScript · SQL · Bash · C · Java
AI & Verify  PyTorch · scikit-learn · NumPy · Z3 SMT · ONNX · Ollama · OpenCV · YOLOv8
Systems      FastAPI · MCP · Docker · Node.js · Linux (Ubuntu) · GitHub Actions · pytest
Frontend     React · Vite · Tailwind CSS
