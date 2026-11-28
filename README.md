# Same Content, Different Format

Code, licenses and result summaries for the two experiments in *Same Content, Different Format: QA Augmentation and
Faded Worked Examples Under a Fixed Training Budget*.

| Directory | Experiment |
| --- | --- |
| [`qa/`](qa/) | QA formatting: OpenStax claims trained as plain facts, diverse prose or diverse question-answer pairs, then scored on held-out questions about the same claims |
| [`worked-examples/`](worked-examples/) | Worked examples: math word problems trained as final answers only, complete solutions, or solutions whose steps fade out, then scored on held-out problems |

Each directory has its own README with the design, layout and commands.

## Data and checkpoints

Data, model samples and checkpoints are on the Hugging Face Hub, in the collection
[nzhao721/data-formatting](https://huggingface.co/collections/nzhao721/data-formatting-6af79ed33ce7e09c331ba57b):

| Experiment | Data | Checkpoints |
| --- | --- | --- |
| QA formatting | [nzhao721/qa-formatting-data](https://huggingface.co/datasets/nzhao721/qa-formatting-data) | [nzhao721/qa-formatting-models](https://huggingface.co/nzhao721/qa-formatting-models) |
| Worked examples | [nzhao721/worked-examples-data](https://huggingface.co/datasets/nzhao721/worked-examples-data) | [nzhao721/worked-examples-models](https://huggingface.co/nzhao721/worked-examples-models) |

## Earlier release repositories

This repository supersedes [edu-llm/p1-qa-results](https://github.com/edu-llm/p1-qa-results) and
[edu-llm/p1-scaffolding-results](https://github.com/edu-llm/p1-scaffolding-results). `qa/original-run/` and
`qa/five-seed-replication/` keep the records of the original QA run and of the five-seed replication from the first.

## License

| What | License |
| --- | --- |
| Code in this repository | Apache License 2.0 (`LICENSE`) |
| QA-formatting data and checkpoints (OpenStax-derived) | CC BY 4.0, with six titles under CC BY-NC-SA 4.0 (`qa/LICENSE`) |
| Third-party material in the worked-example experiment | see `worked-examples/NOTICE.md` |
