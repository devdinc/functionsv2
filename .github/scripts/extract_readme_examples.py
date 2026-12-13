import re
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"


def main():
    readme = README.read_text(encoding="utf-8")
    examples = re.findall(r"```skript\n(.*?)\n```", readme, re.DOTALL)
    if not examples:
        raise SystemExit("README has no fenced Skript examples")

    for index, example in enumerate(examples, start=1):
        body = "\n".join(
            f"    {line}" if line else ""
            for line in textwrap.dedent(example).splitlines()
        )
        print(f'test "README Skript example {index}":\n{body}')
        if index != len(examples):
            print()


if __name__ == "__main__":
    main()
