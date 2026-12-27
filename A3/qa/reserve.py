"""Additional screen for fixed-box load, one ms supply gap. Conservative 1.8 A remaining."""
from power import D,make,run,keys,itertools,csv
with (D/'results/reserve.csv').open('w') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(['joint','open_ms','input_V','loop_ohm','C_scale','head_W','USB_in_W',*keys.split(),'screen_ok'])
    for c in itertools.product('HV',[1,2],[19,20],[.05,.10,.20],[.8],[16],[9,14,17.65]):
        model=make(c).replace('min(2,','min(1.8,')
        vals=run(model,keys)
        ok=min(vals[3:5])>=17.8 and abs(vals[-1]-vals[2])<.1
        w.writerow([*c,*vals,int(ok)])
        if c[3]<=.10 and c[1]<=1 and c[6]<=14:assert ok
