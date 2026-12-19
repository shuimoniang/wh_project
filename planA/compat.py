import torch,numpy as np
from deepmd.pt.infer.deep_eval import get_model, ModelWrapper
torch.serialization.add_safe_globals([(np._core.multiarray.scalar,"numpy.core.multiarray.scalar"),np.dtype,type(np.dtype("float64")),type(np.dtype("int64"))])
s=torch.load('SSE-VASP-dpa2.pt',map_location='cpu',weights_only=True)['model']
p=s['_extra_state']['model_params']
r=p['descriptor']['repformer']
for flag in ('use_sqrt_nnei','g1_out_conv','g1_out_mlp'):
 assert flag not in r
 r[flag]=False
m=ModelWrapper(get_model(p))
defaults=m.state_dict()
missing=defaults.keys()-s.keys()
print(missing)
assert all(k.endswith(('min_nbor_dist','type_embd_data')) or '.compress_' in k for k in missing)
assert not missing.intersection(dict(m.named_parameters())) or all(defaults[k].numel()==0 for k in missing.intersection(dict(m.named_parameters())))
for k in missing:s[k]=defaults[k]
m.load_state_dict(s,strict=True)
torch.save({'model':s},'compatible.pt')
