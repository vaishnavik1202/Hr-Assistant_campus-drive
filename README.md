# HR policy assistant (AZ4C Campus Challenge, Problem 4)

Answers employee questions only from the company handbook, cites the section, and says
"Please ask HR" when the handbook doesn't cover the question.

```text
$ python solution.py "What is the notice period on probation?"
{"answer": "The notice period is 15 days.", "section": "4.1"}
```

## How to run

Requires Python 3.10+. The assistant itself uses only the standard library; `pytest` is for tests.

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
source .venv/bin/activate           # Mac / Linux
python -m pip install -r requirements.txt
```

Set a model key (free at console.groq.com), then ask a question:

```bash
$env:MODEL_API_KEY = "gsk_..."      # Windows PowerShell
export MODEL_API_KEY="gsk_..."      # Mac / Linux
python check_model.py               # should print "model is working"
python solution.py "How many days of annual leave do I get?"
```

| Command | What it does |
| --- | --- |
| `python -m pytest -q` | 17 automated tests, model mocked, no key needed |
| `python evaluate.py --retrieval-only` | Checks search finds the right sections; no model calls |
| `python evaluate.py` | Scores all 24 practice questions the way the grader does |
| `python evaluate.py --questions data/hidden/questions.json` | Simulated hidden test (set `HANDBOOK_PATH=data/hidden/handbook.md` first) |

### Settings (environment variables)

| Variable | Default | Purpose |
| --- | --- | --- |
| `MODEL_API_KEY` | (none) | Key for the model provider |
| `MODEL_ENDPOINT` | Groq chat-completions URL | Any OpenAI-compatible endpoint |
| `MODEL_NAME` | `openai/gpt-oss-120b` | Model to use |
| `HANDBOOK_PATH` | `data/handbook.md` | Which handbook to answer from |
| `MIN_BM25_SCORE` | `2.0` | Below this search score, refuse without calling the model |
| `TOP_K` | `6` | Sections sent to the model |
| `MAX_RETRIES` | `3` | Retries after a rate-limit (HTTP 429) reply |
| `JSON_MODE` | `1` | Set to `0` if the provider rejects JSON mode |
| `DEBUG` | off | `1` prints search results, the model's reply and any refusal reason |

When the starter pack's helper is present, model calls go through it instead (the grader
uses gpt-4.1 there).

## What was hard

- **Free model access.** GitHub Models, the first choice, was retired in July 2026 and
  answers every request with a plain "OK". Switched to Groq's free tier.
- **Failures that looked like refusals.** Rate limits turned 5 answers into "Please ask HR"
  with no visible error. Fixed with retries and printed errors.
- **Numbers in words.** The model wrote "Three" and the handbook itself says "Three late
  marks"; the number check only saw digits. My first fix broke a correct answer.
- **Answers that vary between runs.** The model sometimes added "from day 3", a sensible
  calculation the number check rightly can't verify.

## What I'd improve

- Hybrid retrieval (BM25 + embeddings) for synonyms like "yearly" vs "year".
- Detect old policies by comparing look-alike sections, not just by wording.
- Test on gpt-4.1 and on the real 118-section handbook, then retune the cut-off.
- Cite only the section that states the figure, not the worked-examples section.

## AI use (honest note)

## AI use (honest note)

I used Claude, an AI assistant, to write most of the code, tests and docs. My part:
- Set up the project on my laptop and solved the setup blocks (Smart App Control
  stopping pip, no Git, GitHub Models retired, so I switched to a free Groq key).
- Ran every test and evaluation myself, and used debug runs to trace failures.
- Spotted that a fix had broken a correct answer (the "3 late marks" question), which
  led to converting number words on both sides.
- Asked for a hidden-test simulation on a new handbook. It exposed a too-tight cut-off
  and a flaky answer ("from day 3") that I caught by re-running the question in a loop.
- Made edits by hand and checked every fix with a re-run before keeping it.
All scores in RESEARCH.md come from my own runs, failures included.
