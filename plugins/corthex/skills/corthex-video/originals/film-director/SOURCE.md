# Source
- Repository: https://github.com/memoryoffish/film-director-skill-plugin
- Commit: 9b03472402770dbd3ad0ace022653818cfa9f2df
- Imported: 2026-12-21, unchanged (Simplified Chinese, as written upstream)
- Files: skills/film-director/video-film-maker/transitions/*.md (12 files: overview, movie, occlusion, doorway, zoom-through, whip-pan, extension, tail-frame, bridge, optical, match-cut, extremes); LICENSE (Apache-2.0). The repository has no NOTICE file at this commit.
- Language: kept in Chinese so it stays identical to upstream and can be diffed on update. corthex-video/references/transitions.md is the English entry: it says which file to open and lists the key numbers.
- Open when: two generated clips must be joined (a scene document's "join" column, or a seam that jumps after generation).
- Ignore in our harness: links to ../stages/, ../examples/, ../refs/, ../scripts/ and config-transitions.md — those files are not imported. Model names (Wan 3.0, sd25) are the upstream test models; choose ours from corthex-video/references/providers.md. "Re-roll with another seed" spends money: stay inside the approved budget (corthex-video SKILL.md rule 2 and 7).
- When it disagrees with our rules: the user's rules, then the project's design contract, then corthex-video, then this file.
