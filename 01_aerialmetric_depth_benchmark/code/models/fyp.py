"""Imports the FYP runner (run_depth.py) as a library, so its 20 working loaders are reused, not copied (Training Guide §1)."""
import importlib.util
import sys

import config

_MOD = None


def fyp_module():
    global _MOD
    if _MOD is None:
        path = config.FYP_RUNNER
        if not path.exists():
            raise FileNotFoundError(f"FYP runner not found: {path} - set AM_FYP_RUNNER in .env")
        spec = importlib.util.spec_from_file_location("fyp_run_depth", path)
        _MOD = importlib.util.module_from_spec(spec)
        sys.modules["fyp_run_depth"] = _MOD
        spec.loader.exec_module(_MOD)          # safe: run_depth.py only runs code under if __name__ == "__main__"
    return _MOD
