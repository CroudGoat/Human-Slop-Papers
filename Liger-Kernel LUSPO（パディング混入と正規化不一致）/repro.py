"""Minimal repro for Liger-Kernel LUSPO padding leak (b8acbbef, #1710)."""
import torch

def run_case(per, mask, adv, ref, old, beta, isl):
    log_ratio = per - old
    if isl == "token":
        liw = log_ratio
    else:
        liw = (log_ratio * mask).sum(-1, keepdim=True) / mask.sum(-1, keepdim=True).clamp(min=1.0)
    coef1 = torch.exp(liw)
    coef2 = torch.clamp(coef1, 1.0 - 0.2, 1.0 + 0.3)
    ptl = -torch.min(coef1 * adv.unsqueeze(1), coef2 * adv.unsqueeze(1))
    if beta != 0.0:
        ptl = ptl + beta * (torch.exp(ref - per) - (ref - per) - 1.0)
    # Mirrors Liger-Kernel chunked_loss/grpo_loss.py:246-249 (missing * attention_mask)
    liger = (ptl * mask.sum(1, keepdim=True)).sum() / (mask.shape[0] * ptl.shape[1])
    # TRL reference: (per_token_loss * mask).sum(-1).mean()
    trl = (ptl * mask).sum(-1).mean()
    return liger.item(), trl.item()

torch.manual_seed(0)
B, T = 4, 6
per = torch.randn(B, T) * -0.5 - 1.0
old = per + 0.2 * torch.randn(B, T)
mask = torch.tensor([[1,1,1,1,0,0],[1,1,1,1,1,0],[1,1,1,0,0,0],[1,1,0,0,0,0]], dtype=torch.float32)
ref = per + mask
adv = torch.randn(B)

for isl in ("sequence", "token"):
    for beta in (0.0, 0.04):
        l, t = run_case(per, mask, adv, ref, old, beta, isl)
        print(f"isl={isl:8s} beta={beta}: liger={l:.6f} trl={t:.6f} diff={l - t:+.6f}")
        assert abs(l - t) < 1e-6 if (isl, beta) == ("sequence", 0.0) else l - t < -0.01
