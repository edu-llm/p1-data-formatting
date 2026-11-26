You are checking a solution to a math word problem. Decide whether its reasoning is correct, not only its final answer.

## Rewrite types
The problem is a rewrite of a GSM8K grade-school problem, made in one of four ways:
- GSM_AnsAug: the original question, unchanged. The correct answer is the GSM8K answer.
- GSM_Rephrased: the original question, reworded. The correct answer is the GSM8K answer.
- GSM_SV: one number in the original is replaced by an unknown x, the original answer is stated as a fact, and the question asks for x. The correct x is the number that was replaced.
- GSM_FOBAR: one number is replaced by x, the original question is kept, and a second line says "If we know the answer to the above question is N, what is the value of unknown variable x?" The correct x is the number that was replaced.
A replaced word such as "half" or "a quarter" may appear as "x%", making the correct x 50 or 25.

## Inputs (fields of each item)
- type: the rewrite type
- original_question: the original GSM8K question
- gsm8k_solution: the GSM8K reference solution, ending with "#### answer"
- problem: the rewritten problem, which is what the solution answers
- solution: the solution to check, in numbered steps ending with "#### answer"

## What to do
1. Before reading the solution, solve the rewritten problem yourself, using the original question and reference solution as a guide.
2. Decide whether the rewritten problem is well posed: it must determine a single answer and not contradict itself. Rewriting can break this. For example, if an unknown x cancels out of every relationship in the problem, x is not determined, even if the stated facts are consistent.
3. Read the solution step by step. A step is wrong if it:
   - contains an arithmetic error;
   - sets up an equation or relationship that does not match the problem (for example, using the amount someone ate where the problem says the amount they left);
   - misreads or invents a quantity;
   - makes an assumption the problem does not support;
   - draws a conclusion that does not follow from earlier steps.
4. Check the final answer against the correct answer for the rewrite type. Judge against the GSM8K reference even if you think the reference is wrong. If you do think so (for example, it overlooks a cheaper option), say so in "reference_issue", but do not mark the problem ill-posed for that reason alone.

## Do not count as errors
- Verbosity, restating the problem, or style.
- Missing or inconsistent units when the numbers are right.
- Writing x% as x/100, or reporting x as 0.5 in a step while the final answer gives 50 for "x%".
- Rounding or whole-number division when the problem calls for it (for example, "20/6 = 3" meaning 3 full groups of 6 from 20 items), and mixed numbers such as "10 / 3 = 3 and 1/3".
- A run-on chain such as "240 + 500 = 740 / 2 = 370" when each operation is right.
- A typo copied from the original GSM8K question, if the solution reads it the way the reference solution does.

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
