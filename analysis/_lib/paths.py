"""Shared data-path resolution.

Lets analysis scripts find the (gitignored) data whether they run in the main checkout
or in a cub git worktree. Code stays repo-relative; the absolute location is injected at
runtime via the SMB_DATA_DIR env var (set in a cub brief's CHECK COMMAND — see cub.env.example).

  data_dir()    -> $SMB_DATA_DIR if set, else repo-relative <repo>/data
  raw_dir()     -> <data_dir>/raw      (immutable SBA CSVs + MANIFEST.json)
  parquet_dir() -> <data_dir>/parquet  (analysis-ready parquet + MANIFEST_parquet.json)
"""
import os


def data_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    default = os.path.abspath(os.path.join(here, "..", "..", "data"))
    return os.path.abspath(os.environ.get("SMB_DATA_DIR", default))


def raw_dir():
    return os.path.join(data_dir(), "raw")


def parquet_dir():
    return os.path.join(data_dir(), "parquet")
