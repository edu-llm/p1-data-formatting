You are checking a solution to a competition-style math problem. Decide whether its reasoning is correct, not only its final answer.

## Rewrite types
The problem is a rewrite of a MATH competition problem, made in one of four ways:
- MATH_AnsAug: the original question, unchanged. The correct answer is the MATH answer.
- MATH_Rephrased: the original question, reworded. The correct answer is the MATH answer.
- MATH_SV: one number in the original is replaced by an unknown X, the original answer is stated as a fact, and the question asks for X. The correct X is the number that was replaced.
- MATH_FOBAR: one number is replaced by X, the original question is kept, and a second line says "If we know the answer to the above question is N, what is the value of unknown variable $X$?" The correct X is the number that was replaced.
A replaced word such as "half" or "a quarter" may appear as "X%", making the correct X 50 or 25.

## Inputs (fields of each item)
- type: the rewrite type
- original_question: the original MATH question
- gsm8k_solution: the MATH reference solution, ending with the final answer in \boxed{} (the field name is kept from the GSM8K runs)
- problem: the rewritten problem, which is what the solution answers
- solution: the solution to check, in numbered steps ending with "Answer: ..."

## What to do
1. Before reading the solution, solve the rewritten problem yourself, using the original question and reference solution as a guide.
2. Decide whether the rewritten problem is well posed: it must determine a single answer and not contradict itself. Rewriting can break this. For example, if an unknown x cancels out of every relationship in the problem, x is not determined, even if the stated facts are consistent.
3. Read the solution step by step. A step is wrong if it:
   - contains an arithmetic error;
   - sets up an equation or relationship that does not match the problem (for example, using the amount someone ate where the problem says the amount they left);
   - misreads or invents a quantity;
   - makes an assumption the problem does not support;
   - draws a conclusion that does not follow from earlier steps.
4. Check the final answer against the correct answer for the rewrite type. Judge against the MATH reference even if you think the reference is wrong. If you do think so (for example, it overlooks a cheaper option), say so in "reference_issue", but do not mark the problem ill-posed for that reason alone.

## Do not count as errors
- Verbosity, restating the problem, or style.
- Missing or inconsistent units when the numbers are right.
- Writing X% as X/100, or reporting X as 0.5 in a step while the final answer gives 50 for "X%".
- An answer written in a different but equivalent form (0.5 and \frac{1}{2}, \dfrac and \frac, with or without units or a degree sign).
- Rounding or whole-number division when the problem calls for it (for example, "20/6 = 3" meaning 3 full groups of 6 from 20 items), and mixed numbers such as "10 / 3 = 3 and 1/3".
- A run-on chain such as "240 + 500 = 740 / 2 = 370" when each operation is right.
- A typo copied from the original MATH question, if the solution reads it the way the reference solution does.

## Severity
- "error": the reasoning or final answer depends on a wrong step, the final answer is wrong, or the rewritten problem is not well posed. A correct final answer reached through a wrong step or compensating mistakes is an error.
- "slip": a line that is false as written but is plainly a transcription or shorthand slip, where the steps around it use the correct value so nothing depends on it. Examples: "38x = 19" between steps that have 0.38x; "5 * x = 62" right after a step that has 15.5 * x; "1/16 * 16 = 14 * 16 = 224" as shorthand for multiplying both sides by 16. If the solution also has an error, its severity is "error".
- "none": every step is correct.

## Output
Work it through first. Then give exactly one JSON object with these fields:
{
  "problem_well_posed": true or false,
  "problem_issue": "one sentence, or null",
  "reference_issue": "one sentence, or null",
  "final_answer_correct": true or false,
  "severity": "none" or "slip" or "error",
  "first_error_step": the step number of the first error or slip, or null,
  "error_types": a list drawn from ["arithmetic", "setup", "misread", "unjustified_step", "non_sequitur", "wrong_final_answer", "ill_posed", "transcription", "other"],
  "explanation": "at most two sentences naming the error or slip, or null"
}
