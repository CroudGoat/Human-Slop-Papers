import ast
from pathlib import Path
import torch

source = ast.parse(Path('orpo_trainer.py').read_text())
method = next(n for n in ast.walk(source) if isinstance(n, ast.FunctionDef) and n.name == "compute_logps")
exec(compile(ast.Module(body=[method], type_ignores=[]), "orpo_trainer.py", "exec"))
# Vocabulary is EOS/PAD, A, B. Both continuations see the same first distribution.
probs = torch.tensor([[[.1, .55, .35], [.9, .05, .05], [.001, .4995, .4995], [.2, .4, .4]],
                      [[.1, .55, .35], [.9, .05, .05], [.90, .05, .05], [.2, .4, .4]]], dtype=torch.float64)
ids = torch.tensor([[1,1,0,0],[1,2,0,0]])
full = torch.tensor([[1,1,1,0]]*2)
prompt = torch.tensor([[1,0,0,0]]*2)
for n in (3,4):
    logits = probs[:,:n].log().requires_grad_()
    lp = compute_logps(None, prompt[:,:n], ids[:,:n], full[:,:n], logits)
    odds = lp - torch.log1p(-lp.exp())
    margin = odds[0]-odds[1]
    loss = -torch.nn.functional.logsigmoid(margin)
    loss.backward()
    print("width",n,"logp",lp.tolist(),"log_odds_ratio",margin.item(),"L_OR",loss.item(),"post_eos_grad",logits.grad[:,2,0].tolist())
    assert (margin>0).item() == (n==3)
    if n == 3:
        assert torch.allclose(lp, torch.tensor([.55*.90,.35*.90],dtype=torch.float64).log()/2)
    else:
        assert torch.allclose(lp, torch.tensor([.55*.90*.001,.35*.90*.90],dtype=torch.float64).log()/3)

from types import SimpleNamespace
method = next(n for n in ast.walk(source) if isinstance(n, ast.FunctionDef) and n.name == "compute_loss")
exec(compile(ast.Module(body=[method], type_ignores=[]), "orpo_trainer.py", "exec"))
wandb = SimpleNamespace(log=lambda *args: None)
seen = []
def probe(**kw):
    seen.append(kw["labels"].tolist())
    return SimpleNamespace(loss=torch.tensor(0.), logits=probs[len(seen)-1:len(seen)].log())

for disable in (True, False):
    seen.clear()
    trainer = SimpleNamespace(label_smoother=None, pad=0, alpha=.1, disable_prompt_loss=disable,
                              compute_logps=lambda **kw: compute_logps(None, **kw))
    inputs = dict(positive_input_ids=ids[:1], negative_input_ids=ids[1:], attention_mask=prompt[:1],
                  positive_attention_mask=full[:1], negative_attention_mask=full[1:])
    compute_loss(trainer, probe, inputs)
    print("disable_prompt_loss",disable,"positive SFT labels",seen[1])
    assert seen[1][0][-2:] == [-100,-100]
