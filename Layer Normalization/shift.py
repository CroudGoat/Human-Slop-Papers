import torch,json
torch.set_num_threads(1)
for width in [128,768,4096]:
    for dtype in (torch.bfloat16,torch.float32):
        norm=torch.nn.LayerNorm(width,dtype=dtype)
        results=[]
        for offset in (0.,1.):
            x=torch.full((1,width),offset,dtype=torch.bfloat16)
            x[:,::2]+=1/128
            x.requires_grad_()
            y=norm(x)
            loss=y.sum()
            loss.backward()
            results.append((y.detach(),x.grad))
        assert torch.equal(results[0][0],results[1][0])
        print(width,dtype,[g[0,:2].tolist() for y,g in results])
