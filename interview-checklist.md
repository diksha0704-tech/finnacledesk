# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.(module 1):FinnacleDesk is an AI-based application that helps employees understand company policies and submit claims. It has a frontend, backend, Gemini AI and tools, where each part performs a different task. This makes the project easy to manage and maintain.

1.(module 3a):My project has a chat page, a server, `handle()`, an AI agent, and tools. The chat page sends the user's question to the server, `handle()` manages the request, and the agent uses tools to get the required data or perform tasks. I kept these parts separate to make the project easier to understand, maintain, and extend.

1.(module 3b):The chat page sends the user's message to the server, which passes it to `handle()`. The guard checks privacy before the agent responds using tools like handbook search and expense claims. I would not add unnecessary features like conversation memory because they are not required in this project and would make the system more complex.

2.(module 2):The system uses RAG (retrieval-augmented generation) to verify answers against the company handbook. The `found_rule_ids()` function filters citations to show only rule IDs that the search actually found, blocking made-up IDs like FIN-099. When I tested asking about FIN-099, the system correctly returned no citations and marked confidence as "unsure".

2.(module 6):Our automated evaluation suite ran all 14 test cases in replay mode and they all passed. The hallucination rate was 0%, meaning the AI never invented rule IDs or treated made-up rules as real. This gives us confidence that the system answers correctly and doesn't make up information.

3.(module 3b):The agent cannot access other employees' claims or make approval decisions. The claims tool accepts no employee ID as input, and the guard refuses requests about other employees before any AI call. The agent also has a 4-call limit, while claim approval is decided by the manager, not the AI.

3.(module 4):The `decide_claim()` function in `claim_rules.py` makes the final decision using deterministic rules, not AI. Duplicate claims are refused (FIN-008), late claims over 30 days are refused (FIN-003), over-limit claims go to manager review, and claims passing all checks are approved automatically (AUTO-001). The code decides on facts and cannot be manipulated by text on a receipt.

3.(module 5):The agent cannot directly approve or reject a manager-review claim just by generating a response. Decisions require a valid signed link that the manager clicks. Each link carries an HMAC-SHA256 signature made with a secret key only the server holds, so forged links are rejected. The `check_token()` function uses `hmac.compare_digest()` for timing-safe signature comparison and validates token expiry before accepting any decision.

4.(module 1):If the Gemini API fails, our system tries the request up to three times. It waits longer after every failure using exponential backoff. If all attempts fail, it shows an error message instead of crashing

4.(module 3a):The agent cannot access another employee's claims, make final claim decisions, or approve claims by itself. These restrictions are enforced through the tools and backend code, which check the employee's identity, refuse unauthorised requests before AI calls, and limit the agent to 4 calls. The code makes the claim decision, while the manager gives final approval.

5.(module 1):Only the required information is sent to the Gemini model. We use sample employee data during development to protect personal information. Our API keys are stored in the .env file.

5.(module 3a):Only the required project data, such as made-up employee and expense claim details, should go to the AI model. API keys are stored safely in `.env` and should never be sent to the model. The employee's identity (asker ID) is taken from trusted request metadata, not from the user's message.

6.(module 2):The handbook search uses vector embeddings with cosine similarity to find meaning, not just matching words. The `search()` function returns the top 5 closest passages (top-k algorithm), and `found_rule_ids()` uses a set to check rule IDs in constant time regardless of how many rules exist. My implementation achieved a 71% retrieval score for the meal limit question, correctly matching FIN-001.

6.(module 3b):Our system uses different data structures and algorithms for different tasks. For example, vector search finds relevant handbook information, sets help check duplicate claims, and regex detects employee IDs for privacy. We use LangGraph StateGraph to control the agent's steps and a state machine to track claim status. These make the system faster, safer and easier to manage.

6.(module 4):The duplicate check in `decide_claim()` uses a set of normalized (vendor, expense_date) tuples built once from the employee's earlier claims. This makes each duplicate lookup constant-time, regardless of how many claims exist. Rule data comes from a dictionary read from the rule card CSV file, and each check is recorded as a dictionary in a list with rule_id, name, what was checked, and whether it passed.

6.(module 5):The system uses a guarded SQL UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'` to record decisions. This ensures only the first valid approval or rejection is recorded, because the second UPDATE finds no matching row (status already changed). The row count tells whether this click was first, preventing simultaneous or repeated clicks from overwriting the initial decision. This is implemented in `record_decision()` in links.py.

7.(module 1):The cost of an answer depends on the input and output tokens used by Gemini. We measure the token usage and response time to understand the performance of our application. The actual cost and time depend on the API usage.

7.(module 4):Reading a receipt (RC-01) used 1,564 tokens with Gemini. The filing decision and duplicate detection used 0 AI tokens because `decide_claim()` runs in pure Python code with no AI calls. This makes claim decisions fast (under 0.02 seconds), deterministic, and free from per-claim AI costs. The four_ways lab showed that code-based decisions cannot be manipulated by text on receipts.

7.(module 6):Our eval report showed the full test run cost an estimated $0.0090 for 16 AI calls across 14 test cases. The median latency was 3.73 seconds per case that calls Gemini. These metrics help us understand the system's performance and cost at scale.

8.(module 1):I developed FinnacleDesk module by module with the help of Kiro AI as a coding assistant. I used it for coding, debugging and documentation, and GitHub to save and track my project changes. I also tested the application after making changes..

8.(module 3a):I built the project step by step across Modules 1, 2, and 3a, using the given starter code and implementing the required functions, handbook search, and expense claims tool. I followed the workflow, tested my changes, reviewed Kiro's notes in `guide-history`, and saved each completed stage using Git tags. I also reviewed Kiro's suggestions instead of accepting everything blindly, keeping only changes that matched the project requirements.

8.(module 3b):I built FinnacleDesk module by module, from the Gemini connection and handbook search to the MCP expense claims tool, privacy guard and LangGraph agent. I used the given starter code, followed Kiro's G.U.I.D.E. workflow, tested my changes and saved each completed module using Git commits and tags. I kept the project limited to the required features instead of adding unnecessary conversation memory, which would make the system more complex.

8.(module 5):I built FinnacleDesk module by module, starting with the provided starter code and adding the required features in each module, as recorded in my Git tags and Kiro notes in `guide-history`. I used Kiro to understand requirements, plan and implement changes, debug errors, and run tests, while using Git commits and tags to track my progress. I reviewed Kiro's suggestions instead of blindly accepting them and rejected recommendations whenever they did not match the project requirements or existing design.

8.(module 6):I built FinnacleDesk step by step across six modules, adding the required features and testing them. I used Kiro to understand requirements, plan and make changes, and used Git commits, tags, and `guide-history` notes to track my work. Kiro suggested adding extra evaluation cases for missing dates, international currency, and multiple items, but I did not add them because Module 6 required only the two specified cases.