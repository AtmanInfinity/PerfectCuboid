# Code

Research code lives in `src/`; repository tools live in `tools/`.

## Rules

- **Style**: [PEP 8](https://peps.python.org/pep-0008/), checked with [Ruff](https://docs.astral.sh/ruff/).
- **Every script starts with a docstring** stating what it computes, the mathematics it relies
  on, how to run it, and its outputs.
- **Resumable**: a long computation writes each result as soon as it is computed and, when
  restarted, skips what is already done. An interruption never loses finished work.
- **Reproducible**: fixed random seeds; software versions recorded in the cycle report;
  no hidden inputs (every input is a file in the repository or a stated public source).
- **Honest outputs**: limits of a method (numerical precision, timeouts, randomness) are
  recorded in the output or the docstring, not only in prose elsewhere.
- **Dependencies**: standard tools only (Python 3, PARI/GP through `cypari2`); a new
  dependency is named in the docstring of the script that needs it.
