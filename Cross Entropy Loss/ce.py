import torch
from torch.nn.functional import cross_entropy
print(torch.__version__)
for dtype in [torch.float64,torch.float32,torch.bfloat16,torch.float16]:
    for margin in [6,10,17,18]:
        for shift in [0,1,2]:
            t=torch.tensor(0.,dtype=dtype,requires_grad=True)
            z=torch.stack([margin+(2-shift)*t,(1-shift)*t])
            loss=cross_entropy(z[None],torch.tensor([0]))
            loss.backward()
            print(dtype,margin,shift,loss.item(),t.grad.item())
