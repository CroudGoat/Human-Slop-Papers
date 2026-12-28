import torch,json
torch.set_num_threads(1)
for width in [128,768,4096]:
    for mode in ['bf16','fp32','fp64','upcast','mixed']:
        dtype={'fp32':torch.float32,'fp64':torch.float64}.get(mode,torch.bfloat16)
        x=torch.ones((1,width),dtype=dtype)
        x[:,::2]+=1/128
        x.requires_grad_()
        norm=torch.nn.LayerNorm(width,dtype=torch.float32 if mode in ['upcast','mixed'] else dtype)
        z=x.float() if mode=='upcast' else x
        y=norm(z)
        g=torch.autograd.grad(y.sum(),x)[0]
        _,mu,inv=torch.native_layer_norm(z,[width],norm.weight,norm.bias,1e-5)
        print(json.dumps(dict(width=width,mode=mode,sum=y.sum().item(),mean=mu.item(),inv=inv.item(),gradient=g[0,:2].tolist(),norm=g.float().norm().item())))
