# Notices

- `gen/grader/orig/` and `gen/grader/olmo_shim/` are adapted from OLMo-core's `src/scripts/hypothesis/worked_examples/`
  (commit `0f479cf0`), distributed under the Apache License 2.0.
- `metamath_src/` records the MetaMath commit (`fe667b14`) whose prompts and code generated the training text, with that
  repository's license file. The code is not copied here.
- The base checkpoint, `allenai/DataDecide-dolma1_7-no-FLAN-300M`, is released by the Allen Institute for AI under the
  Apache License 2.0. It is not redistributed here.
- GSM8K and MATH problems are MIT-licensed. The training and evaluation data are on the Hugging Face Hub
  (`nzhao721/worked-examples-data`), not in this repository.
- The training text was written with Claude Sonnet 5.5 and judged by Claude Sonnet 5.5 and Gemini 4 Argon. The model
  samples were graded by Claude Sonnet 5.5.
