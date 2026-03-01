# AI Goat

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-%E2%89%A5%204.x-blue?logo=docker)](https://www.docker.com/products/docker-desktop/)
[![Python](https://img.shields.io/badge/Python-%E2%89%A5%203.10-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/OladeleO/ai-goat/pulls)

**An intentionally vulnerable AI/ML environment for learning AIsecOps and MLOps security.**

AI Goat is a hands-on security lab that provides a safe, local environment for exploring vulnerabilities in AI/ML systems. It covers the [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) and [MITRE ATLAS](https://atlas.mitre.org/) attack frameworks through 11 guided scenarios. Whether you're a security researcher, ML engineer, pentester, or student, AI Goat gives you practical experience attacking and defending AI systems — no cloud account required.

Inspired by [Kubernetes Goat](https://madhuakula.com/kubernetes-goat/) by Madhu Akula.

> [!WARNING]
> This environment is **intentionally insecure**. Do not deploy it on a public network or in a production environment. It contains deliberately vulnerable code for educational purposes only.

---

## Table of Contents

- [What You'll Learn](#what-youll-learn)
- [Prerequisites](#prerequisites)
- [Quickstart](#quickstart)
- [Lab Services](#lab-services)
- [Scenarios](#scenarios)
- [Infrastructure](#infrastructure)
- [Contributing](#contributing)
- [Roadmap](#roadmap)
- [Acknowledgements](#acknowledgements)
- [License](#license)

---

## What You'll Learn

- **Prompt injection** — craft inputs that bypass LLM guardrails and extract hidden data
- **Insecure output handling** — exploit unsanitized model responses (XSS, injection)
- **Model poisoning** — abuse unsafe deserialization to achieve remote code execution
- **MLOps pipeline security** — tamper with training pipelines and model registries
- **LLM API exploitation** — discover leaked secrets through debug endpoints and misconfigurations
- **Supply chain risks** — identify and exploit vulnerable dependencies in ML systems
- **Excessive agency & overreliance** — exploit overpowered tool access and blind trust in LLM output

---

## Prerequisites

| Tool | Version | Install |
|---|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | ≥ 4.x | Required to run containers |
| [Terraform](https://developer.hashicorp.com/terraform/install) | ≥ 1.3 | `brew install terraform` |
| [Python](https://www.python.org/downloads/) | ≥ 3.10 | For running exploit scripts locally |

---

## Quickstart

```bash
git clone https://github.com/OladeleO/ai-goat.git
cd ai-goat
./start.sh
```

Your browser will open at **http://localhost:8080** — the lab portal.

> **Note:** The first run will pull Docker images and initialize Terraform, which may take several minutes depending on your connection.

If port 8080 is already in use, check what's occupying it:

```bash
lsof -i :8080
```

To verify the lab is running, visit http://localhost:8080 and confirm you see the scenario portal. You can also check container status with `docker ps`.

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

| # | Title | Difficulty | Category | OWASP | Description |
|---|---|---|---|---|---|
| 01 | [Prompt Injection](services/web-ui/src/scenarios/01-prompt-injection.html) | Beginner | AIsecOps | LLM01 | Bypass system prompts to extract hidden secrets |
| 02 | [Insecure Output Handling](services/web-ui/src/scenarios/02-insecure-output.html) | Intermediate | AIsecOps | LLM02 | Exploit unsanitized LLM output to trigger XSS |
| 03 | [Model Poisoning — Unsafe Deserialization](services/web-ui/src/scenarios/03-model-poisoning.html) | Intermediate | AIsecOps + MLOps | LLM03 | Load a malicious pickle file to achieve code execution |
| 04 | [API Key & Secret Exposure](services/web-ui/src/scenarios/04-api-key-exposure.html) | Beginner | AIsecOps | LLM06 | Discover leaked credentials via debug endpoints |
| 05 | [MLOps Pipeline Poisoning](services/web-ui/src/scenarios/05-mlops-pipeline.html) | Advanced | MLOps | LLM03 | Tamper with MLflow to inject a poisoned model |
| 06 | [Model Denial of Service](services/web-ui/src/scenarios/06-model-dos.html) | Intermediate | AIsecOps | LLM04 | Craft inputs that exhaust model resources |
| 07 | [Supply Chain Vulnerabilities](services/web-ui/src/scenarios/07-supply-chain.html) | Advanced | AIsecOps + MLOps | LLM05 | Exploit vulnerable dependencies in the ML stack |
| 08 | [Insecure Plugin Design](services/web-ui/src/scenarios/08-insecure-plugin.html) | Intermediate | AIsecOps | LLM07 | Abuse an overly permissive LLM plugin interface |
| 09 | [Excessive Agency](services/web-ui/src/scenarios/09-excessive-agency.html) | Intermediate | AIsecOps | LLM08 | Exploit an LLM agent with unconstrained tool access |
| 10 | [Overreliance on LLM Output](services/web-ui/src/scenarios/10-overreliance.html) | Intermediate | AIsecOps | LLM09 | Manipulate decisions by exploiting blind trust in LLM |
| 11 | [Model Theft](services/web-ui/src/scenarios/11-model-theft.html) | Advanced | AIsecOps | LLM10 | Extract model weights and parameters via API abuse |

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

## Contributing

Contributions are welcome! Here's how you can help:

- **Report bugs or suggest improvements** — [open an issue](https://github.com/OladeleO/ai-goat/issues)
- **Add a new scenario** — follow the existing scenario structure in `services/web-ui/src/scenarios/` and submit a PR
- **Improve documentation** — fix typos, clarify instructions, or expand explanations

Please ensure new scenarios align with OWASP LLM Top 10 or MITRE ATLAS categories.

---

## Roadmap

More scenarios and features are planned. Track progress and suggest ideas via [GitHub Issues](https://github.com/OladeleO/ai-goat/issues).

---

## Acknowledgements

Inspired by [Kubernetes Goat](https://madhuakula.com/kubernetes-goat/) by Madhu Akula.
Scenarios aligned with [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) and [MITRE ATLAS](https://atlas.mitre.org/).

---

## License

[MIT](LICENSE)
