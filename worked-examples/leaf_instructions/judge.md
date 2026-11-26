# Leaf instructions: judge

Your prompt gives four values: BATCH, ITEMS_DIR, RUN_NAME and JUDGE_PROMPT (a file path). You are judging the items in `<WORKDIR>\items\<ITEMS_DIR>\batch_<BATCH>.jsonl`.

1. Read the file named by JUDGE_PROMPT. It is your judging instructions. Read your batch file. Read no other file: no other batch, no other output, nothing else in the repository.
2. Your output file is `<WORKDIR>\out\<ITEMS_DIR>\<RUN_NAME>\batch_<BATCH>.jsonl`. If it already exists, it holds items already judged: skip those instance_ids and continue with the rest. Never rewrite or delete lines already in it.
3. Go through the items in order, one at a time. For each, follow the judging instructions fully: solve the problem yourself first, decide whether it is well posed, then check the solution step by step. You may use a calculator or Python for arithmetic only; the judgment of each step is yours.
4. As soon as you finish an item, append exactly one line to your output file: a single-line JSON object with "instance_id", then "judge_model" (the name of the model you are running on, or null if you do not know it), then the eight fields of the judging instructions' output format. Use UTF-8 and write one object per line, with no pretty-printing and no other text in the file.
5. Write your lines with a file-writing tool, or with a Python script that writes each object with json.dumps. Never put text inside a shell command string: PowerShell and bash expand `$` and treat backslashes and backticks specially, which silently deletes text such as "$20".
6. Do not launch subagents and do not retry anything. When you have gone through all items, reply with one line: the batch id, the number of items you appended, and how many you gave severity "error" and "slip". Then stop.
