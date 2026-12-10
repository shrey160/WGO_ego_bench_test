"""Upload the curated 720p/480p HomER egocentric Parquet dataset to Hugging Face.

Reads `HUGGING_FACE_TOKEN` from `.env` in the repo root (see `.env.example`).
Never prints or logs the token.
"""

import argparse
import os
from pathlib import Path

from huggingface_hub import HfApi

REPO_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = REPO_ROOT / ".env"
DATASET_DIR = REPO_ROOT / "ego_dataset"


def load_hf_token() -> str:
    if os.environ.get("HUGGING_FACE_TOKEN"):
        return os.environ["HUGGING_FACE_TOKEN"].strip()
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "HUGGING_FACE_TOKEN":
                return v.strip().strip('"').strip("'")
    raise RuntimeError("HUGGING_FACE_TOKEN not found in environment or .env")


def main():
    parser = argparse.ArgumentParser(description="Upload ego_dataset/ to Hugging Face Hub.")
    parser.add_argument("--repo-name", default="WGO-Bench-Ego-720p", help="Target HF dataset repo name.")
    parser.add_argument("--private", action="store_true", help="Create as a private dataset repo.")
    args = parser.parse_args()

    token = load_hf_token()
    api = HfApi(token=token)
    user = api.whoami()["name"]
    repo_id = f"{user}/{args.repo_name}"

    print(f"Target dataset repo: https://huggingface.co/datasets/{repo_id}", flush=True)
    api.create_repo(repo_id=repo_id, repo_type="dataset", private=args.private, exist_ok=True)
    print(f"Uploading {DATASET_DIR} ...", flush=True)
    api.upload_folder(
        folder_path=str(DATASET_DIR),
        repo_id=repo_id,
        repo_type="dataset",
        commit_message="Upload WGO-Bench HomER egocentric 720p/480p subset (25 episodes, 470 segments)",
    )
    print(f"Upload complete: https://huggingface.co/datasets/{repo_id}", flush=True)


if __name__ == "__main__":
    main()
