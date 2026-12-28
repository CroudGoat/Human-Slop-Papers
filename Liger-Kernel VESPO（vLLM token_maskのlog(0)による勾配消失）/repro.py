"""Minimal repro for Liger-Kernel VESPO + vLLM token_mask collapse (b8acbbef, #1783)."""
import math, torch

def gamma_weights(adv, log_ratio, mask, is_ratio, apply_mask_to_is, k_pos=2.0, lam_pos=3.0, k_neg=3.0, lam_neg=2.0):
    lower = math.log(1e-8)
    seq = (torch.clamp(log_ratio, -20.0, 20.0) * mask).sum(-1, keepdim=True)
    if apply_mask_to_is:
        log_is = torch.clamp(torch.log(torch.where(mask.bool(), is_ratio, torch.ones_like(is_ratio))), lower, 20.0)
        seq = seq + (log_is * mask).sum(-1, keepdim=True)
    else:
        # Mirrors Liger-Kernel chunked_loss/grpo_loss.py:42-44 (unmasked log_is_ratio)
        log_is = torch.clamp(torch.log(is_ratio), lower, 20.0)
        seq = seq + log_is.sum(-1, keepdim=True)
    log_w = torch.clamp(seq, lower, 20.0)
    w = torch.exp(log_w)
    nonneg = adv.unsqueeze(-1) >= 0
    k = torch.where(nonneg, k_pos, k_neg)
    lam = torch.where(nonneg, lam_pos, lam_neg).clamp(min=1e-4)
    return torch.exp(lam + k * log_w - lam * w).nan_to_num(nan=0.0, posinf=0.0, neginf=0.0)

torch.manual_seed(0)
B, T = 2, 4
per = torch.randn(B, T) * -0.5 - 1.0
old = per + 0.1 * torch.randn(B, T)
log_ratio = per - old
adv = torch.tensor([1.0, -1.0])
mask = torch.ones(B, T)
vllm = torch.tensor([[1.2, 0.0, 0.8, 1.0], [0.9, 1.1, 0.0, 1.0]])
vespo_mask = mask * (vllm > 0)

phi_ref = gamma_weights(adv, log_ratio, vespo_mask, vllm, apply_mask_to_is=True)
phi_bug = gamma_weights(adv, log_ratio, mask, vllm, apply_mask_to_is=False)
loss_ref = (-phi_ref * adv.unsqueeze(1) * per * vespo_mask).sum() / mask.sum()
loss_bug = (-phi_bug * adv.unsqueeze(1) * per * mask).sum() / mask.sum()

print(f"phi_seq ref (masked zeros):   {phi_ref.squeeze(-1).tolist()}")
print(f"phi_seq liger (unmasked log): {phi_bug.squeeze(-1).tolist()}")
print(f"total loss: liger={loss_bug.item():.8f}  ref={loss_ref.item():.8f}")
assert phi_ref.min().item() > 0.9 and phi_bug.max().item() < 1e-10
assert loss_bug.item() < 1e-8 and loss_ref.item() > 0.05
