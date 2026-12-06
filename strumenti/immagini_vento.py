"""Immagini del vento di Phoenician: forza sul mare e rotazione rispetto al vento di fondo (lisciato su 12 km).

    python immagini_vento.py copdem_AREA.npz uscita.png "titolo" file.grb2[:etichetta[:minuti]] ...

Una riga per file: a sinistra la forza in nodi con le frecce, a destra la rotazione in gradi (+ = gira a destra)
rispetto al vento di fondo, media gaussiana di circa 12 km sui soli punti di mare. Senza minuti si prende
l'ultimo istante. Mare e terra dal rilievo Copernicus (quota > 0 = terra).
"""
import sys, numpy as np, eccodes as ec, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
dem=np.load(sys.argv[1]); q=dem["quota"]; s0=float(dem["sud"]); w0=float(dem["ovest"]); p=float(dem["passo"])
KN=1.94384
def leggi(f):
    out={}
    with open(f,"rb") as fi:
        while True:
            h=ec.codes_grib_new_from_file(fi)
            if h is None: break
            k=(ec.codes_get(h,"shortName"),ec.codes_get(h,"forecastTime"))
            ni,nj=ec.codes_get(h,"Ni"),ec.codes_get(h,"Nj")
            la1,la2=ec.codes_get(h,"latitudeOfFirstGridPointInDegrees"),ec.codes_get(h,"latitudeOfLastGridPointInDegrees")
            lo1,lo2=ec.codes_get(h,"longitudeOfFirstGridPointInDegrees"),ec.codes_get(h,"longitudeOfLastGridPointInDegrees")
            out[k]=ec.codes_get_values(h).reshape(nj,ni); ec.codes_release(h)
    return out,np.linspace(la1,la2,nj),np.linspace(lo1,lo2,ni)
def terra(lats,lons):
    ii=np.clip(((lats-s0)/p).astype(int),0,q.shape[0]-1); jj=np.clip(((lons-w0)/p).astype(int),0,q.shape[1]-1)
    return q[np.ix_(ii,jj)]
def pannelli(voci, titolo, uscita, vmax=30):
    fig,ax=plt.subplots(len(voci),2,figsize=(13,5.2*len(voci)))
    ax=np.atleast_2d(ax)
    for r,(f,eti,t) in enumerate(voci):
        d,lats,lons=leggi(f)
        if t is None: t=max(k[1] for k in d)
        hz=terra(lats,lons); mare=hz<=0
        u,v=d[("10u",t)],d[("10v",t)]; sp=np.hypot(u,v)*KN
        um,vm=u[mare].mean(),v[mare].mean()
        dirm=(np.degrees(np.arctan2(-um,-vm))+360)%360
        # vento di fondo: media mobile gaussiana sui soli punti di mare (circa 12 km), così il giro
        # del vento a grande scala non conta e resta la rotazione dovuta alle isole
        from scipy.ndimage import gaussian_filter
        km=111.2*abs(lats[0]-lats[1]); sig=12.0/km
        w=mare.astype(float); den=gaussian_filter(w,sig)+1e-9
        uf,vf=gaussian_filter(np.where(mare,u,0),sig)/den, gaussian_filter(np.where(mare,v,0),sig)/den
        dev=((np.degrees(np.arctan2(-u,-v))-np.degrees(np.arctan2(-uf,-vf))+180)%360)-180
        a=ax[r,0]
        m=a.pcolormesh(lons,lats,np.where(mare,sp,np.nan),cmap="turbo",vmin=0,vmax=vmax,shading="auto")
        a.contour(lons,lats,hz,levels=[0.5],colors="k",linewidths=0.8)
        st=max(1,len(lons)//28); a.quiver(lons[::st],lats[::st],u[::st,::st],v[::st,::st],scale=400,width=0.002)
        a.set_title(f"{eti}, +{t//60}h{t%60:02d}: forza {np.percentile(sp[mare],5):.0f}-{np.percentile(sp[mare],95):.0f} kn (5-95%), media {sp[mare].mean():.1f}",fontsize=9)
        plt.colorbar(m,ax=a,label="nodi",shrink=0.8)
        b=ax[r,1]
        m2=b.pcolormesh(lons,lats,np.where(mare,dev,np.nan),cmap="RdBu_r",vmin=-45,vmax=45,shading="auto")
        b.contour(lons,lats,hz,levels=[0.5],colors="k",linewidths=0.8)
        b.set_title(f"rotazione rispetto al vento di fondo (12 km): {np.percentile(dev[mare],5):.0f}° / +{np.percentile(dev[mare],95):.0f}° (5-95%)",fontsize=9)
        plt.colorbar(m2,ax=b,label="gradi (+ = gira a destra)",shrink=0.8)
        for x in (a,b): x.set_aspect(1/np.cos(np.radians(38.5)))
        print(eti, t, "kn p5/media/p95", np.round([np.percentile(sp[mare],5), sp[mare].mean(), np.percentile(sp[mare],95)],1),
              "dev p5/p95", np.round([np.percentile(dev[mare],5), np.percentile(dev[mare],95)],0), "dir", round(dirm))
    fig.suptitle(titolo); plt.tight_layout(); plt.savefig(uscita,dpi=95)
if __name__=="__main__":
    voci=[]
    for a in sys.argv[4:]:
        x=a.split(":"); voci.append((x[0], x[1] if len(x)>1 else x[0], int(x[2]) if len(x)>2 else None))
    pannelli(voci, sys.argv[3], sys.argv[2])
