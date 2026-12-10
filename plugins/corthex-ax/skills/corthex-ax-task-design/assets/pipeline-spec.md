# Pipeline figure spec: {task number and name}

- Canvas: 1920×1080, background {deck background}, Pretendard / Noto Sans KR
- Title (44 px, top left): {number} {name}
- Subtitle (23 px): {one line}
- Kicker (top right): appendix · per-task pipelines
- Package frame label: {skill folder name}/
- Mechanism line: stage 1: {…} · stage-2 candidate: {…}

## Steps (left to right)

| # | Label (two short lines) | Role chip | Card above (file) | Reads from | Writes to |
| --- | --- | --- | --- | --- | --- |
| 1 | {the person's request in their words} | Person | — | — | — |
| 2 | | MCP | — | mail / drive | — |
| 3 | | Code | {script.py} | | |
| … | | | | | |
| n-1 | {decision} | Person | — | — | — |
| n | send approved version only | MCP | — | — | mail |

## Loops and branches

- {step k} → {step j}: "{label}", at most twice, then to the person
- Branch labels (grey) only where a condition decides which branch runs

## Results (rounded boxes)

- {output} → {who receives it}
- {shared data} → reused by {tasks}

## Checks

- [ ] corthex-diagram checks pass
- [ ] render_pipelines.py: 1920×1080 SVG and PNG
- [ ] sending appears once, right after the person's approval
- [ ] labels read at 45% width
