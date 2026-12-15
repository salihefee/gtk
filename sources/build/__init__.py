import shutil
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory

from catppuccin import PALETTE

from .context import BuildContext, Tweaks
from .logger import logger
from .patches import apply_colloid_patches
from .theme import build_with_context
from .utils import init_tweaks_temp


def execute_build(git_root: str, args: Namespace):

    colloid_dir = f"{git_root}/sources/colloid"
    if not Path(colloid_dir, "src").is_dir():
        raise RuntimeError("Run git submodule update --init before building")
    Path(git_root, ".tmp").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=f"{git_root}/.tmp") as tmp:
        build_all(git_root, args, colloid_dir, f"{tmp}/colloid")


def build_all(git_root, args, colloid_dir, colloid_tmp_dir):
    shutil.copytree(colloid_dir, colloid_tmp_dir)
    src_dir = colloid_tmp_dir + "/src"

    tweaks = Tweaks(tweaks=args.tweaks)
    palette = getattr(PALETTE, args.flavor)
    output_format = "zip" if args.zip else "dir"

    if args.patch:
        patch_dir = git_root + "/sources/patches/colloid/"
        apply_colloid_patches(colloid_tmp_dir, patch_dir)

    if not tweaks.has("normal"):
        # Recolor the temporary artwork before GTK 3 copies it and GTK 4
        # embeds it. Include the double-resolution Chromium assets.
        symbols = Path(src_dir) / "assets/gtk/symbolics"
        for role in ("minimize", "maximize", "unmaximize", "close"):
            for scale in ("", "@2"):
                svg = symbols / f"{role}-symbolic{scale}.svg"
                svg.write_bytes(svg.read_bytes().replace(b"#ffffff", b"#000000"))

    accents = args.accents
    if args.all_accents:
        accents = [
            "rosewater",
            "flamingo",
            "pink",
            "mauve",
            "red",
            "maroon",
            "peach",
            "yellow",
            "green",
            "teal",
            "sky",
            "sapphire",
            "blue",
            "lavender",
        ]

    for accent in accents:
        accent = getattr(palette.colors, accent)

        ctx = BuildContext(
            output_root=args.dest,
            colloid_src_dir=src_dir,
            git_root=git_root,
            theme_name=args.name,
            flavor=palette,
            accent=accent,
            size=args.size,
            tweaks=tweaks,
            output_format=output_format,
        )

        logger.info("Building temp tweaks file")
        init_tweaks_temp(src_dir)

        logger.info("Building main theme")
        build_with_context(ctx)

        logger.info(f"Completed {palette.identifier} with {accent.identifier}")
        print()

    logger.info("Done!")
