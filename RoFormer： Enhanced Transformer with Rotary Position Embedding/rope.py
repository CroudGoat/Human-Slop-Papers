import tempfile, torch, transformers
from transformers import LlamaConfig, LlamaForCausalLM
torch.set_num_threads(1)
print(transformers.__version__,torch.__version__)
for seed in range(3):
    torch.manual_seed(seed)
    cfg=LlamaConfig(hidden_size=256,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=2,intermediate_size=512,vocab_size=256,max_position_embeddings=8192,attn_implementation='eager')
    a=LlamaForCausalLM(cfg).eval().bfloat16()
    with tempfile.TemporaryDirectory() as d:
        a.save_pretrained(d)
        b=LlamaForCausalLM.from_pretrained(d,dtype=torch.bfloat16,attn_implementation='eager').eval()
    assert all(torch.equal(t,b.state_dict()[k]) for k,t in a.state_dict().items())
    ids=torch.arange(32)[None]
    pos=torch.arange(1024)[None]
    @torch.no_grad()
    def run(m,p):
        return m(p%256,position_ids=p,use_cache=False).logits.float()
    f,g=a.model.rotary_emb.inv_freq,b.model.rotary_emb.inv_freq
    print(seed,f.dtype,g.dtype,(f!=g).sum().item())
    for p in (ids,pos):
        b.model.rotary_emb.inv_freq=g.clone().float()
        x,y=run(a,p),run(b,p)
        print('gap',p[0,-1].item(),(x-y).abs().max().item(),(x.argmax(-1)!=y.argmax(-1)).sum().item())
        b.model.rotary_emb.inv_freq=f.clone().float()
        print('restored',torch.equal(x,run(b,p)))
