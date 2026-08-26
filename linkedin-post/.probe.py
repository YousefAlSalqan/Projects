import zlib, struct, sys
def rows_of(path):
    d=open(path,'rb').read(); pos=8; idat=b''
    while pos < len(d):
        ln=struct.unpack('>I', d[pos:pos+4])[0]; typ=d[pos+4:pos+8]
        data=d[pos+8:pos+8+ln]
        if typ==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB', data[:10])
        elif typ==b'IDAT': idat+=data
        pos+=12+ln
    raw=zlib.decompress(idat); nch={0:1,2:3,4:2,6:4}[ct]; stride=w*nch
    prev=bytearray(stride); out=[]; p=0
    for y in range(h):
        f=raw[p]; p+=1; line=bytearray(raw[p:p+stride]); p+=stride
        if f==1:
            for i in range(nch,stride): line[i]=(line[i]+line[i-nch])&255
        elif f==2:
            for i in range(stride): line[i]=(line[i]+prev[i])&255
        elif f==3:
            for i in range(stride):
                a=line[i-nch] if i>=nch else 0
                line[i]=(line[i]+((a+prev[i])>>1))&255
        elif f==4:
            for i in range(stride):
                a=line[i-nch] if i>=nch else 0; b=prev[i]; c=prev[i-nch] if i>=nch else 0
                pa,pb,pc=abs(b-c),abs(a-c),abs(a+b-2*c)
                pr=a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                line[i]=(line[i]+pr)&255
        out.append(bytes(line)); prev=line
    return w,h,nch,out
w,h,nch,rows=rows_of(sys.argv[1])
scale=int(sys.argv[2]) if len(sys.argv)>2 else 2
bg=rows[6][(w//2)*nch:(w//2)*nch+3]
ink=[]
for y in range(h):
    r=rows[y]
    if any(sum(abs(r[x*nch+k]-bg[k]) for k in range(3))>26 for x in range(40,w-40,3)): ink.append(y)
print('canvas',w,h,'bg',tuple(bg))
print('first ink css y', ink[0]//scale, ' last ink css y', ink[-1]//scale, ' of', h//scale)
# report gaps > 30 css px
gaps=[]; prev=ink[0]
for y in ink[1:]:
    if y-prev > 30*scale: gaps.append((prev//scale, y//scale, (y-prev)//scale))
    prev=y
print('vertical gaps >30px:', gaps)
