# lc

Tiny LeetCode scaffold command.

Creates a local problem folder from a LeetCode slug or URL, pulls public starter code and sample testcases, and opens the solution file.

```text
~/code/leetcode/two-sum/
  main.cpp|main.go|main.py
  input.txt
  prompt.md
  Makefile
```

## Install

```bash
mkdir -p ~/bin
cp bin/lc ~/bin/lc
chmod +x ~/bin/lc
```

Make sure `~/bin` is in your shell path:

```bash
export PATH="$HOME/bin:$PATH"
```

## Usage

```bash
lc two-sum cpp
lc https://leetcode.com/problems/backspace-string-compare/ py
lc valid-parentheses go
```

Supported languages:

```text
cpp, c++
go, golang
py, python, python3
```

`--lang` still works for explicit flag style:

```bash
lc two-sum --lang python
```

Useful flags:

```bash
lc two-sum py --no-open
lc two-sum py --force
lc two-sum py --base /tmp/leetcode
```

## Test

```bash
python3 tests/test_lc_scaffold.py
python3 -m py_compile bin/lc
```
