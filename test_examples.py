from calculations import groups,calculate
from math import isclose

expected=iter([2,12,6,24,.1724,8,3000,666.666667,
36.803,50,229.8097,995.929,575,.8,
4.59733,5.5168,.1724,88.2688,.8,
10,600,8,14.8,6,11.11111,
1.50796,9.94718,1432.394,83.3333,1500,4,
300,10,1.96735,5,.526767,73.413,33.84])
for name,g in groups.items():
    for title,t in g['tools'].items():
        value=calculate(name,title,[v for _,v in t['fields']])
        target=next(expected)
        assert isclose(value,target,rel_tol=.0001),(title,value,target)
