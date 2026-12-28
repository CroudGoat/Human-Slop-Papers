import sys
unequal = "--unequal" in sys.argv
import torch
import transformers as tf
from transformers import Trainer, TrainingArguments
torch.set_num_threads(1)
print(tf.__version__, torch.__version__)
ids = torch.tensor([[2,3,4,5,6]]*4)
def run(name,seed):
    torch.manual_seed(seed)
    config = getattr(tf,name+"Config")(vocab_size=32,bos_token_id=1,eos_token_id=2,hidden_size=16,intermediate_size=32,
        num_hidden_layers=1,num_attention_heads=2,num_key_value_heads=2,head_dim=8,
        moe_intermediate_size=16,num_local_experts=4,num_experts=4,num_experts_per_tok=2,
        output_router_logits=True,router_aux_loss_coef=.01,attention_dropout=0.,
        use_cache=False)
    model = getattr(tf,name+"ForCausalLM")(config)
    def grad(k,aux):
        model.zero_grad(set_to_none=True)
        args = TrainingArguments(output_dir="scratch",use_cpu=True,report_to="none",
            gradient_accumulation_steps=k,per_device_train_batch_size=4//k,disable_tqdm=True)
        trainer=Trainer(model=model,args=args)
        trainer.current_gradient_accumulation_steps=k
        batches=[dict(input_ids=x,labels=x,attention_mask=torch.ones_like(x),output_router_logits=aux) for x in ids.chunk(k)]
        labels=ids.clone()
        for row in range(4 if unequal else 0):
            labels[row,1:row+1]=-100
        for batch,part in zip(batches, labels.chunk(k), strict=True):
            batch["labels"]=part
        total=trainer._get_num_items_in_batch(batches,torch.device("cpu"))
        assert total==(10 if unequal else 16) and trainer.model_accepts_loss_kwargs
        loss=sum(trainer.training_step(model,b,total).item() for b in batches)
        gate=next(p for n,p in model.named_parameters() if 'gate.weight' in n and p.shape==(4,16))
        return loss,gate.grad.detach().clone()
    l1,g1=grad(1,False)
    l4,g4=grad(4,False)
    a1,h1=grad(1,True)
    a4,h4=grad(4,True)
    print(name,seed,l1,l4,a1-l1,a4-l4,((h4-g4).norm()/(h1-g1).norm()).item(),(g1-g4).abs().max().item(),flush=True)
    torch.testing.assert_close(g1,g4,rtol=1e-4,atol=1e-7)
    torch.testing.assert_close(h4-g4,4*(h1-g1),rtol=1e-4,atol=1e-7)
for name in ["Mixtral","Qwen3Moe","Qwen2Moe","Olmoe"]:
    for seed in (0,1,2):
        run(name,seed)
