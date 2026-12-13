# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get matches with positions
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each rule, determine text boundaries:
  - Start: position after the heading line (find the newline after the match)
  - End: start of next rule's heading (or end of text for the last rule)
- [x] Extract and strip the text between boundaries
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with keys: rule_id, title, text, full_content

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection object
- [x] Query the collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Parse ChromaDB's result structure to extract ids, distances, and metadatas
- [x] For each result, calculate score as `max(0, min(1, 1 - distance))`
- [x] Build passage dict with: rule_id, title, text, source (from metadata), and score
- [x] Return list of passage dicts (ChromaDB already returns them best-first)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter reply IDs to keep only those in the valid set
- [x] Remove duplicates while preserving first-occurrence order (use dict.fromkeys() or manual loop)
- [x] Return filtered list of rule IDs

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] Quote the pytest summary line

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify it downloads/uses saved handbook
- [x] Verify it embeds and stores all rules
- [x] Confirm output ends with "Rules indexed: 12"

## Step 6: Test meal question via CLI
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Verify citations list only includes rules the reply mentions
- [x] Quote the citations section

## Step 7: Test made-up rule via CLI
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099
- [x] Quote the citations section (or note that it's empty/shows "unsure")

## Step 8: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Quote each check's result
