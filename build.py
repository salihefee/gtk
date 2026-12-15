#!/usr/bin/env python3
import time
from pathlib import Path

from sources.build import execute_build
from sources.build.args import parse_args
from sources.build.logger import logger

if __name__ == "__main__":
    args = parse_args()
    start = time.monotonic()
    execute_build(str(Path(__file__).resolve().parent), args)
    logger.info(f"Built in {time.monotonic() - start:.3f}s")
