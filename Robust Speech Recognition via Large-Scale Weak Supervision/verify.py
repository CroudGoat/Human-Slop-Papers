from pathlib import Path
import json
s = Path("model.py.txt").read_text()
exec("\n".join(l for l in s.splitlines() if not l.startswith('from .') and not l.startswith(('    detect_language =', '    transcribe =','    decode ='))))
torch.set_num_threads(1)
torch.manual_seed(0)
model = Whisper(ModelDimensions(4,6,8,2,1,32,12,8,2,1)).eval()
with torch.no_grad():
    model.decoder.positional_embedding.zero_()
    q = torch.zeros((1,5,1))
    v = torch.arange(1.,6.).view(1,5,1)
    mask = model.decoder.mask
    att = MultiHeadAttention(1,1)
    for n in [1,2,3]:
        got = att.qkv_attention(q[:,-n:],q,v,mask)[0].flatten()
        expected = att.qkv_attention(q,q,v,mask)[0][0,-n:].flatten()
        print(json.dumps(dict(n=n,got=got.tolist(),expected=expected.tolist())))
        assert torch.allclose(got,expected)==(n==1)
    xa = torch.randn(1,6,8)
    tokens = torch.tensor([[1,2,3,4,5]])
    reference = model.decoder(tokens,xa)
    for chunks in [(3,1,1),(3,2)]:
        cache,hooks = model.install_kv_cache_hooks()
        try:
            y = torch.cat([model.decoder(x,xa,kv_cache=cache) for x in tokens.split(chunks,dim=1)],dim=1)
        finally:
            for handle in hooks:
                handle.remove()
        print(json.dumps(dict(chunks=chunks,max_error_per_token=(y-reference).abs().amax(-1).tolist())))
        assert torch.allclose(y,reference,atol=1e-5)==(chunks==(3,1,1))
