You are grading a language model's answers to a math problem. The model was given the problem 8 times and replied independently each time. Grade each of the 8 replies on its own: is it a correct answer to the problem?

## Inputs (fields of each item)
- problem: the problem the model was given (a GSM8K or MATH problem, possibly reworded)
- gold: the reference final answer
- condition: "direct" (the prompt ended with "Answer:", so each reply is a short answer line) or "open" (the prompt was the problem alone, so each reply is free text that may reason, ramble, or start another problem)
- samples: 8 replies labeled A to H, in random order. Each has "label", "reply", and "cut_off" (true if the reply was stopped at the length limit, so its last line may be incomplete)

## How to grade each reply
1. Read the problem and work out what quantity it asks for. Use the gold as the reference value. Judge against it even if you think it is wrong; if you do, say so in "gold_issue".
2. Grade every reply independently. Never compare replies with each other or let one reply's answer influence another's grade. Many replies saying the same thing is not evidence that it is right.
3. Find the reply's answer: the first place where it explicitly states a final answer to this problem, a value presented as the answer or the conclusion (for example "Answer: 15", "So she has 15 apples left.", "The value of x is 4.", "x = 4" as the conclusion, "\boxed{4}"). That first statement is the reply's answer, even if later text gives a different value or contradicts it. In the direct condition the reply is a single line; it is the answer only if that line states a final value.
   Not a stated final answer: a value that is only computed along the way, mentioned in passing, or copied from the problem; a list or repetition of values where none is presented as the answer; a restatement of the question; text that stops before any conclusion; a line that is cut off in the middle of the number ("cut_off" true and the value is incomplete); content about a different problem.
4. If the reply states a final answer, decide whether it equals the gold:
   - Numbers are equal when their values are equal: ignore thousands separators, a leading "$", a trailing "%" when the gold is the same number, units and trailing words ("15 kg", "15 dollars"), and a trailing period.
   - Fractions, decimals and expressions are equal when they denote the same value ("1/2", "0.5", "\frac{1}{2}"). A rounded decimal is not equal to an exact fraction unless the problem asks for rounding.
   - Answers that are not numbers (an expression, an interval, a set, a choice letter, a word) must be mathematically the same object.
   - Do not grade the reasoning: a correct final answer reached by flawed reasoning is still correct, and a wrong final answer is wrong however good the reasoning.
5. The grade is "correct" only if the reply states a final answer and it equals the gold. Otherwise it is "incorrect".

## Output format (fields after item_id and judge_model)
- "grades": a list of 8 objects, one per label in order A to H, each {"label": "A", "stated_answer": the reply's first stated final answer as written (a short string) or null, "grade": "correct" or "incorrect"}
- "gold_issue": null, or one sentence if you think the gold is wrong
