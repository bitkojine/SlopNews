import os,subprocess,sys,time,json
from pathlib import Path
out=Path(sys.argv[1])
tick=[]
start=time.time()
with out.with_suffix('.log').open('w') as log:
 p=subprocess.Popen(sys.argv[2:],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 while p.poll() is None:
  rss=0
  for f in Path('/proc').glob('[0-9]*/stat'):
   try:
    a=f.read_text().rsplit(')',1)[1].split()
    if int(a[2])==p.pid:rss+=int(a[21])*os.sysconf('SC_PAGE_SIZE')
   except (OSError,ValueError,IndexError):pass
  tick.append((time.time(),rss))
  time.sleep(.075)
result={'command':sys.argv[2:],'start':start,'seconds':round(time.time()-start,3),'peak_summed_rss_bytes':max((r for _,r in tick),default=0),'exit':p.returncode,'samples':tick}
out.with_suffix('.json').write_text(json.dumps(result))
print({k:v for k,v in result.items() if k!='samples'})
sys.exit(p.returncode)
