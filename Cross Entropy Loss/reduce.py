import torch, json
torch.set_num_threads(1)
for n in (8192,65519,65520,65536,131072):
    for classes in (2,32):
        for cast in (False, True):
            x=torch.zeros(n,classes,dtype=torch.float16,requires_grad=True)
            loss=torch.nn.functional.cross_entropy(x.float() if cast else x,torch.zeros(n,dtype=torch.long))
            loss.backward()
            print(json.dumps(dict(n=n,classes=classes,cast=cast,loss=str(loss.item()),nonzero=x.grad.count_nonzero().item(),first=x.grad[0,0].item())))
