# Requirements Verification Questions: Module 2

## 1. How should we handle rules whose text ends at the next rule's heading?
The handbook has 12 rules, each starting with a heading like "### **FIN-001 Meals**". A rule's text runs until the next heading (or the end of the file).

**Recommended: Option A** — Each rule's text stops exactly at the start of the next heading, so the handbook is split cleanly into 12 passages with no overlap.

This is the simplest approach and matches what the tests expect: "FIN-003" must not appear in FIN-001's text.

Options:
- A: Text stops at the next heading
- B: Text includes the next rule's heading (would create overlap)
- C: Other (please describe)

[Answer]:

## 2. What score range should we return for passage relevance?
ChromaDB returns cosine distance (smaller means more similar). We need to convert this to a score where higher means better match.

**Recommended: Option A** — Score is 1 minus the distance, clamped between 0 and 1.

This gives an intuitive scale where 1.0 is a perfect match and 0.0 is completely unrelated. The clamping handles any edge cases where the distance might be slightly outside [0,1].

Options:
- A: Score = max(0, min(1, 1 - distance))
- B: Score = 1 - distance (no clamping)
- C: Score = distance directly (reverse scale)
- D: Other (please describe)

[Answer]:

## 3. How many passages should the search return?
The handbook has 12 rules total. We need to decide how many to pass to Gemini.

**Recommended: Option B** — Return the TOP_K (5) closest passages.

This gives Gemini enough context without overwhelming it, and matches what the code constant suggests. The tests expect at most TOP_K passages.

Options:
- A: Return all 12 rules every time
- B: Return TOP_K (5) passages
- C: Return a variable number based on score threshold
- D: Other (please describe)

[Answer]:

## 4. How should we extract rule IDs that the reply mentions?
Gemini's reply might mention rule IDs like "FIN-001" or "AUTO-001". We need to find which ones the search actually found.

**Recommended: Option A** — Use a regex to find all rule IDs in the reply, filter to only those in the search results, and return them in the order they first appear in the reply.

This preserves the order Gemini chose (likely putting the most important rule first) while blocking any made-up IDs like FIN-099.

Options:
- A: Extract IDs with regex, filter against search results, preserve reply's order
- B: Return search results in their original order, ignoring reply's order
- C: Return only the first rule ID mentioned
- D: Other (please describe)

[Answer]:

## 5. What should we do if Gemini mentions a rule ID multiple times?
A reply might say "FIN-001 covers meals (see FIN-001 for limits)".

**Recommended: Option A** — Each rule ID appears at most once in the result, at the position it first appears in the reply.

This prevents duplicate citations and keeps the list clean.

Options:
- A: Each ID appears once, at its first position
- B: Include duplicates if Gemini repeats an ID
- C: Other (please describe)

[Answer]:

## Assumptions

1. **The handbook format is stable**: Rules always start with "### **[RULE_ID] [Title]**" format and are separated by headings.

2. **ChromaDB is correctly configured**: The index uses cosine distance (not L2 or inner product), so 1 - distance gives a similarity score.

3. **Gemini embeddings are consistent**: The same embedding model and task type (RETRIEVAL_DOCUMENT for indexing, RETRIEVAL_QUERY for search) produces comparable vectors.

4. **The `.env` file exists and has a valid GEMINI_API_KEY**: Required for building the index and running live tests.

5. **The rule ID pattern is fixed**: Always capital letters, hyphen, three digits (e.g., FIN-001, AUTO-001, HR-017).
