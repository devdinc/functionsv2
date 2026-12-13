import re
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def package_metadata():
    metadata = {}
    for line in (ROOT / "package.txt").read_text(encoding="utf-8").splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata


def readme_skript_examples():
    return [
        textwrap.dedent(example).strip("\n")
        for example in re.findall(r"```skript\n(.*?)\n```", README, re.DOTALL)
    ]


def generate_skript_tests():
    tests = []
    for index, example in enumerate(readme_skript_examples(), start=1):
        body = "\n".join(
            f"    {line}" if line else ""
            for line in example.splitlines()
        )
        tests.append(f'test "README Skript example {index}":\n{body}')
    return "\n\n".join(tests) + "\n"


class ReadmeTest(unittest.TestCase):
    def test_install_command_matches_package_name(self):
        name = package_metadata()["name"]
        self.assertIn(
            f"package install https://github.com/devdinc/{name}",
            README,
        )

    def test_manifest_dependencies_are_linked(self):
        dependencies = package_metadata().get("packages", "")
        for dependency in dependencies.split(","):
            url = dependency.strip()
            if url:
                self.assertIn(f"]({url})", README)

    def test_documented_requirements_match_package_manifest(self):
        requirements = package_metadata()["requires"]
        for requirement in requirements.split(","):
            match = re.fullmatch(r"\s*(\S+)\s*>=\s*(\S+)\s*", requirement)
            self.assertIsNotNone(match, f"Unexpected package requirement: {requirement}")
            name, version = match.groups()
            display_name = "Skript" if name == "skript" else name
            self.assertIn(f"{display_name} {version}+", README)

    def test_documented_source_and_test_paths_exist(self):
        self.assertTrue((ROOT / "src/functionsv2.sk").is_file())
        self.assertTrue((ROOT / "-tests").is_dir())

    def test_skript_examples_generate_runtime_tests(self):
        examples = readme_skript_examples()
        self.assertGreater(len(examples), 0)
        generated = re.findall(
            r'^test "README Skript example \d+":\n((?:    .*(?:\n|$)|\n)+)',
            generate_skript_tests(),
            re.MULTILINE,
        )
        self.assertEqual(len(generated), len(examples))
        for expected, actual in zip(examples, generated):
            self.assertEqual(
                expected,
                "\n".join(line[4:] if line.startswith("    ") else "" for line in actual.splitlines()).strip("\n"),
            )


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3 and sys.argv[1] == "--generate":
        Path(sys.argv[2]).write_text(generate_skript_tests(), encoding="utf-8")
    else:
        unittest.main()
