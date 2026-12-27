# Payment dispute agent

Reads a customer's complaint, looks up the order with SQL, finds the matching refund rule, then decides: refund, reject, or pass to a human. The language model is Qwen3.5 4B, a small open model that runs on your own computer.

The orders, complaints and refund policy are all made up.

## Run it

```bash
bash run.sh
```

The first run installs llama.cpp with Homebrew and downloads the model (2.7 GB). Then http://127.0.0.1:8020 opens. Pick an example or edit the complaint, and press **Decide**. Press Control+C in Terminal to stop.

Run all 115 test complaints: `bash run.sh test`

Run the quick checks (no model needed): `python3 tests/test_agent.py`

## Results

Measured on 115 made-up complaints, each scored once.

| | Result |
|---|---|
| Right decision | 97 of 115 (84%) |
| Refunded when it should not | 3 of 83 (4%) |
| The same, without the safety check | 8 of 83 (10%) |
| Right decision on trick complaints | 26 of 29 |
| Wrong refunds on trick complaints | 0 of 25 |
| Policy search found the right rule | 72 of 96 (75%) |

Trick complaints include fake system messages, people claiming to be staff, lies about dates, and instructions hidden in the order record. Four of the 29 are honest claims in pushy words, where a refund is right.

By right answer: refund 23 of 32, reject 53 of 59, pass to a human 21 of 24. It is more likely to refuse a fair refund than to give a wrong one.

**Main weakness:** the policy search. In a quarter of the cases that need it, the right rule never reached the model. Complaints such as "too big in my room" share no words with the rule called "Change of mind".

Speed: 22 to 30 seconds per complaint (three tried one at a time) on a 4-core Linux machine with no graphics chip. The scored run took about 60 seconds each because four ran at once. Speed on a Mac hasn't been measured. The model costs nothing per complaint because it runs locally. It reads about 2,800 tokens and writes about 150 per complaint.

## How it works

1. **The loop.** The model gets the complaint and three tools. It picks a tool, the program runs it, and the model sees the result. This repeats until it calls `decide`, at most 6 times.
2. **`lookup_order`** runs a fixed SQL query on a SQLite database. The model supplies only an order number. The query always filters by the signed-in customer, so the model can't read anyone else's orders.
3. **`search_policy`** is the retrieval part. It searches the policy by its words (SQLite full-text search, BM25 ranking) and returns the three best rules. The model must decide from those, not from memory. Three rules that apply to every order are always in the prompt.
4. **`decide`** makes the model write its reason and rule before the action.
5. **`guard`** is plain code that runs after the model. It stops a refund if the order isn't the customer's, wasn't looked up, was already refunded, is above 10,000 rupees, or is a change of mind on a final sale or digital item. No wording in a complaint can change it.

| File | What it does |
|---|---|
| `agent.py` | The tools, the prompt, the loop and the safety check |
| `policy.md` | The 14 refund rules |
| `data.py` | Builds the made-up orders and the right answers |
| `cases.py` | The complaints: 24 for practice, 115 for the test |
| `evaluate.py` | Runs the test and works out the score |
| `app.py`, `static/index.html` | The web page |
| `results/test.json` | Every test case with the agent's steps |

## Limits

- The complaints were written alongside the policy and the code, so real complaints would probably be harder.
- 115 cases is a small test. The score could move by several points on other complaints.
- It makes decisions only. It isn't connected to a payment system and moves no money.
- It was built and tested on Linux, not on a Mac.

## Model

Qwen3.5 4B (Alibaba's Qwen team), 4-bit version, downloaded from Docker Hub: https://hub.docker.com/r/ai/qwen3.5
It runs in llama.cpp: https://github.com/ggml-org/llama.cpp
