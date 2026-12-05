import argparse
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def ask(base_url: str, message: str) -> dict:
    request = Request(
        base_url.rstrip("/") + "/chat",
        data=json.dumps({"message": message}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError("Assistant returned HTTP " + str(exc.code) + ": " + detail) from exc
    except URLError as exc:
        raise RuntimeError("Could not connect to the assistant: " + str(exc.reason)) from exc


def main():
    parser = argparse.ArgumentParser(description="Ask the local journey assistant.")
    parser.add_argument("message", help="Question to ask")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    result = ask(args.base_url, args.message)
    print(result["answer"])
    if result["sources"]:
        print("Sources: " + ", ".join(result["sources"]))
    print("Mode: " + result["mode"])


if __name__ == "__main__":
    main()
