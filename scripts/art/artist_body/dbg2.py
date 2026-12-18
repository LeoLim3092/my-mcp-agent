import bpy, json, numpy as np
b=bpy.data.objects["Body"]; kb=b.data.shape_keys.key_blocks
B=np.array([v.co for v in kb["Basis"].data]); r={}
for k in kb: 
    A=np.array([v.co for v in k.data]); r[k.name]=[float(abs(A-B).max()),k.value,k.mute,k.relative_key.name]
G="/workspace/assets/generated/"
def L(p):
    i=bpy.data.images.load(G+p); return np.array(i.pixels[:]).reshape(128,128,4)
d=int((np.abs(L("raw_f_body_base_idle_s_00.png")-L("raw_m_body_base_idle_s_00.png")).max(-1)>0.01).sum())
print("META:"+json.dumps({"keys":r,"use_shape_key":b.data.shape_keys.use_relative,"diffpx":d,"show_only":b.show_only_shape_key,"mods":[m.type for m in b.modifiers]}))
