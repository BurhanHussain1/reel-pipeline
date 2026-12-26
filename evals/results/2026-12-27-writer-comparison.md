# Writer comparison, 26 Dec 2026 (UTC): qwen3.5:9b vs gemma4:12b

Same 6 briefs, policy v1, one case at a time on a laptop RTX 3070 Ti (8 GB) with 16 GB RAM, about 20:10-21:15 UTC.
Commits: qwen's first four briefs ran on `6d6c629`; its last two and every gemma run on `c9b3b79` (main moved during
the night; none of the changes in between touch the draft prompt or the writer). A watchdog stopped a case only above
92 °C.

| brief | qwen3.5:9b | time (s) | gemma4:12b | time (s) |
|---|---|---|---|---|
| docklet | pass | 272 | crashed Ollama (3 of 3 tries) | - |
| fernly | pass | 283 | pass on the 2nd try (1st crashed) | 173 |
| lumawatt | pass | 229 | pass on the 2nd try (1st crashed) | 322 |
| parcelwise | pass | 211 | pass | 225 |
| quillnote | pass | 254 | pass | 411 |
| stackhound | fail: citations, policy `claims.must_cite_research` | 500 | crashed Ollama (3 of 3 tries) | - |
| **passing** | **5 of 6** | | **4 of 6** | |

**gemma4:12b crashes:** the Ollama runner exits while loading the model (`0xc0000409`, "CUDA error: shared object
initialization failed") in 7 of its 13 tries: every try on docklet and stackhound, also from an idle, cool GPU with
7 GB RAM free, and the first try on fernly and lumawatt (those two passed on a rerun). Ollama's own log showed low
RAM during some of the early tries, while other builds ran.

**Decision:** qwen3.5:9b stays the default writer. gemma4:12b passed fewer briefs and failed in a new way (a crash,
not a weak draft) in more than half its tries. It can still be tried with `STUDIO_MODEL=gemma4:12b`.

Runs: `2026-12-26-201050`, `-203644`, `-204110` (qwen); `-204954` to `-211509` (gemma, including the crashed tries).
