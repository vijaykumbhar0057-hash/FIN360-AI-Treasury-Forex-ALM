"""Generate a native PBIP using the same PBIR / model.bim structure as Module 3.
Native rendering and DAX refresh must be checked in Power BI Desktop on Windows.
"""
from pathlib import Path, PureWindowsPath
import json,uuid,copy,math,sys
import pipeline
ROOT=Path(__file__).resolve().parent
NAME='FIN360_Module4_Treasury'
def build(root=ROOT,target=None,windows_root=None):
    root=Path(root);target=Path(target or root/'powerbi/native_project');templates=root/'powerbi/templates';tables=pipeline.calculate(root)
    def load(n):return json.loads((templates/n).read_text(encoding='utf-8'))
    def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
    def uid(key):return uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m4/'+key).hex[:20]
    def tag(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m4/'+key))
    def fmt(k):
        return '0.00%' if k in {'log_return','repo_rate','shock','fx_shock','float_rate','fixed_rate'} else '0.0000' if k in {'inr_per_usd','terminal_spot','price','call','put','delta_call','delta_put','gamma','vega_per_point','theta_call_per_day','rho_call_per_point','binomial_call','binomial_put'} else '#,##0.00;(#,##0.00);-'
    model=load('model.json');model['name']=NAME;model['model']['tables']=[];byname={}
    for name,rows in tables.items():
        keys=list(rows[0]);cols=[];mtypes=[];quoted=[];numeric=[]
        for k in keys:
            values=[r[k] for r in rows if r[k] is not None];numeric_col=all(isinstance(v,(int,float)) for v in values)
            dtype='double' if numeric_col else 'string';typ='type number' if numeric_col else 'type text'
            if k in {'month','decision_date'} and not numeric_col:dtype='dateTime';typ='type date'
            cc=dict(name=k,dataType=dtype,sourceColumn=k,summarizeBy='none',lineageTag=tag(name+'/'+k))
            if dtype=='double':cc['formatString']=fmt(k)
            if dtype=='dateTime':cc['formatString']='yyyy-MM-dd'
            cols.append(cc);mtypes.append('{"'+k+'", '+typ+'}');quoted.append('"'+k+'"');
            if dtype!='string':numeric.append('"'+k+'"')
        path=str(PureWindowsPath(windows_root)/'output'/(name+'.csv')) if windows_root else str((root/'output'/(name+'.csv')).resolve())
        path=path.replace('"','""')
        expr=['let',f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {'+', '.join(numeric)+'}),','    Typed = Table.TransformColumnTypes(Nulls, {'+', '.join(mtypes)+'}, "en-US"),','    Selected = Table.SelectColumns(Typed, {'+', '.join(quoted)+'})','in','    Selected']
        td=dict(name=name,lineageTag=tag(name),columns=cols,measures=[],partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]);model['model']['tables'].append(td);byname[name]=td
    def measure(t,n,e,fs):
        # FIN360 M4 measure name guard
        if n.casefold() in {c['name'].casefold() for c in byname[t]['columns']}:
            raise ValueError(f'Measure/column name collision: {t}.{n}')
        for other in byname.values():
            for existing in other['measures']:
                if existing['name'].casefold()==n.casefold() and (other is not byname[t] or existing['name']!=n):
                    raise ValueError(f'Duplicate measure name: {n}')
        if n not in [m['name'] for m in byname[t]['measures']]:byname[t]['measures'].append(dict(name=n,expression=e,formatString=fs,lineageTag=tag(t+'/'+n)))
        return (t,n,'Measure')
    def metric(k,title,fs='#,##0.00'):
        return measure('summary',title,f'CALCULATE(MAX(\'summary\'[value]), \'summary\'[metric] = "{k}")',fs)
    def m(t,k,title=None):return measure(t,title or k.replace('_',' ').title(),f'SELECTEDVALUE(\'{t}\'[{k}])',fmt(k))
    def field(t,k):return (t,k,'Column')
    def project(q):
        t,k,kind=q;return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)},queryRef=t+'.'+k,nativeQueryRef=k)
    rep=target/(NAME+'.Report');sem=target/(NAME+'.SemanticModel');pages=rep/'definition/pages';order=[];vis_count=0
    def page(num,title,cards,graphs,tab):
        nonlocal vis_count
        pid=uid('page'+str(num));order.append(pid);d=load('page.json');d.update(name=pid,displayName=f'{num:02} | {title}');write(pages/pid/'page.json',d)
        def add(kind,title,state,x,y,w,h,sort=None):
            nonlocal vis_count
            vis_count+=1;vid=uid('visual'+str(vis_count));v=load(kind+'.json');v['name']=vid;v['position']=dict(x=x,y=y,z=vis_count*1000,width=w,height=h,tabOrder=vis_count*1000);query={'queryState':{role:{'projections':[project(q) for q in fields]} for role,fields in state.items()}}
            if sort:query['sortDefinition']={'sort':[{'field':project(sort)['field'],'direction':'Ascending'}]}
            v['visual']['query']=query;v['visual']['visualContainerObjects']['title'][0]['properties']['text']['expr']['Literal']['Value']="'"+title.replace("'","''")+"'";write(pages/pid/'visuals'/vid/'visual.json',v)
        for i,(title,q) in enumerate(cards):
            w=1240/len(cards);add('card',title,{'Values':[q]},20+i*w,12,w-8,100)
        top=125 if cards else 12
        for i,(kind,title,category,ys) in enumerate(graphs):
            w=1240/len(graphs);add(kind,title,{'Category':[category],'Y':ys},20+i*w,top,w-12,325,category)
        start=top+340 if graphs else top
        for i,(title,t,keys) in enumerate(tab):
            w=1240/len(tab);add('tableEx',title,{'Values':[field(t,k) for k in keys]},20+i*w,start,w-12,700-start)
    chk=measure('validation','Checks',"COUNTROWS('validation')",'0');passed=measure('validation','Passed checks','CALCULATE(COUNTROWS(\'validation\'), \'validation\'[status] = "PASS")','0');failed=measure('validation','Failed checks','[Checks] - [Passed checks]','0')
    page(1,'Market data & governance',[('FX historical months',metric('fx_months','FX historical months','0')),('June 2026 monthly average',metric('spot_proxy','Spot proxy','0.0000')),('Historical annualised log vol',metric('fx_log_vol_annual','Annualised FX log volatility','0.00%'))],[('lineChart','Historical monthly INR per USD',field('market','month'),[m('market','inr_per_usd','INR per USD')]),('lineChart','RBI policy decisions (selected)',field('repo','decision_date'),[m('repo','repo_rate','Policy repo rate')])],[('Historical source register','market',['month','inr_per_usd','source_url']),('Selected policy decisions','repo',['decision_date','repo_rate','source_url'])])
    page(2,'Cash forecasting',[('Peak debt | lakh',metric('peak_cash_debt','Peak debt')),('Maximum cash shortfall | lakh',metric('max_cash_shortfall','Max cash shortfall'))],[('lineChart','Cash and revolving debt | INR lakh',field('cash','month'),[m('cash','closing','Closing cash'),m('cash','debt','Closing debt')]),('clusteredColumnChart','Receipts and payments | INR lakh',field('cash','month'),[m('cash','receipts','Total Receipts'),m('cash','payments','Total Payments')])],[('12 month cash bridge | INR lakh','cash',['month','opening','interest','draw','repay','closing','debt','shortfall'])])
    page(3,'FX exposure & hedging',[('Net payable USD',metric('net_payable_usd','Net payable USD','#,##0')),('Hedged USD',metric('hedged_usd','Hedged USD','#,##0')),('Illustrative forward INR/USD',metric('forward_rate','Forward INR/USD','0.0000'))],[('clusteredColumnChart','Signed FX positions | INR lakh',field('exposure','item'),[m('exposure','inr_lakh','Signed FX position')]),('lineChart','Terminal hedge cost comparison | lakh',field('hedges','shock'),[m('hedges','unhedged_cost','Unhedged cost'),m('hedges','forward_cost','Forward cost'),m('hedges','option_cost','Option cost')])],[('Hedge scenarios | INR lakh','hedges',['shock','terminal_spot','unhedged_cost','forward_cost','option_cost','forward_saving','option_saving'])])
    page(4,'Futures & options',[('GK call | INR/USD',m('options','call','GK call')),('CRR call | INR/USD',m('options','binomial_call','CRR call')),('GK put | INR/USD',m('options','put','GK put')),('Call delta',m('options','delta_call','Call delta'))],[('clusteredColumnChart','Futures MTM and cumulative | lakh',field('futures','step'),[m('futures','mtm_lakh','Step MTM'),m('futures','cumulative_mtm','Cumulative MTM')])],[('Illustrative futures path','futures',['step','contracts','price','mtm_lakh','cumulative_mtm']),('FX Greeks | premium units','options',['delta_call','delta_put','gamma','vega_per_point','theta_call_per_day','rho_call_per_point'])])
    page(5,'Swaps & bond valuation',[('IRS PV | lakh',metric('swap_pv_lakh','IRS PV')),('CCS PV | lakh',metric('ccs_pv_lakh','CCS PV')),('Bond price | lakh',metric('bond_price_lakh','Bond price')),('Bond DV01 | lakh/bp',metric('bond_dv01_lakh','Bond DV01','0.0000'))],[('clusteredColumnChart','IRS annual net cash | lakh',field('swaps','year'),[m('swaps','net_cash_lakh','IRS net cash')]),('clusteredColumnChart','Bond flows | lakh',field('bond_flows','year'),[m('bond_flows','cash_lakh','Bond cash'),m('bond_flows','pv_lakh','Bond PV')])],[('Bond sensitivity','bond',['price','macaulay','modified','convexity','dv01']),('CCS annual flows (USD / INR)','ccs',['year','usd_receive','inr_pay','pv_net_lakh'])])
    page(6,'ALM & interest rate risk',[('NII change | default +100 bp lakh',metric('alm_nii_100bp','NII change')),('EVE proxy change | lakh',metric('alm_eve_change','EVE change'))],[('clusteredColumnChart','Liquidity gaps by midpoint years | lakh',field('alm','midpoint_years'),[m('alm','liquidity_gap','Liquidity gap'),m('alm','cumulative_gap','Cumulative gap')]),('clusteredColumnChart','Rate-sensitive balances by midpoint years | lakh',field('alm','midpoint_years'),[m('alm','rsa','Rate Sensitive Assets'),m('alm','rsl','Rate Sensitive Liabilities')])],[('Separate contractual and repricing schedules','alm',['bucket','midpoint_years','liquidity_gap','cumulative_gap','repricing_gap','nii_shock_lakh','eve_base_lakh','eve_shock_lakh'])])
    page(7,'Stress & historical FX tail risk',[('Historical residual FX VaR | lakh',metric('fx_var_lakh','FX VaR')),('Historical residual FX ES | lakh',metric('fx_es_lakh','FX ES'))],[('clusteredColumnChart','FX stress P&L | lakh',field('stress','scenario'),[m('stress','unhedged_fx_pnl','Unhedged FX P&L'),m('stress','residual_fx_pnl','Residual FX P&L')]),('clusteredColumnChart','Separate bond and ALM cases | lakh',field('stress','scenario'),[m('stress','bond_pnl','Bond P&L'),m('stress','alm_eve_change','ALM EVE change'),m('stress','alm_nii_change','ALM NII change')])],[('Stress outputs | separate cases, not additive','stress',['scenario','fx_shock','rate_bp','unhedged_fx_pnl','residual_fx_pnl','bond_pnl','alm_eve_change','alm_nii_change'])])
    page(8,'Validation & assumptions',[('Pipeline checks',chk),('Passed',passed),('Failed',failed)],[],[('Implementation checks','validation',['check','status','detail']),('Illustrative pricing and treasury assumptions','assumptions',['parameter','value','classification'])])
    d=load('project.json');d['artifacts'][0]['report']['path']=NAME+'.Report';write(target/(NAME+'.pbip'),d)
    d=load('definition.pbir');d['datasetReference']['byPath']['path']='../'+NAME+'.SemanticModel';write(rep/'definition.pbir',d)
    write(rep/'definition/report.json',load('report.json'));write(rep/'definition/version.json',load('version.json'));d=load('pages.json');d.update(pageOrder=order,activePageName=order[0]);write(pages/'pages.json',d);write(sem/'definition.pbism',load('definition.pbism'));write(sem/'model.bim',model)
    # field and position structural verification
    for path in pages.glob('*/visuals/*/visual.json'):
        v=json.loads(path.read_text());pos=v['position'];assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
        for role in v['visual']['query']['queryState'].values():
            for pr in role['projections']:
                kind,obj=next(iter(pr['field'].items()));t=obj['Expression']['SourceRef']['Entity'];assert obj['Property'] in [a['name'] for a in byname[t]['measures' if kind=='Measure' else 'columns']]
    total=sum(len(t['measures']) for t in byname.values());print(f'PASS: PBIP structural checks | {len(order)} pages | {vis_count} visuals | {len(byname)} tables | {total} measures');return dict(pages=len(order),visuals=vis_count,tables=len(byname),measures=total)
if __name__=='__main__':build(windows_root=r'C:\FIN360_AI\FIN360_Module4_Final')
