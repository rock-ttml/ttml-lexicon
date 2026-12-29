#!/usr/bin/env python3
"""去重/规范化词表（旧入口，逻辑已并入 optimize_lexicon.py 全面优化）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import optimize_lexicon

if __name__ == "__main__":
    optimize_lexicon.main(check="--check" in sys.argv)
