"""Replay the deterministic batch stream to get each arm's per-run token counts, and write the QA token-matched
save targets (= prose's counts). Usage: tok_targets_54.py R54"""
import json, sys
from pathlib import Path
R = Path(sys.argv[1])
sys.path.insert(0, str(R / 'scripts'))
from train_qa import load_docs, Batches
from tokenizers import Tokenizer
tok = Tokenizer.from_file(str(R / 'tokenizer' / 'tokenizer.json'))
PHASES = {'base': (93220, 20260725), 'continue': (53792, 20260726)}
out = {}
for cond in ['q0_normal_fact', 'q1_diverse_prose', 'q3_diverse_qa']:
    docs = load_docs(R / 'data' / 'training_documents.jsonl', cond, tok)
    lens = [len(d) for d in docs]
    out[cond] = {'n_docs': len(docs), 'one_pass_tokens': sum(lens)}
    for ph, (steps, seed) in PHASES.items():
        b = Batches(len(docs), 128, seed)
        out[cond][ph] = sum(lens[i] for s in range(steps) for i in b.at(s))
        out[cond][ph + '_passes'] = steps * 128 / len(docs)
    print(cond, json.dumps(out[cond]), flush=True)
qa = R / 'runs' / 'q3_diverse_qa'
qa.mkdir(parents=True, exist_ok=True)
for ph in PHASES:
    (qa / f'save_at_tokens.{ph}.json').write_text(json.dumps([out['q1_diverse_prose'][ph]]) + '\n')
(R / 'token_counts.json').write_text(json.dumps(out, indent=1) + '\n')
print('QA/prose one-pass ratio', out['q3_diverse_qa']['one_pass_tokens'] / out['q1_diverse_prose']['one_pass_tokens'])
