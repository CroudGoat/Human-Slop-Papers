import torch, json, transformers
from transformers import T5ForConditionalGeneration
torch.set_num_threads(2)
with torch.inference_mode():
    for backend in ['eager','sdpa']:
        m=T5ForConditionalGeneration.from_pretrained('.',local_files_only=True,attn_implementation=backend).eval()
        for mask in [[0,0,0],[1,0,0]]:
            def score(ids):
                result=m(input_ids=torch.tensor([ids]),attention_mask=torch.tensor([mask]),decoder_input_ids=torch.tensor([[0]]),use_cache=False,output_attentions=backend=='eager')
                cross=result.cross_attentions[0][0,0,0].tolist() if backend=='eager' else None
                return result.logits[0,0],cross
            a,cross=score([1,2,3])
            b,_=score([1,9,12])
            print(json.dumps(dict(torch=torch.__version__,transformers=transformers.__version__,backend=backend,mask=mask,max_difference=(a-b).abs().max().item(),a_top=a.argmax().item(),b_top=b.argmax().item(),first_head=cross)))
