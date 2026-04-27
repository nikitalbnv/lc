#!/usr/bin/env python3

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LC = ROOT / "bin" / "lc"


def run_lc(args, fixture):
    tmp = tempfile.mkdtemp()
    fixture_path = Path(tmp) / "fixture.json"
    base = Path(tmp) / "leetcode"
    fixture_path.write_text(json.dumps(fixture), encoding="utf-8")

    env = os.environ.copy()
    env["LC_FIXTURE_JSON"] = str(fixture_path)

    result = subprocess.run(
        [str(LC), *args, "--base", str(base), "--no-open"],
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=5,
    )

    assert result.returncode == 0, result.stderr
    return base


def test_scaffolds_python_problem_from_slug():
    fixture = {
        "data": {
            "question": {
                "title": "Two Sum",
                "titleSlug": "two-sum",
                "difficulty": "Easy",
                "content": "<p>Find two numbers.</p><pre><strong>Input:</strong> nums = [2,7,11,15], target = 9<br><strong>Output:</strong> [0,1]</pre>",
                "exampleTestcases": "[2,7,11,15]\n9",
                "codeSnippets": [
                    {
                        "langSlug": "python3",
                        "code": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass",
                    }
                ],
            }
        }
    }

    base = run_lc(["two-sum", "--lang", "python"], fixture)
    problem_dir = base / "two-sum"

    assert (problem_dir / "main.py").read_text(encoding="utf-8").startswith("from typing import *")
    assert "class Solution" in (problem_dir / "main.py").read_text(encoding="utf-8")
    assert "# Two Sum" in (problem_dir / "prompt.md").read_text(encoding="utf-8")
    assert (problem_dir / "input.txt").read_text(encoding="utf-8") == "[2,7,11,15]\n9\n"
    assert "python3 main.py" in (problem_dir / "Makefile").read_text(encoding="utf-8")


def test_extracts_slug_from_url_and_scaffolds_cpp():
    fixture = {
        "data": {
            "question": {
                "title": "Valid Parentheses",
                "titleSlug": "valid-parentheses",
                "difficulty": "Easy",
                "content": "<p>Validate brackets.</p>",
                "exampleTestcases": "\"()\"",
                "codeSnippets": [
                    {
                        "langSlug": "cpp",
                        "code": "class Solution {\npublic:\n    bool isValid(string s) {\n        return false;\n    }\n};",
                    }
                ],
            }
        }
    }

    base = run_lc(["https://leetcode.com/problems/valid-parentheses/", "--lang", "cpp"], fixture)
    problem_dir = base / "valid-parentheses"

    assert "#include <bits/stdc++.h>" in (problem_dir / "main.cpp").read_text(encoding="utf-8")
    assert "bool isValid" in (problem_dir / "main.cpp").read_text(encoding="utf-8")
    assert "g++" in (problem_dir / "Makefile").read_text(encoding="utf-8")


def test_python_starter_with_empty_method_gets_pass():
    fixture = {
        "data": {
            "question": {
                "title": "Two Sum",
                "titleSlug": "two-sum",
                "difficulty": "Easy",
                "content": "<p>Find two numbers.</p>",
                "exampleTestcases": "",
                "codeSnippets": [
                    {
                        "langSlug": "python3",
                        "code": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:",
                    }
                ],
            }
        }
    }

    base = run_lc(["two-sum", "--lang", "python"], fixture)
    main_py = base / "two-sum" / "main.py"

    assert "        pass" in main_py.read_text(encoding="utf-8")
    subprocess.run(["python3", "-m", "py_compile", str(main_py)], check=True)


def test_go_starter_with_empty_returning_function_gets_zero_return():
    fixture = {
        "data": {
            "question": {
                "title": "Two Sum",
                "titleSlug": "two-sum",
                "difficulty": "Easy",
                "content": "<p>Find two numbers.</p>",
                "exampleTestcases": "",
                "codeSnippets": [
                    {
                        "langSlug": "golang",
                        "code": "func twoSum(nums []int, target int) []int {\n\n}",
                    }
                ],
            }
        }
    }

    base = run_lc(["two-sum", "--lang", "go"], fixture)
    main_go = base / "two-sum" / "main.go"

    assert "\treturn nil" in main_go.read_text(encoding="utf-8") or "    return nil" in main_go.read_text(encoding="utf-8")
    subprocess.run(["go", "test", str(main_go)], check=True)


def test_accepts_positional_py_language_alias():
    fixture = {
        "data": {
            "question": {
                "title": "Two Sum",
                "titleSlug": "two-sum",
                "difficulty": "Easy",
                "content": "<p>Find two numbers.</p>",
                "exampleTestcases": "",
                "codeSnippets": [
                    {
                        "langSlug": "python3",
                        "code": "class Solution:\n    pass",
                    }
                ],
            }
        }
    }

    base = run_lc(["two-sum", "py"], fixture)

    assert (base / "two-sum" / "main.py").exists()


def test_rejects_positional_lang_with_lang_flag():
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [str(LC), "two-sum", "py", "--lang", "cpp", "--base", str(Path(tmp) / "leetcode"), "--no-open"],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5,
        )

    assert result.returncode != 0
    assert "use either positional language or --lang" in result.stderr


if __name__ == "__main__":
    test_scaffolds_python_problem_from_slug()
    test_extracts_slug_from_url_and_scaffolds_cpp()
    test_python_starter_with_empty_method_gets_pass()
    test_go_starter_with_empty_returning_function_gets_zero_return()
    test_accepts_positional_py_language_alias()
    test_rejects_positional_lang_with_lang_flag()
