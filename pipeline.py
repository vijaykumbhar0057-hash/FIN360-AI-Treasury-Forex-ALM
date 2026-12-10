"""FIN360 M4. All INR monetary output is lakh unless explicitly noted. Stdlib only."""
from pathlib import Path
from contextlib import closing
import csv, json, math, statistics as st, sqlite3, html, hashlib
from datetime import date
ROOT=Path(__file__).resolve().parent
LAKH=100000
N=st.NormalDist()

def read_csv(path):
    with path.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def num(x):
    x=float(x)
    if not math.isfinite(x):raise ValueError('Nonfinite input')
    return x

def forward(s,rd,rf,t): return s*math.exp((rd-rf)*t)
def option(s,k,rd,rf,sig,t):
    if min(s,k,sig,t)<=0:raise ValueError('Positive S, K, sigma and tenor required')
    d1=(math.log(s/k)+(rd-rf+sig*sig/2)*t)/(sig*math.sqrt(t));d2=d1-sig*math.sqrt(t)
    a=math.exp(-rf*t);b=math.exp(-rd*t);pdf=math.exp(-d1*d1/2)/math.sqrt(2*math.pi)
    call=s*a*N.cdf(d1)-k*b*N.cdf(d2);put=k*b*N.cdf(-d2)-s*a*N.cdf(-d1)
    return dict(call=call,put=put,delta_call=a*N.cdf(d1),delta_put=a*(N.cdf(d1)-1),gamma=a*pdf/(s*sig*math.sqrt(t)),vega_per_point=s*a*pdf*math.sqrt(t)/100,theta_call_per_day=(-s*a*pdf*sig/(2*math.sqrt(t))+rf*s*a*N.cdf(d1)-rd*k*b*N.cdf(d2))/365,rho_call_per_point=k*t*b*N.cdf(d2)/100)

def tree(s,k,rd,rf,sig,t,n,put=False):
    dt=t/n;u=math.exp(sig*math.sqrt(dt));d=1/u;p=(math.exp((rd-rf)*dt)-d)/(u-d)
    if not 0<=p<=1:raise ValueError('Invalid risk-neutral probability')
    vals=[max(0,(k-s*u**j*d**(n-j)) if put else (s*u**j*d**(n-j)-k)) for j in range(n+1)]
    for i in range(n,0,-1):vals=[math.exp(-rd*dt)*(p*vals[j+1]+(1-p)*vals[j]) for j in range(i)]
    return vals[0]

def bond(face,coupon,y,n):
    if y<=-1 or n<1:raise ValueError('Invalid bond yield or maturity')
    flows=[face*coupon+(face if t==n else 0) for t in range(1,n+1)]
    pv=[cf/(1+y)**t for t,cf in enumerate(flows,1)];price=sum(pv)
    mac=sum(t*x for t,x in enumerate(pv,1))/price;mod=mac/(1+y)
    conv=sum(t*(t+1)*cf/(1+y)**(t+2) for t,cf in enumerate(flows,1))/price
    return dict(price=price,macaulay=mac,modified=mod,convexity=conv,dv01=mod*price*.0001)

def calculate(root=ROOT):
    c=json.loads((root/'data/config.json').read_text()); fx=read_csv(root/'data/fx.csv');repo=read_csv(root/'data/repo.csv'); checks=[];tables={}
    def check(name,ok,detail=''):
        checks.append(dict(check=name,status='PASS' if ok else 'FAIL',detail=str(detail)))
        if not ok:raise ValueError(name+': '+str(detail))
    def close(a,b,tol=1e-8):return math.isclose(a,b,rel_tol=tol,abs_tol=tol)
    for k,v in c.items():num(v)
    check('valid assumptions',all(c[k]>0 for k in ['tenor','fx_vol','strike','option_steps','futures_lot_usd','bond_face_lakh','bond_years','swap_years']) and 0<=c['hedge_ratio']<=1 and c['payment_usd']>c['receipt_usd']>=0 and c['credit_limit_lakh']>=0 and c['margin_rate']>=0 and c['bond_yield']>-.9 and c['alm_discount_rate']>-.9)
    dates=[date.fromisoformat(x['month']) for x in fx];idx=[d.year*12+d.month for d in dates];rates=[num(x['inr_per_usd']) for x in fx]
    check('monthly coverage',len(fx)==42 and dates[0]==date(2023,1,1) and dates[-1]==date(2026,6,1) and all(d.day==1 for d in dates) and all(b-a==1 for a,b in zip(idx,idx[1:])))
    check('positive FX',all(x>0 for x in rates));check('source register',all(x['source_url']=='https://fred.stlouisfed.org/data/EXINUS' for x in fx));check('repo date order',len(repo)==4 and all(a['decision_date']<b['decision_date'] for a,b in zip(repo,repo[1:])))
    check('repo values',all(0<num(r['repo_rate'])<1 and 'rbi.org.in' in r['source_url'] for r in repo))
    logs=[math.log(b/a) for a,b in zip(rates,rates[1:])];s=rates[-1];rd=c['domestic_rate'];rf=c['foreign_rate'];t=c['tenor'];sig=c['fx_vol'];k=c['strike'];q=c['payment_usd']-c['receipt_usd'];h=c['hedge_ratio'];fwd=forward(s,rd,rf,t)
    tables['market']=[dict(month=r['month'],inr_per_usd=v,log_return=logs[i-1] if i else None,source_url=r['source_url']) for i,(r,v) in enumerate(zip(fx,rates))];tables['repo']=[dict(decision_date=r['decision_date'],repo_rate=num(r['repo_rate']),source_url=r['source_url']) for r in repo]
    tables['cash']=[];cash=c['opening_cash_lakh'];debt=0
    for row in read_csv(root/'data/cash.csv'):
        rec=num(row['receipts_lakh']);pay=num(row['payments_lakh']);interest=debt*c['cash_loan_rate']/12;before=cash+rec-pay-interest;draw=min(max(c['minimum_cash_lakh']-before,0),c['credit_limit_lakh']-debt);repay=min(max(before-c['minimum_cash_lakh'],0),debt);end=before+draw-repay;enddebt=debt+draw-repay
        tables['cash'].append(dict(month=int(row['month']),opening=cash,receipts=rec,payments=pay,interest=interest,draw=draw,repay=repay,closing=end,debt=enddebt,shortfall=max(c['minimum_cash_lakh']-end,0)))
        check('cash bridge '+row['month'],close(end,cash+rec-pay-interest+draw-repay) and -1e-8<=enddebt<=c['credit_limit_lakh']+1e-8);cash,debt=end,enddebt
    tables['exposure']=[dict(item='USD receipts',usd=c['receipt_usd'],inr_lakh=c['receipt_usd']*s/LAKH),dict(item='USD payments',usd=-c['payment_usd'],inr_lakh=-c['payment_usd']*s/LAKH),dict(item='Net USD position',usd=-q,inr_lakh=-q*s/LAKH)]
    check('exposure net',close(sum(x['usd'] for x in tables['exposure'][:2]),-q))
    o=option(s,k,rd,rf,sig,t);n=int(c['option_steps']);bc=tree(s,k,rd,rf,sig,t,n);bp=tree(s,k,rd,rf,sig,t,n,True)
    check('put call parity',close(o['call']-o['put'],s*math.exp(-rf*t)-k*math.exp(-rd*t)))
    check('tree parity',close(bc-bp,o['call']-o['put']));check('tree convergence',abs(bc-o['call'])<.08)
    eps=.001;delta=(option(s+eps,k,rd,rf,sig,t)['call']-option(s-eps,k,rd,rf,sig,t)['call'])/(2*eps)
    check('delta finite difference',close(delta,o['delta_call'],1e-6));check('gamma positive',o['gamma']>0)
    tables['options']=[dict(model='GK European FX',**o,binomial_call=bc,binomial_put=bp,steps=n)]
    tables['hedges']=[]
    for shock in [-.10,-.05,0,.05,.10]:
        terminal=s*(1+shock);un=q*terminal/LAKH;locked=q*(h*fwd+(1-h)*terminal)/LAKH;opt=q*(terminal-h*max(terminal-k,0)+h*o['call']*math.exp(rd*t))/LAKH
        tables['hedges'].append(dict(shock=shock,terminal_spot=terminal,unhedged_cost=un,forward_cost=locked,option_cost=opt,forward_saving=un-locked,option_saving=un-opt))
        check('hedge reconciliation '+str(shock),close(un-locked,q*h*(terminal-fwd)/LAKH))
    lots=math.floor(q*h/c['futures_lot_usd']);position=lots*c['futures_lot_usd'];previous=fwd;cum=0
    tables['futures']=[]
    # Illustrative futures path, final basis zero by construction, not exchange observations.
    for i,price in enumerate([fwd*.99,fwd*1.02,fwd*1.04,s*1.05],1):
        pnl=position*(price-previous)/LAKH;cum+=pnl;tables['futures'].append(dict(step=i,contracts=lots,price=price,mtm_lakh=pnl,cumulative_mtm=cum,initial_margin_lakh=position*fwd*c['margin_rate']/LAKH));previous=price
    check('futures telescope',close(cum,position*(previous-fwd)/LAKH))
    # Pay fixed, receive floating, flat assumed curve, annual end-period payments.
    notional=c['swap_notional_lakh'];fixed=c['swap_fixed'];swapyears=int(c['swap_years']);tables['swaps']=[]
    for y in range(1,swapyears+1):
        disc=math.exp(-rd*y);fl=math.expm1(rd);net=notional*(fl-fixed);tables['swaps'].append(dict(year=y,float_rate=fl,fixed_rate=fixed,net_cash_lakh=net,pv_lakh=net*disc))
    # Cross currency: receive USD coupon/principal, pay INR, valuation with respective flat curves.
    usd=c['ccs_usd'];inr=usd*s;tables['ccs']=[]
    for y in range(1,swapyears+1):
        u=usd*c['ccs_usd_coupon']+(usd if y==swapyears else 0);i=inr*c['ccs_inr_coupon']+(inr if y==swapyears else 0)
        tables['ccs'].append(dict(year=y,usd_receive=u,inr_pay=i,pv_net_lakh=(s*u*math.exp(-rf*y)-i*math.exp(-rd*y))/LAKH))
    check('CCS notionals match at inception',close(inr,s*usd));check('swap PV finite',math.isfinite(sum(r['pv_lakh'] for r in tables['swaps'])))
    b=bond(c['bond_face_lakh'],c['bond_coupon'],c['bond_yield'],int(c['bond_years']));tables['bond']=[dict(**b)]
    dy=.0001;up=bond(c['bond_face_lakh'],c['bond_coupon'],c['bond_yield']+dy,int(c['bond_years']))['price'];down=bond(c['bond_face_lakh'],c['bond_coupon'],c['bond_yield']-dy,int(c['bond_years']))['price']
    check('bond inverse yield',up<b['price']<down);check('DV01 finite difference',close((down-up)/2,b['dv01'],1e-5))
    tables['bond_flows']=[dict(year=y,cash_lakh=c['bond_face_lakh']*(c['bond_coupon']+(1 if y==int(c['bond_years']) else 0)),pv_lakh=c['bond_face_lakh']*(c['bond_coupon']+(1 if y==int(c['bond_years']) else 0))/(1+c['bond_yield'])**y) for y in range(1,int(c['bond_years'])+1)]
    check('bond price sum',close(sum(x['pv_lakh'] for x in tables['bond_flows']),b['price']))
    tables['alm']=[];cumgap=0;ar=c['alm_discount_rate'];dr=c['stress_rate_bp']/10000
    for r in read_csv(root/'data/alm.csv'):
        m,a,l,rsa,rsl,reprice=[num(r[x]) for x in ['midpoint_years','asset_cash_lakh','liability_cash_lakh','rsa_lakh','rsl_lakh','repricing_year']];gap=a-l;cumgap+=gap;rg=rsa-rsl
        tables['alm'].append(dict(bucket=r['bucket'],midpoint_years=m,asset_cash=a,liability_cash=l,liquidity_gap=gap,cumulative_gap=cumgap,rsa=rsa,rsl=rsl,repricing_year=reprice,repricing_gap=rg,nii_shock_lakh=rg*dr*max(1-reprice,0),eve_base_lakh=gap/(1+ar)**m,eve_shock_lakh=gap/(1+ar+dr)**m))
        check('ALM bucket '+r['bucket'],min(a,l,rsa,rsl,m,reprice)>=0 and close(gap,a-l))
    check('ALM cumulative gap',close(cumgap,sum(x['asset_cash']-x['liability_cash'] for x in tables['alm'])))
    tables['stress']=[]
    for shock,bp_shock in [(-.10,-100),(-.05,0),(0,0),(.05,100),(.10,200)]:
        ns=s*(1+shock);yd=bp_shock/10000;price=bond(c['bond_face_lakh'],c['bond_coupon'],c['bond_yield']+yd,int(c['bond_years']))['price'];eve=sum(x['liquidity_gap']/(1+ar+yd)**x['midpoint_years']-x['eve_base_lakh'] for x in tables['alm']);nii=sum(x['repricing_gap']*yd*max(1-x['repricing_year'],0) for x in tables['alm'])
        tables['stress'].append(dict(scenario=f'FX {shock:+.0%} / rates {bp_shock:+}bp',fx_shock=shock,rate_bp=bp_shock,unhedged_fx_pnl=-q*(ns-s)/LAKH,residual_fx_pnl=-q*(1-h)*(ns-s)/LAKH,bond_pnl=price-b['price'],alm_eve_change=eve,alm_nii_change=nii))
    check('zero stress',all(close(tables['stress'][2][k],0) for k in ['unhedged_fx_pnl','residual_fx_pnl','bond_pnl','alm_eve_change','alm_nii_change']))
    losses=[q*(1-h)*(b-a)/LAKH for a,b in zip(rates,rates[1:])];# historical changes scaled to constant residual USD; positive loss
    losses=sorted(losses);ix=.95*(len(losses)-1);lo=int(ix);var=losses[lo]+(ix-lo)*(losses[min(lo+1,len(losses)-1)]-losses[lo]);mass=.05*len(losses);whole=int(mass);es=(sum(losses[-whole:])+(mass-whole)*losses[-whole-1])/mass if whole else losses[-1]
    check('tail loss ordering',es>=var-1e-9)
    metrics=dict(spot_proxy=s,fx_months=len(rates),fx_log_vol_annual=st.stdev(logs)*math.sqrt(12),net_payable_usd=q,forward_rate=fwd,hedged_usd=q*h,call_premium_inr=o['call'],bond_price_lakh=b['price'],bond_dv01_lakh=b['dv01'],peak_cash_debt=max(r['debt'] for r in tables['cash']),max_cash_shortfall=max(r['shortfall'] for r in tables['cash']),swap_pv_lakh=sum(r['pv_lakh'] for r in tables['swaps']),ccs_pv_lakh=sum(r['pv_net_lakh'] for r in tables['ccs']),alm_nii_100bp=sum(r['nii_shock_lakh'] for r in tables['alm']),alm_eve_change=sum(r['eve_shock_lakh']-r['eve_base_lakh'] for r in tables['alm']),fx_var_lakh=var,fx_es_lakh=es)
    tables['summary']=[dict(metric=k,value=v) for k,v in metrics.items()];tables['validation']=checks;tables['assumptions']=[dict(parameter=k,value=v,classification='ILLUSTRATIVE') for k,v in c.items()]
    return tables

def run(root=ROOT):
    tables=calculate(root);out=root/'output';out.mkdir(exist_ok=True)
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    db=out/'fin360_m4.sqlite'
    with closing(sqlite3.connect(db)) as conn,conn:
        for name,rows in tables.items():
            keys=list(rows[0]);types=['REAL' if all(r[k] is None or isinstance(r[k],(int,float)) for r in rows) else 'TEXT' for k in keys]
            conn.execute(f'DROP TABLE IF EXISTS "{name}"');conn.execute(f'CREATE TABLE "{name}" ('+','.join(f'"{k}" {t}' for k,t in zip(keys,types))+')');conn.executemany(f'INSERT INTO "{name}" VALUES ('+','.join('?' for k in keys)+')',[tuple(r[k] for k in keys) for r in rows])
    render_dashboard(tables,out/'dashboard.html');(out/'manifest.json').write_text(json.dumps(dict(tables={k:len(v) for k,v in tables.items()},checks=len(tables['validation']),input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'data').glob('*'))}),indent=2));print(f'PASS: {len(tables["validation"])} checks | {len(tables)} tables');return tables

def render_dashboard(tables,path):
    def fmt(v):return '' if v is None else f'{v:,.6g}' if isinstance(v,(int,float)) else html.escape(str(v))
    titles={'market':'Historical USD/INR monthly averages','repo':'RBI policy decisions','cash':'12-month cash forecast (INR lakh)','exposure':'Signed FX exposure','hedges':'Forward and option cost scenarios (INR lakh)','futures':'Illustrative long futures MTM (INR lakh)','options':'European FX option prices and Greeks (INR per USD)','swaps':'Pay fixed INR swap (INR lakh)','ccs':'Cross currency swap (separate case)','bond':'Bond valuation (INR lakh)','bond_flows':'Bond cash flows','alm':'ALM cash and repricing gaps (INR lakh)','stress':'Separate stress exposures (do not sum)','validation':'Validation','assumptions':'Illustrative assumptions','summary':'Key outputs (units in metric names)'}
    sections=[]
    for name,rows in tables.items():
        keys=list(rows[0]);sections.append(f'<section id="{name}"><h2>{titles.get(name,name)}</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+fmt(r[k])+'</td>' for k in keys)+'</tr>' for r in rows)+'</tbody></table></div></section>')
    def chart(rows,x,ys):
        series=[[float(r[y]) for r in rows] for y in ys];low=min(0,min(map(min,series)));high=max(0,max(map(max,series)));span=high-low or 1
        lines=''.join(f'<polyline fill="none" stroke="{color}" stroke-width="3" points="'+ ' '.join(f'{40+i*720/max(1,len(rows)-1):.1f},{20+(high-v)*180/span:.1f}' for i,v in enumerate(vals))+'"/>' for vals,color in zip(series,['#2dd4bf','#60a5fa','#fbbf24']));return f'<svg viewBox="0 0 800 235" role="img"><text x="4" y="20" fill="white">{high:.1f}</text><text x="4" y="200" fill="white">{low:.1f}</text>{lines}<text x="40" y="225" fill="white">{fmt(rows[0][x])}</text><text x="650" y="225" fill="white">{fmt(rows[-1][x])}</text></svg><p>'+ ' | '.join(ys)+'</p>'
    path.write_text('<!doctype html><meta charset="utf-8"><title>FIN360 M4 Treasury</title><style>body{background:#0b1525;color:#e8f1fa;font:15px Segoe UI,Arial;margin:32px}h1{color:#2dd4bf}section{background:#162438;padding:20px;margin:16px 0;border-radius:10px}.scroll{overflow:auto;max-height:420px}table{border-collapse:collapse;width:100%}td,th{padding:8px;text-align:left;border-bottom:1px solid #30435b}th{position:sticky;top:0;background:#22334a}a{color:#7dd3fc;margin:8px}svg{width:100%;max-width:900px}</style><h1>FIN360 AI | Treasury & ALM</h1><p>Historical observations through June 2026; separate illustrative scenarios. Not live quotes, trading advice or regulatory reporting.</p><nav>'+''.join(f'<a href="#{n}">{n}</a>' for n in tables)+'</nav><section><h2>Historical USD/INR monthly averages</h2>'+chart(tables['market'],'month',['inr_per_usd'])+'</section><section><h2>Cash forecast | lakh</h2>'+chart(tables['cash'],'month',['closing','debt'])+'</section>'+''.join(sections),encoding='utf-8')
if __name__=='__main__':run()
