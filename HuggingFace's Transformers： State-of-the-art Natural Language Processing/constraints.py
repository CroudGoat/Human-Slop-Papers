import torch
import transformers as tf

torch.set_num_threads(1)
print(tf.__version__,torch.__version__)
for family in ("Llama","Qwen2","Mistral"):
    for seed in (0,1,2):
        torch.manual_seed(seed)
        cfg=getattr(tf,family+"Config")(vocab_size=32,hidden_size=16,intermediate_size=32,
            num_hidden_layers=1,num_attention_heads=2,num_key_value_heads=2,head_dim=8,
            pad_token_id=0,eos_token_id=0,bos_token_id=1,use_cache=True)
        model=getattr(tf,family+"ForCausalLM")(cfg).eval()
        def run(batch,extra):
            x=torch.tensor(batch)
            out=model.generate(input_ids=x, attention_mask=x.ne(0).long(),**extra,
                do_sample=True,top_k=0,top_p=.9,max_new_tokens=4,
                sequence_bias={(0,):10.},return_dict_in_generate=True,output_scores=True,output_logits=True)
            return out.sequences[0,x.shape[1]:].tolist(),out.scores[0][0].softmax(-1)[0].item(),out.logits[0][0]
        for name,extra in [("encoder",dict(encoder_no_repeat_ngram_size=1)),
                           ("badwords",dict(bad_words_ids=[[0,2,3,0]])),
                           ("no_repeat",dict(no_repeat_ngram_size=1))]:
            a=run([[2,3]],extra)
            b=run([[0,2,3],[4,5,6]],extra)
            c=run([[0,2,3],[4,5,6]],{})
            torch.testing.assert_close(a[2],b[2],atol=1e-6,rtol=1e-5)
            print(family,seed,name,a[:2],b[:2],c[:2],(a[2]-b[2]).abs().max().item(),flush=True)
            assert a[1]==1. and b[1]==0. and c[1]==1.
