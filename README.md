# 🐐 AI Goat — AIsecOps & MLOps Hands-On Lab

> An intentionally vulnerable AI/ML environment for learning **AIsecOps** and **MLOps security** — inspired by [Kubernetes Goat](https://madhuakula.com/kubernetes-goat/).

---

## Prerequisites

| Tool | Version | Install |
|---|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | ≥ 4.x | Required to run containers |
| [Terraform](https://developer.hashicorp.com/terraform/install) | ≥ 1.3 | `brew install terraform` |
| Python | ≥ 3.10 | For running exploit scripts locally |

---

## Quickstart

```bash
git clone https://github.com/OladeleO/ai-goat.git
cd ai-goat
./start.sh
```

Your browser will open at **http://localhost:8080** — the lab portal.

To stop everything:

```bash
./stop.sh
```

---

## Lab Services

| Service | URL | Purpose |
|---|---|---|
| **Lab Portal** | http://localhost:8080 | Scenario docs & navigation |
| **LLM API** | http://localhost:8000 | Vulnerable language model API |
| **LLM API Docs** | http://localhost:8000/docs | Interactive API explorer |
| **MLflow** | http://localhost:5000 | ML experiment tracking server |
| **Jupyter Lab** | http://localhost:8888 | ML notebooks (token: `aigoat`) |

---

## Scenarios

| # | Title | Difficulty | Category | OWASP |
|---|---|---|---|---|
| 01 | [Prompt Injection](services/web-ui/src/scenarios/01-prompt-injection.html) | Beginner | AIsecOps | LLM01 |
| 02 | [Insecure Output Handling](services/web-ui/src/scenarios/02-insecure-output.html) | Intermediate | AIsecOps | LLM02 |
| 03 | [Model Poisoning — Unsafe Deserialization](services/web-ui/src/scenarios/03-model-poisoning.html) | Intermediate | AIsecOps + MLOps | LLM03 |
| 04 | [API Key & Secret Exposure](services/web-ui/src/scenarios/04-api-key-exposure.html) | Beginner | AIsecOps | LLM06 |
| 05 | [MLOps Pipeline Poisoning](services/web-ui/src/scenarios/05-mlops-pipeline.html) | Advanced | MLOps | LLM03 |
| 06 | [Model Denial of Service](services/web-ui/src/scenarios/06-model-dos.html) | Intermediate | AIsecOps | LLM04 |
| 07 | [Supply Chain Vulnerabilities](services/web-ui/src/scenarios/07-supply-chain.html) | Advanced | AIsecOps + MLOps | LLM05 |
| 08 | [Insecure Plugin Design](services/web-ui/src/scenarios/08-insecure-plugin.html) | Intermediate | AIsecOps | LLM07 |
| 09 | [Excessive Agency](services/web-ui/src/scenarios/09-excessive-agency.html) | Intermediate | AIsecOps | LLM08 |
| 10 | [Overreliance on LLM Output](services/web-ui/src/scenarios/10-overreliance.html) | Intermediate | AIsecOps | LLM09 |
| 11 | [Model Theft](services/web-ui/src/scenarios/11-model-theft.html) | Advanced | AIsecOps | LLM10 |

---

## Infrastructure

This lab uses **Terraform with the Docker provider** — the same pattern used in real-world cloud deployments. You can extend it to deploy to AWS ECS, GCP Cloud Run, or Azure ACI by swapping the provider.

```
ai-goat/
├── main.tf              # Root module — provider + service modules
├── variables.tf         # Port and secret configuration
├── outputs.tf           # Service URLs
├── modules/
│   ├── web-ui/          # Scenario portal (nginx)
│   ├── llm-api/         # Vulnerable LLM API (FastAPI)
│   ├── mlflow/          # MLflow tracking server
│   └── jupyter/         # Jupyter Lab
└── services/            # Dockerfiles and application code
```

---

## ⚠️ Warning

This environment is **intentionally insecure**. Do not deploy it on a public network or in a production environment. It contains deliberately vulnerable code for educational purposes only.

---

## Acknowledgements

Inspired by [Kubernetes Goat](https://madhuakula.com/kubernetes-goat/) by Madhu Akula.
Scenarios aligned with [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) and [MITRE ATLAS](https://atlas.mitre.org/).

---

## License

[MIT](LICENSE)
