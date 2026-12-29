"""Сравнение с общей замороженной зрительной частью на собственных эпизодах."""
from pathlib import Path
import csv
import sys
import av
import numpy as np
import pyarrow.parquet as pq
import torch
from model import BCPolicy
from inference import load_bc_policy, run_episode_bc
from env import PandaPickCubeEnv

ROOT=Path("results")
BASE=Path("../../05_components/03_practice/logs/bc_10k/checkpoints/best.pt")
MODES=["image","both","proprio","identity"]
torch.set_num_threads(1)

@torch.no_grad()
def extract(split):
    file=Path("dataset",split,"features.pt")
    if file.exists():
        return torch.load(file,weights_only=True)
    net=load_bc_policy(BASE,"cpu")
    root=file.parent
    data=pq.read_table(sorted((root/"data").glob("*/*.parquet")))
    assert data["index"].to_pylist()==list(range(len(data)))
    p,a=[torch.tensor(np.stack(data[col].to_pylist()),dtype=torch.float32)
         for col in ("observation.proprio","action")]
    features=[]
    batch=[]
    def flush():
        if batch:
            rgb=torch.from_numpy(np.stack(batch)).permute(0,3,1,2).float()/255
            features.append(net.encoder(rgb))
            batch.clear()
    for video in sorted((root/"videos").glob("*/*/*.mp4")):
        with av.open(str(video)) as source:
            for frame in source.decode(video=0):
                batch.append(frame.to_ndarray(format="rgb24"))
                if len(batch)==128:
                    flush()
    flush()
    x=torch.cat(features)
    assert len(x)==len(a)==len(p)
    print(split,x.shape,p.shape,a.shape,flush=True)
    torch.save((x,p,a),file)
    return x,p,a

def network(mode,p):
    torch.manual_seed(0)
    net=BCPolicy(use_image=mode!="proprio",use_proprio=mode!="image",
                 proprio_encoder_type="identity" if mode=="identity" else "mlp",
                 proprio_mean=p.mean(0),proprio_std=p.std(0,unbiased=False))
    if net.use_image:
        base=load_bc_policy(BASE,"cpu")
        net.encoder.load_state_dict(base.encoder.state_dict())
        net.encoder.requires_grad_(False)
        with torch.no_grad():
            net.decoder[0].weight.zero_()
            net.decoder[0].weight[:,:512].copy_(base.decoder[0].weight)
            net.decoder[0].bias.copy_(base.decoder[0].bias)
            net.decoder[2:].load_state_dict(base.decoder[2:].state_dict())
    return net

def fit(mode,train,val):
    x,p,a=train
    net=network(mode,p)
    opt=torch.optim.Adam([w for w in net.parameters() if w.requires_grad],lr=1e-4)
    gen=torch.Generator().manual_seed(7)
    loss=torch.nn.MSELoss()
    best=float("inf")
    with (ROOT/(mode+".csv")).open("w") as f:
        writer=csv.writer(f)
        writer.writerow(["epoch","train_mse","val_mse"])
        for epoch in range(1,101):
            net.train()
            if net.use_image:
                net.encoder.eval()
            total=0.
            for ids in torch.randperm(len(a),generator=gen).split(256):
                opt.zero_grad(set_to_none=True)
                err=loss(net.fuse(x[ids],p[ids]),a[ids])
                err.backward()
                opt.step()
                total+=err.item()*len(ids)
            net.eval()
            with torch.no_grad():
                mse=loss(net.fuse(*val[:2]),val[2]).item()
            writer.writerow([epoch,total/len(a),mse])
            if mse<best:
                best=mse
                torch.save({"model_state_dict":{k:v for k,v in net.state_dict().items() if not k.startswith("encoder.")},
                            "epoch":epoch,"mse":best},ROOT/(mode+".pt"))
            if epoch%10==0:
                print(mode,epoch,best,flush=True)

class Blind(PandaPickCubeEnv):
    def _get_obs(self):
        return None

def measure(mode):
    ck=torch.load(ROOT/(mode+".pt"),weights_only=True)
    net=network(mode,torch.zeros((2,16)))
    missing,extra=net.load_state_dict(ck["model_state_dict"],strict=False)
    assert not extra and all(key.startswith("encoder.") for key in missing)
    net.eval()
    env=(PandaPickCubeEnv if net.use_image else Blind)()
    try:
        scores=[run_episode_bc(env,net,"cpu",seed) for seed in range(999,1049)]
    finally:
        env.close()
    with (ROOT/(mode+"_rollouts.csv")).open("w") as f:
        w=csv.writer(f)
        w.writerow(["seed","success","steps"])
        w.writerows((i,int(s),t) for i,(s,t) in enumerate(scores,999))
    print(mode,ck["epoch"],ck["mse"],sum(s for s,_ in scores),flush=True)

if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    if "fit" in sys.argv:
        train,val=extract("train_1k"),extract("eval")
        for mode in MODES:
            fit(mode,train,val)
    if "test" in sys.argv:
        for mode in MODES:
            measure(mode)
