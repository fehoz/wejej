# wejej design notes

These design notes explain why wejej keeps its attr count report sorted, small and free of runtime dependencies.

Scope: attr count for Git repositories, nothing else.

- Deterministic output: findings are sorted before printing.
- No network access and no dependencies.
- Tags can be lightweight or annotated, with different metadata, so the parser treats that case explicitly.
