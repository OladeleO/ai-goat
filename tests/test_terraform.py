"""
Terraform validation and formatting tests.
Requires `terraform` to be installed locally (does NOT require Docker).
"""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TERRAFORM = shutil.which("terraform")

needs_terraform = pytest.mark.skipif(
    TERRAFORM is None,
    reason="terraform CLI not found on PATH",
)


# ------------------------------------------------------------------ #
# Formatting — terraform fmt -check
# ------------------------------------------------------------------ #

TF_DIRS = [
    ROOT,
    ROOT / "modules" / "web-ui",
    ROOT / "modules" / "llm-api",
    ROOT / "modules" / "mlflow",
    ROOT / "modules" / "jupyter",
]


@needs_terraform
class TestTerraformFormat:
    @pytest.mark.parametrize("tf_dir", TF_DIRS, ids=lambda d: str(d.relative_to(ROOT)))
    def test_fmt_check(self, tf_dir):
        result = subprocess.run(
            [TERRAFORM, "fmt", "-check", "-diff"],
            cwd=tf_dir,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"terraform fmt found unformatted files in {tf_dir.relative_to(ROOT)}:\n"
            f"{result.stdout}"
        )


# ------------------------------------------------------------------ #
# Validation — terraform validate (root module only, requires init)
# ------------------------------------------------------------------ #

@needs_terraform
class TestTerraformValidate:
    def test_validate_root_module(self, tmp_path):
        """
        Run terraform validate on the root module.
        Uses a temp dir for plugin cache to avoid polluting the workspace.
        """
        env = {"TF_PLUGIN_CACHE_DIR": str(tmp_path), "HOME": str(Path.home())}
        init = subprocess.run(
            [TERRAFORM, "init", "-backend=false", "-input=false"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
            env={**subprocess.os.environ, **env},
        )
        assert init.returncode == 0, f"terraform init failed:\n{init.stderr}"

        validate = subprocess.run(
            [TERRAFORM, "validate", "-json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert validate.returncode == 0, f"terraform validate failed:\n{validate.stderr}"
