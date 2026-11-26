#!/usr/bin/env python3
"""Write one revision of the Lahza demo catalog to a static web document root."""

import argparse
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit, urlunsplit

DOCS = Path(__file__).resolve().parent / "docs"
EPISODES = (
    ("bab-fi-akher-elzoqaq", "باب في آخر الزقاق", "media/episode-1.mp4"),
    ("resala-bela-onwan", "رسالة بلا عنوان", "media/episode-2.mp4"),
)


def site_base(value: str) -> str:
    """Keep a public host URL plus an optional static site path prefix."""
    try:
        parsed = urlsplit(value)
        port = parsed.port
        invalid = (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or not re.fullmatch(r"[A-Za-z0-9_./~%-]*", parsed.path)
            or any(segment in {".", ".."} for segment in parsed.path.split("/"))
            or re.search(r"[\s\\?#]", value)
            or port == 0
        )
        if invalid:
            raise ValueError("invalid public base URL")
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "Use the public HTTPS site URL with no credentials, query or fragment."
        ) from error
    return urlunsplit(("https", parsed.netloc, parsed.path.rstrip("/"), "", ""))


def serialize(base: str, revision: int) -> bytes:
    episodes = [
        {"id": episode_id, "title": title, "url": f"{base}/{media}"}
        for episode_id, title, media in EPISODES[:revision]
    ]
    catalog = {
        "version": 1,
        "shows": [
            {
                "id": "athar-fi-alatma",
                "title": "أثر في العتمة",
                "genre": "غموض",
                "description": "حكاية قصيرة تبدأ بخطوة في زقاق هادئ، حيث يكفي تفصيل صغير لتغيير مسار الليلة.",
                "episodes": episodes,
            }
        ],
    }
    return (json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def write_atomic(target: Path, payload: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=target.parent, delete=False)
    staged = Path(stream.name)
    try:
        with stream:
            stream.write(payload)
        staged.chmod(0o644)
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", type=site_base, required=True)
    parser.add_argument("--revision", type=int, choices=(1, 2), required=True)
    parser.add_argument("--output", type=Path, default=DOCS / "catalog.json")
    args = parser.parse_args()
    write_atomic(args.output, serialize(args.base_url, args.revision))
    print(f"{args.output} — revision {args.revision} — {args.base_url}/catalog.json")


if __name__ == "__main__":
    main()
