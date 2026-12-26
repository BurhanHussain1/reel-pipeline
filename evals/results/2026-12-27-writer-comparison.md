# Writer comparison, 27 Dec 2026: qwen3.5:9b vs gemma4:12b

Same 6 briefs, same commit (`6d6c629`), policy v1, one case at a time on a laptop RTX 3070 Ti (8 GB) with 16 GB RAM.
File names are UTC (26 Dec, about 20:10-21:15). A watchdog stopped a case only above 92 °C.

| brief | qwen3.5:9b | time (s) | gemma4:12b | time (s) |
|---|---|---|---|---|
| docklet | pass | 272 | crashed Ollama (3 of 3 tries) | - |
| fernly | pass | 283 | pass | 173 |
| lumawatt | pass | 229 | pass | 322 |
| parcelwise | pass | 211 | pass | 225 |
| quillnote | pass | 254 | pass | 411 |
| stackhound | fail: citations, policy `claims.must_cite_research` | 500 | crashed Ollama (3 of 3 tries) | - |
| **passing** | **5 of 6** | | **4 of 6** | |

**gemma4:12b crashes:** on docklet and stackhound the Ollama runner exits while loading the model
(`0xc0000409`, "CUDA error: shared object initialization failed"), also from an idle, cool GPU with 7 GB RAM free.
Two earlier gemma failures on fernly and lumawatt were out-of-memory while other builds ran; both pass on a rerun.

**Decision:** qwen3.5:9b stays the default writer. gemma4:12b passed fewer briefs and failed in a new way (a crash,
not a weak draft). It can still be tried with `STUDIO_MODEL=gemma4:12b`.

Runs: `2026-12-26-201050`, `-203644`, `-204110` (qwen); `-204954` to `-211509` (gemma, including the crashed tries).
