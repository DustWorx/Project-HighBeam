"""DC and tolerance study of the actual A1 control resistor network.

Requires numpy. Not a SPICE transient or a hardware safety qualification.
"""
from pathlib import Path
import json
import math
import random
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = json.loads((ROOT / 'hardware/control-a1.json').read_text(encoding='utf-8'))
POWER_INPUTS = json.loads((ROOT / 'analysis/inputs.json').read_text(encoding='utf-8'))
MODEL = SOURCE['model']
PARTS = {p['ref']: p for p in SOURCE['parts']}
MODELED = ['R4', 'R10', 'R11', 'R12'] + [f'R{i}' for i in range(20, 36)]
NODES = sorted({n for ref in MODELED for n in PARTS[ref]['pins'].values()} - {'GND', 'VIN', 'VREF5'})
INPUT_NODES = ['OT_PLUS', 'OT_REF', 'TS', 'OPEN_REF', 'OV_SENSE', 'OV_REF', 'UV_SENSE', 'UV_REF']

def configuration(rng=None, extreme=0):
    result = {'r': {}, 'offset': [0.0]*4, 'bias': [0.0]*8,
              'beta': MODEL['beta'], 'r25': MODEL['r25'], 'vlow': 0.2,
              'foldback_vos': 0.0, 'foldback_diode_vf': 0.2, 'op_amp_low': 0.01}
    for ref, part in PARTS.items():
        if part['kind'] == 'R':
            tol = part['tolerance']
            error = rng.uniform(-tol, tol) if rng else tol*extreme
            result['r'][ref] = part['value']*(1+error)
    if rng:
        offset = MODEL['comparator_offset_bound_v']
        bias = MODEL['comparator_bias_bound_a']
        result['offset'] = [rng.uniform(-offset, offset) for _ in range(4)]
        result['bias'] = [rng.uniform(-bias, bias) for _ in range(8)]
        beta_tol = MODEL['beta_study_tolerance']
        result['beta'] *= 1+rng.uniform(-beta_tol, beta_tol)
        r25_tol = PARTS['NTC1']['r25_tolerance']
        result['r25'] *= 1+rng.uniform(-r25_tol, r25_tol)
        result['vlow'] = rng.uniform(min(MODEL['fault_low_study_v']), max(MODEL['fault_low_study_v']))
        vos = MODEL['op_amp_offset_bound_v']
        result['foldback_vos'] = rng.uniform(-vos, vos)
        result['foldback_diode_vf'] = rng.uniform(min(MODEL['diode_forward_study_v']), max(MODEL['diode_forward_study_v']))
        result['op_amp_low'] = rng.uniform(min(MODEL['op_amp_low_study_v']), max(MODEL['op_amp_low_study_v']))
    return result

def resistance(temp, conf):
    return conf['r25']*math.exp(conf['beta']*(1/(temp+273.15)-1/298.15))

def solve(temp=25, vin=12, vref=4.96, healthy=True, conf=None, sensor='normal'):
    conf = conf or configuration()
    fixed = {'GND': 0.0, 'VIN': vin, 'VREF5': vref}
    if not healthy:
        fixed['FAULT_OK'] = conf['vlow']
    unknown = [n for n in NODES if n not in fixed]
    ix = {n: i for i, n in enumerate(unknown)}
    mat = np.zeros((len(unknown), len(unknown)))
    rhs = np.zeros(len(unknown))
    def resistor(a, b, r):
        g = 1/r
        for x, y in [(a,b), (b,a)]:
            if x in ix:
                i = ix[x]
                mat[i,i] += g
                if y in ix:
                    mat[i,ix[y]] -= g
                else:
                    rhs[i] += g*fixed[y]
    for ref in MODELED:
        p = PARTS[ref]
        resistor(p['pins']['1'], p['pins']['2'], conf['r'][ref])
    if sensor == 'normal':
        resistor('TS', 'GND', resistance(temp, conf))
    elif sensor == 'short':
        resistor('TS', 'GND', 0.01)
    elif sensor != 'open':
        raise ValueError(sensor)
    for node, bias in zip(INPUT_NODES, conf['bias']):
        if node in ix:
            rhs[ix[node]] -= bias
    if healthy:
        rhs[ix['FAULT_OK']] -= 5e-6  # local logic/leakage study budget
    solved = np.linalg.solve(mat, rhs)
    voltages = dict(fixed)
    voltages.update({n: float(solved[ix[n]]) for n in unknown})
    pairs = [('OT_PLUS','OT_REF'), ('OPEN_REF','TS'), ('OV_REF','OV_SENSE'), ('UV_SENSE','UV_REF')]
    margins = [voltages[a]-voltages[b]+o for (a,b),o in zip(pairs, conf['offset'])]
    r = conf['r']
    ref_thevenin = r['R13']*r['R14']/(r['R13']+r['R14'])
    k = r['R16']/(r['R15']+ref_thevenin)
    alpha = r['R12']/(r['R11']+r['R12'])
    offset_ref = vref*r['R14']/(r['R13']+r['R14'])
    soft_ideal = (1+k)*(alpha*voltages['TS']+conf['foldback_vos'])-k*offset_ref
    soft = min(vref-0.01, max(conf['op_amp_low'], soft_ideal))
    iadj_base = vref*r['R19']/(r['R18']+r['R19'])
    iadj_rth = r['R18']*r['R19']/(r['R18']+r['R19'])
    clamp = soft+conf['foldback_diode_vf']  # study approximation, not a guaranteed diode curve
    iadj = iadj_base if clamp >= iadj_base else (iadj_base*r['R17']+clamp*iadj_rth)/(r['R17']+iadj_rth)
    return {'nodes': voltages, 'margins': margins, 'all_comparators_healthy': min(margins) >= 0,
            'soft_output_v': soft, 'iadj_v': iadj, 'static_iadj_v': iadj_base,
            'led_current_model_a': iadj/(14*POWER_INPUTS['prototype_rcs_ohm']),
            'ntc_power_w': 0.0 if sensor != 'normal' else voltages['TS']**2/resistance(temp, conf)}

def crossing(which, healthy, variable, lo, hi, conf=None, vref=4.96):
    def f(x):
        kwargs = {'temp': x} if variable == 'temp' else {'vin': x}
        return solve(healthy=healthy, conf=conf, vref=vref, **kwargs)['margins'][which]
    flo, fhi = f(lo), f(hi)
    if flo*fhi > 0:
        raise RuntimeError(f'No crossing in interval: {which}, {healthy}, {lo}, {hi}')
    for _ in range(28):
        mid = (lo+hi)/2
        if flo*f(mid) <= 0:
            hi = mid
        else:
            lo, flo = mid, f(mid)
    return (lo+hi)/2

def thresholds(conf=None, vref=4.96):
    return {
        'thermal_trip_c': crossing(0, True, 'temp', 80, 125, conf, vref),
        'thermal_resume_c': crossing(0, False, 'temp', 65, 125, conf, vref),
        'input_ov_trip_v': crossing(2, True, 'vin', 16, 22, conf, vref),
        'input_ov_resume_v': crossing(2, False, 'vin', 14, 20, conf, vref),
        'input_uv_trip_v': crossing(3, True, 'vin', 5, 10, conf, vref),
        'input_uv_resume_v': crossing(3, False, 'vin', 6, 11, conf, vref),
    }

nominal = thresholds()
checks = []
for temp in [-20,25,60,90]:
    for vin in [9,12,16]:
        for vref in [4.77,4.96,5.15]:
            s = solve(temp=temp,vin=vin,vref=vref)
            assert s['all_comparators_healthy'], ('false nominal fault',temp,vin,vref,s)
            assert s['nodes']['FAULT_OK'] > 3.6, 'Fault bus cannot reach high threshold'
            checks.append({'test':'normal_DC','temperature_c':temp,'input_v':vin,'vref_v':vref,'pass':True})
for sensor in ['open','short']:
    for state in [True,False]:
        for vref in [4.77,5.15]:
            s = solve(sensor=sensor,healthy=state,vref=vref)
            assert not s['all_comparators_healthy'], ('sensor fault not detected',sensor,state,s)
            checks.append({'test':'sensor_'+sensor,'initial_state':state,'vref_v':vref,'pass':True})

rng = random.Random(20261127)
corners = []
foldback_samples = {t: [] for t in [75,80,85,90,95,100,105]}
for i in range(250):
    conf = configuration(rng)
    vref = rng.uniform(4.77,5.15)
    th = thresholds(conf,vref)
    assert th['thermal_resume_c'] < th['thermal_trip_c'], ('No thermal hysteresis',th)
    assert th['input_ov_resume_v'] < th['input_ov_trip_v'], ('No OV hysteresis',th)
    assert th['input_uv_trip_v'] < th['input_uv_resume_v'], ('No UV hysteresis',th)
    for temp in [-20,90]:
        s=solve(temp=temp,vin=9,vref=vref,conf=conf)
        assert s['all_comparators_healthy'], ('False fault in study corner',i,temp,s)
    for sensor in ['open','short']:
        assert not solve(sensor=sensor,conf=conf,vref=vref)['all_comparators_healthy'], ('Missed sensor study fault',i,sensor)
    for temp, samples in foldback_samples.items():
        samples.append(solve(temp=temp, conf=conf, vref=vref)['led_current_model_a'])
    corners.append(th)

thermal=[]
for temp in [25,60,70,75,80,85,90,95,100,105,110,115]:
    s=solve(temp=temp)
    thermal.append({'temperature_c':temp,'ntc_ohm_beta_approx':resistance(temp,configuration()),
                    'sense_v':s['nodes']['TS'],'foldback_output_v':s['soft_output_v'],
                    'iadj_v':s['iadj_v'],'current_before_hard_cut_a':s['led_current_model_a'],
                    'hard_fault_in_healthy_state':not s['all_comparators_healthy'],
                    'ntc_self_heating_w':s['ntc_power_w']})

result={
    'revision':'A1-control','status':'DC model; not hardware or transient verification',
    'design_ready_for_cad': False,
    'nominal_thresholds':nominal,
    'study_spread':{k:{'min':min(c[k] for c in corners),'max':max(c[k] for c in corners)} for k in nominal},
    'deterministic_checks':checks,'monte_carlo_cases':len(corners),'random_seed':20261127,
    'foldback_table':thermal,
    'foldback_study_current_before_hard_cut_a': {
        str(t): {'min': min(samples), 'max': max(samples)}
        for t, samples in foldback_samples.items()
    },
    'cold_range_exploration': [
        {'temperature_c': t, 'sense_v': solve(temp=t)['nodes']['TS'],
         'all_comparators_healthy': solve(temp=t)['all_comparators_healthy']}
        for t in [-40,-35,-30,-25,-20]
    ],
    'reference_state_nodes':solve()['nodes'],
    'receiver':{'default_frequency_hz':1000,'minimum_high_and_low_target_us':10,
                'frequency_range_hz':[100,5000],'pullup_ohm':PARTS['R1']['value'],
                'max_normal_sink_current_budget_ma': MODEL['ref_max']/(PARTS['R1']['value']*(1-PARTS['R1']['tolerance']))*1000,
                'note':'Frequency range does not guarantee 1 percent duty at 5kHz; wire capacitance, clamp and LED-current transient still require validation.'},
    'limitations':[
        'Monte Carlo is not a guaranteed worst-case proof.',
        'Beta is an approximate study model with 5 percent envelope, not the manufacturer full R/T curve.',
        'Foldback diode VF, op amp offset and low swing are study parameters; the diode curve, driver current error and thermal lag are not covered.',
        'DC model assumes controller bias rails are established. It does not prove startup sequencing or protection reaction time.',
        'Shared fault-bus feedback couples protection hysteresis; all channels were solved together.',
        'Input clamp behavior, capacitance, leakage and fault-energy ratings are not validated here.',
        'The NTC senses the board, not the LED junction.',
        'The nominal cold exploration reports a false open-sensor fault at -40 C; this is an open design issue, not a passing test.',
        'Provisional 110/100 C board thresholds are not accepted thermal limits; reconcile them with the junction-temperature goal.',
        'Comparator VOL to logic VT- margin is small and needs verification at actual supply, loading and temperature.'
    ]
}
(ROOT/'analysis/control-a1-results.json').write_text(json.dumps(result,indent=2,ensure_ascii=True)+'\n',encoding='utf8')
print(json.dumps({'nominal':nominal,'spread':result['study_spread'],'DC_checks':len(checks),'monte_carlo_cases':len(corners)},indent=2))
