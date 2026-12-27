"""Share geometry in the resident model. Duplicate only changed Vtx batches and their commands."""
import struct

def liveries(data,ptr,displays):
    def variant(addr,paint):
        commands=[]
        changed=False
        for at in range(addr,len(data),8):
            a,b=struct.unpack_from('>II',data,at)
            vertex=None
            if a>>24==1:
                count=(a>>12)&255
                vertex=ptr[at+4]
                original=data[vertex:vertex+16*count]
                rgb=bytearray(original)
                for i in range(12,len(rgb),16):
                    r,g,blue=rgb[i:i+3]
                    if r>2*g and r>2*blue:
                        rgb[i:i+3]=bytes(round(x*r/255) for x in paint)
                if rgb!=original:
                    vertex=len(data)
                    data.extend(rgb)
                    changed=True
            commands.append((a,b,vertex))
            if a>>24==0xdf:break
        if not changed:return addr
        pos=len(data)
        for a,b,vertex in commands:
            if vertex is not None:ptr[len(data)+4]=vertex
            data.extend(struct.pack('>II',a,b))
        return pos
    result=[{}]
    for tint in ((37,135,255),(56,234,132),(238,240,255)):
        alt={j:variant(o,tint) for j,o in displays['Robot'].items() if j in (2,4,5,10,11)}
        alt['Truck']=variant(displays['Truck'][1],tint)
        result.append(alt)
    return result
