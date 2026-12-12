# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` — Fill `split_into_rules()`
**What changes:** Implement the function that takes cleaned handbook text and returns a list of 12 rule dictionaries.

**Implementation:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Calculate text boundaries: starts after the heading line, ends at the next heading (or EOF)
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why:** This parses the handbook into passages that can be embedded and stored in ChromaDB.

### 2. `handbook_search.py` — Fill `search()`
**What changes:** Implement the function that takes a question string and returns the TOP_K most relevant passages.

**Implementation:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results from ChromaDB's response structure
- For each result, build a dict with rule_id, title, text, source (from metadata) and score (1 - distance, clamped to [0,1])
- Return list of passage dicts, best first (ChromaDB returns them in that order)

**Why:** This performs the semantic search that finds relevant handbook rules for a question.

### 3. `handbook_search.py` — Fill `found_rule_ids()`
**What changes:** Implement the function that takes a reply string and passages list, returning only the rule IDs mentioned in the reply that exist in passages.

**Implementation:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter the reply IDs to keep only those in the passages set
- Remove duplicates while preserving order (first occurrence wins)
- Return the filtered list

**Why:** This prevents made-up rule IDs from appearing as citations.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - Tests all three functions using saved handbook and fake embedder
   - The live test (marked with `@pytest.mark.live`) will be skipped

2. **Build the index:** `uv run build_index.py`
   - Downloads handbook (or uses saved copy)
   - Embeds all 12 rules with real Gemini API
   - Stores in ChromaDB
   - Should end with "Rules indexed: 12"

3. **End-to-end CLI test:** `uv run ask.py "What is my meal limit?" --as E012`
   - Tests the full flow: search → Gemini → citations
   - Should cite FIN-001
   - Citations should only list rules the reply actually mentions

4. **Made-up rule test:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Should show no citation for FIN-099 (since it doesn't exist)

5. **Code quality:** `uv run check.py`
   - Runs all project checks (linting, formatting, etc.)

## What We Will Not Do

- **Not changing the given helpers:** The download, cleaning, embedding and ChromaDB storage in `build_index.py` are already complete and work correctly.

- **Not changing `handler.py`:** The integration with search and citation filtering is already implemented; it just needs our three functions.

- **Not changing the locked test file:** `tests/test_module2.py` is locked; if we want extra tests, we'd create a new file.

- **Not adding a UI for search:** Module 2 is backend only; the existing chat page already uses the handler.

- **Not optimizing embeddings or indexing:** We use the given embedding model (gemini-embedding-2) and ChromaDB defaults as specified.

## Unit of Work

This is one unit: implement three related functions that together enable RAG over the handbook. All three must work for the feature to be complete.
