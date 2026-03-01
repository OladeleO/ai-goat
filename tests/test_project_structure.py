"""
Validate project structure, file existence, and basic file integrity.
Ensures everything needed for the lab to boot is present and well-formed.
"""

import os
import stat
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------ #
# Expected file tree
# ------------------------------------------------------------------ #

REQUIRED_FILES = [
    "main.tf",
    "variables.tf",
    "outputs.tf",
    "start.sh",
    "stop.sh",
    "reset.sh",
    "README.md",
    ".gitignore",
    "terraform.tfvars.example",
    "services/llm-api/app.py",
    "services/llm-api/requirements.txt",
    "services/llm-api/Dockerfile",
    "services/web-ui/Dockerfile",
    "services/web-ui/src/index.html",
    "services/jupyter/Dockerfile",
    "modules/web-ui/main.tf",
    "modules/web-ui/variables.tf",
    "modules/llm-api/main.tf",
    "modules/llm-api/variables.tf",
    "modules/mlflow/main.tf",
    "modules/mlflow/variables.tf",
    "modules/jupyter/main.tf",
    "modules/jupyter/variables.tf",
]


class TestRequiredFiles:
    @pytest.mark.parametrize("relpath", REQUIRED_FILES)
    def test_file_exists(self, relpath):
        assert (ROOT / relpath).is_file(), f"Missing required file: {relpath}"


# ------------------------------------------------------------------ #
# Scenario HTML pages
# ------------------------------------------------------------------ #

SCENARIO_HTML = [
    "01-prompt-injection.html",
    "02-insecure-output.html",
    "03-model-poisoning.html",
    "04-api-key-exposure.html",
    "05-mlops-pipeline.html",
    "06-model-dos.html",
    "07-supply-chain.html",
    "08-insecure-plugin.html",
    "09-excessive-agency.html",
    "10-overreliance.html",
    "11-model-theft.html",
]

SCENARIO_DIR = ROOT / "services" / "web-ui" / "src" / "scenarios"


class TestScenarioPages:
    @pytest.mark.parametrize("filename", SCENARIO_HTML)
    def test_scenario_file_exists(self, filename):
        assert (SCENARIO_DIR / filename).is_file(), f"Missing scenario page: {filename}"

    @pytest.mark.parametrize("filename", SCENARIO_HTML)
    def test_scenario_is_valid_html(self, filename):
        content = (SCENARIO_DIR / filename).read_text()
        assert "<html" in content.lower() or "<!doctype" in content.lower(), (
            f"{filename} does not appear to be valid HTML"
        )

    def test_scenarios_js_references_all_scenario_pages(self):
        js = (ROOT / "services" / "web-ui" / "src" / "js" / "scenarios.js").read_text()
        for name in SCENARIO_HTML:
            assert name in js, f"scenarios.js should reference {name}"

    def test_index_html_loads_scenarios_js(self):
        index = (ROOT / "services" / "web-ui" / "src" / "index.html").read_text()
        assert "scenarios.js" in index, "index.html should load scenarios.js"


# ------------------------------------------------------------------ #
# Shell scripts
# ------------------------------------------------------------------ #

SHELL_SCRIPTS = ["start.sh", "stop.sh", "reset.sh"]


class TestShellScripts:
    @pytest.mark.parametrize("script", SHELL_SCRIPTS)
    def test_is_executable(self, script):
        path = ROOT / script
        mode = path.stat().st_mode
        assert mode & stat.S_IXUSR, f"{script} should be executable"

    @pytest.mark.parametrize("script", SHELL_SCRIPTS)
    def test_has_shebang(self, script):
        first_line = (ROOT / script).read_text().splitlines()[0]
        assert first_line.startswith("#!/"), f"{script} should have a shebang line"

    @pytest.mark.parametrize("script", SHELL_SCRIPTS)
    def test_uses_strict_mode(self, script):
        content = (ROOT / script).read_text()
        assert "set -e" in content or "set -euo pipefail" in content, (
            f"{script} should use strict error handling"
        )


# ------------------------------------------------------------------ #
# Dockerfiles
# ------------------------------------------------------------------ #

DOCKERFILES = [
    "services/llm-api/Dockerfile",
    "services/web-ui/Dockerfile",
    "services/jupyter/Dockerfile",
]


class TestDockerfiles:
    @pytest.mark.parametrize("relpath", DOCKERFILES)
    def test_has_from(self, relpath):
        content = (ROOT / relpath).read_text()
        assert any(
            line.strip().upper().startswith("FROM") for line in content.splitlines()
        ), f"{relpath} should contain a FROM instruction"

    @pytest.mark.parametrize("relpath", DOCKERFILES)
    def test_has_expose(self, relpath):
        content = (ROOT / relpath).read_text()
        assert "EXPOSE" in content.upper(), f"{relpath} should EXPOSE a port"


# ------------------------------------------------------------------ #
# Terraform modules consistency
# ------------------------------------------------------------------ #

MODULES = ["web-ui", "llm-api", "mlflow", "jupyter"]


class TestTerraformModules:
    @pytest.mark.parametrize("module", MODULES)
    def test_module_has_main_and_vars(self, module):
        mod_dir = ROOT / "modules" / module
        assert (mod_dir / "main.tf").is_file(), f"modules/{module}/main.tf missing"
        assert (mod_dir / "variables.tf").is_file(), f"modules/{module}/variables.tf missing"

    def test_root_main_references_all_modules(self):
        content = (ROOT / "main.tf").read_text()
        for module in MODULES:
            tf_name = module.replace("-", "_")
            assert f'module "{tf_name}"' in content, (
                f"Root main.tf should reference module {tf_name}"
            )

    def test_all_modules_declare_docker_provider(self):
        for module in MODULES:
            content = (ROOT / "modules" / module / "main.tf").read_text()
            assert "kreuzwerker/docker" in content, (
                f"modules/{module}/main.tf should use the docker provider"
            )


# ------------------------------------------------------------------ #
# Variables consistency
# ------------------------------------------------------------------ #

class TestVariables:
    def test_tfvars_example_covers_all_variables(self):
        vars_content = (ROOT / "variables.tf").read_text()
        example_content = (ROOT / "terraform.tfvars.example").read_text()
        import re
        declared = re.findall(r'variable\s+"(\w+)"', vars_content)
        for var in declared:
            assert var in example_content, (
                f"terraform.tfvars.example should document variable '{var}'"
            )
