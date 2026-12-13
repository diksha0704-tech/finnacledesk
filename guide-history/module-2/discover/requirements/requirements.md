# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook as the source of truth, not Gemini's training data. The finance team must be able to verify every answer by checking its sources, so only real handbook rules appear as citations—never rule IDs that Gemini invents.

## Functional Requirements

### FR1: Parse the handbook into searchable passages
**Requirement:** Split the handbook into 12 separate passages, one per rule, each containing the rule ID (e.g., FIN-001), title (e.g., Meals), the rule's text, and the full content for embedding.

**How it works:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find each rule heading. A rule's text starts after its heading and runs until the next heading (or the end of the file), with no overlap between rules.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are returned with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001's text contains "2,500" but not "FIN-003", proving rules don't overlap.

### FR2: Find relevant handbook passages by meaning
**Requirement:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked best first, with a similarity score from 0 to 1.

**How it works:** The `search()` function converts the question to a vector using `embed_question()`, queries the ChromaDB collection with `open_collection()`, and calculates each passage's score as 1 minus its cosine distance (clamped between 0 and 1). Higher scores mean closer matches.

**Test:** `test_the_closest_rule_comes_first()` checks that a fake embedder pointing at FIN-003 returns FIN-003 first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies that scores descend and all required fields (rule_id, title, text, source, score) are present.

### FR3: Show only verified rule IDs as sources
**Requirement:** When Gemini's reply mentions rule IDs, show as citations only those IDs that the search actually found, in the order the reply first mentions them. Rule IDs the search didn't find (like FIN-099) never appear as sources.

**How it works:** The `found_rule_ids()` function uses a regex to extract all rule IDs from the reply, filters the list to keep only IDs present in the search results, removes duplicates (keeping first occurrence), and returns them in reply order.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that a reply mentioning FIN-099 and FIN-001 returns only FIN-001 when the search found FIN-001 and FIN-003. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies the full flow: when the search finds FIN-001 and FIN-011, but Gemini replies with "FIN-001" and "FIN-099", only FIN-001 appears in citations.

## Guardrails

### G1: No invented rule IDs in citations
**What must never happen:** A rule ID that the search didn't find (such as FIN-099) must never appear in the desk's citations, even if Gemini mentions it in the reply text.

**How the code enforces it:** The `found_rule_ids()` function acts as a filter: it builds a set of rule IDs from the search passages, then keeps only reply IDs present in that set. The handler uses this filtered list to build citations, so made-up IDs are blocked before they reach the user.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` mocks the full chain (search returns FIN-001 and FIN-011, Gemini replies with "FIN-001" and "FIN-099") and verifies that citations contain only `["FIN-001"]`.

### G2: Rule text boundaries are correct
**What must never happen:** One rule's text must not include the next rule's content, which would give Gemini the wrong context for a citation.

**How the code enforces it:** The `split_into_rules()` function finds each rule heading's position and sets the text to end exactly at the start of the next heading (or at EOF for the last rule). The regex match positions define the boundaries.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains its own paragraph ("2,500") but not "FIN-003", proving the split is clean.

### G3: Score calculation is consistent
**What must never happen:** Passages must not get inverted rankings (lower score appearing before higher) or scores outside the 0-1 range, which would break the desk's confidence levels.

**How the code enforces it:** The `search()` function calculates score as `max(0, min(1, 1 - distance))`, clamping to [0,1], and returns passages in the order ChromaDB provides them (best match first by default). No re-sorting is needed.

**Test:** `test_passages_are_best_first_with_all_their_fields()` verifies that scores are descending and all lie in [0.0, 1.0].
