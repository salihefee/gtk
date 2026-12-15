import os
import subprocess
from pathlib import Path

from .logger import logger


def apply_colloid_patches(colloid_dir, patch_dir):
    root = Path(__file__).resolve().parents[2]
    colloid_dir = Path(colloid_dir).relative_to(root)
    if os.path.isfile(root / colloid_dir / ".patched"):
        logger.info(
            f'Patches seem to be applied, remove "{colloid_dir}/.patched" to force application (this may fail)'
        )
        return

    logger.info("Applying patches...")
    # Change into colloid
    for patch in [
        "plank-dark.patch",
        "plank-light.patch",
        "sass-palette-frappe.patch",
        "sass-palette-mocha.patch",
        "sass-palette-latte.patch",
        "sass-palette-macchiato.patch",
        "theme-func.patch",
        "chromium-titlebuttons.patch",
        "black-titlebutton-icons.patch",
    ]:
        path = (Path(patch_dir) / patch).relative_to(root)
        logger.info(f"Applying patch '{patch}', located at '{path}'")
        subprocess.check_call(
            ["git", "apply", str(path), "--directory", str(colloid_dir)], cwd=root
        )

    with open(root / colloid_dir / ".patched", "w") as f:
        f.write("true")

    logger.info("Patching finished.")
