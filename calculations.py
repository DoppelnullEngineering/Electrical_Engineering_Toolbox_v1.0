from math import pi, sqrt, cos, sin, radians, hypot, exp, isfinite

groups = {}
def module(name, note):
    global current
    current = groups[name] = dict(note=note, tools={})

def add(title, fields, formula, unit, function):
    args = [s.rsplit(' ', 1) for s in fields.split('|')]
    current['tools'][title] = dict(fields=args, formula=formula, unit=unit, fn=function)

def calculate(group, title, values):
    tool = groups[group]['tools'][title]
    if len(values) != len(tool['fields']):
        raise ValueError('Check the input count.')
    nums = []
    for (label, _), raw in zip(tool['fields'], values):
        x = float(str(raw).replace(',', '.'))
        if not isfinite(x) or (x <= 0 and not label.startswith(('Angle','Elapsed','Speed','Forward','Power factor'))):
            raise ValueError('Use positive finite values.')
        if label.startswith(('Elapsed','Speed','Forward','Power factor')) and x < 0:
            raise ValueError('Negative value outside model.')
        if ('%' in label and x > 100) or (label.startswith('Power factor') and x > 1):
            raise ValueError('Maximum is 100% or 1 for power factor.')
        if label.startswith(('Cells','Poles')) and (not x.is_integer() or ('Poles' in label and x%2)):
            raise ValueError('Use whole cell counts and an even number of poles.')
        nums.append(x)
    result = tool['fn'](*nums)
    if not isfinite(result):
        raise ValueError('Result outside numeric range.')
    if title == 'LED series resistor' and result <= 0:
        raise ValueError('Supply must exceed forward voltage.')
    if title in ('Power factor','Efficiency') and result > (1 if title=='Power factor' else 100):
        raise ValueError('Check the power values.')
    return result

module('DC','Ideal resistors. The divider assumes no load across R₂.')
v='Voltage (V) 12'
i='Current (A) 2'
r='Resistance (Ω) 6'
pair='R₁ (Ω) 1000|R₂ (Ω) 2000'
wire='Resistivity (Ω·mm²/m) 0.01724|Length (m) 25'
area='Area (mm²) 2.5'
add('Current',v+'|'+r,'I = V / R','A',lambda v,r:v/r)
add('Voltage',i+'|'+r,'V = I × R','V',lambda i,r:i*r)
add('Resistance',v+'|'+i,'R = V / I','Ω',lambda v,i:v/i)
add('Electric power',v+'|'+i,'P = V × I','W',lambda v,i:v*i)
add('Wire resistance',wire+'|'+area,'R = ρL / A','Ω',lambda p,l,a:p*l/a)
add('Voltage divider',v+'|'+pair,'Vout = V × R₂ / (R₁ + R₂)','V',lambda v,a,b:v*b/(a+b))
add('Series resistance',pair,'R = R₁ + R₂','Ω',lambda a,b:a+b)
add('Parallel resistance',pair,'R = R₁R₂ / (R₁ + R₂)','Ω',lambda a,b:a*b/(a+b))

module('AC','Single-phase sinusoidal supply. Positive angle means lagging current. Impedance is for series RLC.')
lc='Inductance (mH) 100|Capacitance (µF) 47'
ac='RMS voltage (V) 230|RMS current (A) 5|Angle (°) 30'
add('Impedance magnitude',r+'|Frequency (Hz) 50|'+lc,'|Z| = √(R² + (ωL − 1/ωC)²),  ω = 2πf','Ω',lambda r,f,l,c:hypot(r,2*pi*f*l/1000-1e6/(2*pi*f*c)))
add('Frequency','Period (ms) 20','f = 1 / T','Hz',lambda t:1000/t)
add('RMS voltage','Peak voltage (V) 325','Vrms = Vpeak / √2','V',lambda v:v/sqrt(2))
add('Active power',ac,'P = VI cos φ','W',lambda v,i,a:v*i*cos(radians(a)))
add('Reactive power',ac,'Q = VI sin φ','var',lambda v,i,a:v*i*sin(radians(a)))
add('Power factor','Active power (W) 800|Apparent power (VA) 1000','PF = P / S','',lambda p,s:p/s)

module('Cable','Two-wire DC circuit. Enter one-way length. Copper at 20 °C is the default. Check ampacity, protection and local codes separately.')
loop=wire+'|Current (A) 16'
add('Minimum area by voltage drop',loop+'|Allowed drop (V) 3','A = 2ρLI / ΔV','mm²',lambda p,l,i,d:2*p*l*i/d)
add('Voltage drop',loop+'|'+area,'ΔV = 2ρLI / A','V',lambda p,l,i,a:2*p*l*i/a)
add('Single conductor resistance',wire+'|'+area,'R = ρL / A','Ω',lambda p,l,a:p*l/a)
add('Loop power loss',loop+'|'+area,'P = 2ρLI² / A','W',lambda p,l,i,a:2*p*l*i*i/a)
add('Current density',i+'|'+area,'J = I / A','A/mm²',lambda i,a:i/a)

module('Battery','Nominal estimates for matched cells. Temperature, aging, discharge rate and charging taper can change actual times.')
cap='Capacity (Ah) 50'
add('Required capacity',i+'|Duration (h) 5','Q = I × t','Ah',lambda i,t:i*t)
add('Stored energy',cap+'|'+v,'E = Q × V','Wh',lambda q,v:q*v)
add('Runtime',cap+'|'+v+'|Usable fraction (%) 80|Load (W) 60','t = QV × usable fraction / P','h',lambda q,v,u,p:q*v*u/100/p)
add('Pack voltage','Cell voltage (V) 3.7|Cells in series 4','Vpack = Vcell × Ns','V',lambda v,n:v*n)
add('Pack capacity','Cell capacity (Ah) 3|Cells in parallel 2','Qpack = Qcell × Np','Ah',lambda q,n:q*n)
add('Estimated full charge',cap+'|Charge current (A) 5|Coulombic efficiency (%) 90','t = Q / (I × η)','h',lambda q,i,e:q/i*100/e)

module('Electric Motor','Mechanical shaft quantities. Use total poles. Negative slip indicates operation above synchronous speed.')
t='Torque (N·m) 10'
n='Speed (rpm) 1440'
p='Shaft power (kW) 1.5'
sync='Frequency (Hz) 50|Poles 4'
add('Shaft power',t+'|'+n,'P = 2πnT / 60 000','kW',lambda t,n:pi*n*t/30000)
add('Torque',p+'|'+n,'T = 60 000P / (2πn)','N·m',lambda p,n:p*30000/pi/n)
add('Rotational speed',p+'|'+t,'n = 60 000P / (2πT)','rpm',lambda p,t:p*30000/pi/t)
add('Efficiency',p+'|Input power (kW) 1.8','η = Pout / Pin × 100','%',lambda p,a:100*p/a)
add('Synchronous speed',sync,'ns = 120f / poles','rpm',lambda f,k:120*f/k)
add('Slip',sync+'|'+n,'s = (ns − n) / ns × 100','%',lambda f,k,n:100*(1-n*k/(120*f)))

module('Electronics','Ideal series circuits with a DC step from zero initial energy. Choose the next higher standard LED resistor and verify its power rating.')
rc='Resistance (Ω) 1000|Capacitance (µF) 10'
rl=r+'|Inductance (mH) 30'
step='|Supply (V) 5|Elapsed time (ms) 5'
add('LED series resistor','Supply (V) 5|Forward voltage (V) 2|Target current (mA) 10','R = (Vs − Vf) / I','Ω',lambda v,f,i:1000*(v-f)/i)
add('RC time constant',rc,'τ = RC','ms',lambda r,c:r*c/1000)
add('RC charging voltage',rc+step,'Vc = Vs (1 − exp(−t / RC))','V',lambda r,c,v,t:v*(1-exp(-1000*t/r/c)))
add('RL time constant',rl,'τ = L / R','ms',lambda r,l:l/r)
add('RL rising current',rl+step,'I = Vs / R × (1 − exp(−tR / L))','A',lambda r,l,v,t:v/r*(1-exp(-t*r/l)))
add('RLC resonance',lc,'f₀ = 1 / (2π√(LC))','Hz',lambda l,c:1/(2*pi*sqrt(l*c*1e-9)))
add('Capacitor energy','Capacitance (µF) 470|'+v,'E = CV² / 2','mJ',lambda c,v:c*v*v/2000)
