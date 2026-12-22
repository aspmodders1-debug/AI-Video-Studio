"""Check live ComfyUI node contracts and run a real CPU image queue without weights."""
from pathlib import Path
import subprocess as sp
import sys, tempfile
from gpu import pipeline as p

def validate(graph, info):
    for key,node in graph.items():
        name=node['class_type']
        if name not in info:
            raise ValueError(f'Missing ComfyUI node {name}')
        spec=info[name]['input']
        args=node['inputs']
        missing=set(spec.get('required',{}))-args.keys()
        if missing: raise ValueError(f'{name}: missing {missing}')
        fields={**spec.get('required',{}),**spec.get('optional',{})}
        for field,val in args.items():
            desc=fields[field]
            kind=desc[0]
            opts=desc[1] if len(desc)>1 else {}
            if isinstance(val,list):
                src,index=val
                actual=info[graph[src]['class_type']]['output'][index]
                if actual!=kind: raise ValueError(f'{key}.{field}: {actual} vs {kind}')
            elif field not in ('ckpt_name','clip_name','vae_name','unet_name','image'):
                choices=kind if isinstance(kind,list) else opts.get('options')
                if choices is not None and val not in choices: raise ValueError(f'{key}.{field}: invalid {val}')
                if isinstance(val,(int,float)) and not opts.get('min',val)<=val<=opts.get('max',val):
                    raise ValueError(f'{key}.{field}: out of range')

def smoke(home,cpu=True):
    with p.server(home,cpu=cpu) as proc:
        info=p.request('/object_info')
        for vertical in (True,False):
            for image in (None,'test.png'):
                validate(p.graph('sky',1,vertical,image),info)
        print('Four workflow schemas passed')
        with tempfile.TemporaryDirectory(dir=home/'input') as tmp:
            src=Path(tmp)/'source.png'
            sp.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','color=blue:s=64x64','-frames:v','1','-threads','1',str(src)],check=True)
            graph={'1':p.node('LoadImage',image=str(src.relative_to(home/'input'))),
                   '2':p.node('ImageInvert',image=['1',0]),
                   '13':p.node('SaveImage',images=['2',0],filename_prefix='qa')}
            out,=p.generate(home,proc,graph)
            rgb=sp.check_output(['ffmpeg','-loglevel','error','-i',str(out),'-vf','scale=1:1','-pix_fmt','rgb24','-f','rawvideo','-'])
            if not (rgb[0]>240 and rgb[1]>240 and rgb[2]<15): raise ValueError('Unexpected pixels')
            print('Live image queue passed')
if __name__=='__main__': smoke(Path(sys.argv[1]).resolve(),cpu="--gpu" not in sys.argv)
