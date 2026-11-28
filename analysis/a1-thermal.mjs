import fs from 'node:fs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8'));
const { study, parts_changed_in_control_a1: changed } = read('../hardware/thermal-a1.json');
const { parts } = read('../hardware/control-a1.json');
const power = read('./inputs.json');
const nominal = Object.fromEntries(parts.filter(part => part.kind === 'R')
  .map(part => [part.ref, changed[part.ref]?.ohm ?? part.value]));
const bounds = (value, tolerance) => [value * (1 - tolerance), value * (1 + tolerance)];
const range = values => ({ min: Math.min(...values), max: Math.max(...values) });
const parallel = (a, b) => 1 / (1 / a + 1 / b);

function sensorVolts(rNtc, pullup, vref, leakage) {
  return (vref / pullup - leakage) / (1 / pullup + 1 / rNtc);
}

function temperatureAtVoltage(v, r, vref, leakage, r25, beta) {
  const ntc = v / ((vref - v) / r.R10 - leakage);
  return 1 / (1 / 298.15 + Math.log(ntc / r25) / beta) - 273.15;
}

function ntcResistance(temp, r25, beta) {
  return r25 * Math.exp(beta * (1 / (temp + 273.15) - 1 / 298.15));
}

function thermalThreshold(r, vref, faultBus, refError, bufferError) {
  const threshold = vref * r.R23 / (r.R22 + r.R23) + refError;
  return threshold + r.R20 / r.R21 * (threshold - faultBus) - bufferError;
}

function openThreshold(r, vref, refError) {
  return vref * r.R25 / (r.R24 + r.R25) + refError;
}

const r25 = changed.NTC1.ohm;
const beta = study.ntc_beta_kelvin;
const offset = study.comparator_offset_v;
const op = study.op_amp_input_error_v;
const leakage = study.sense_leakage_a;
const ref = power.vref_v;
const inBias = study.comparator_input_bias_a;
const dc = { trip: [], resume: [], hysteresis: [], coldMargin: [], openMargin: [] };
const cutoffRefs = ['R10', 'R20', 'R21', 'R22', 'R23'];
const openRefs = ['R10', 'R24', 'R25'];

function resistorCorners(refs) {
  return refs.reduce((cases, name) => cases.flatMap(r => bounds(nominal[name], study.resistor_tolerance)
    .map(value => ({ ...r, [name]: value }))), [{}]);
}

for (const r of resistorCorners(cutoffRefs)) {
  const refErrorBound = offset + inBias * (parallel(r.R22, r.R23) + parallel(r.R20, r.R21));
  for (const vref of [ref.min, ref.max]) {
    for (const resistance of bounds(r25, study.ntc_r25_tolerance)) {
      for (const b of bounds(beta, study.ntc_beta_study_tolerance)) {
        for (const senseLeak of [-leakage, leakage]) {
          for (const error of [-refErrorBound, refErrorBound]) {
            for (const buf of [-op, op]) {
              const tempForBus = bus => temperatureAtVoltage(thermalThreshold(r, vref, bus, error, buf), r, vref, senseLeak, resistance, b);
              const trips = study.fault_bus_high_drop_v.map(drop => tempForBus(vref - drop));
              const resumes = study.fault_bus_low_v.map(tempForBus);
              dc.trip.push(...trips);
              dc.resume.push(...resumes);
              dc.hysteresis.push(Math.min(...trips) - Math.max(...resumes));
            }
          }
        }
      }
    }
  }
}

const coldMaxR = ntcResistance(study.ntc_cold_check_c, r25 * (1 + study.ntc_r25_tolerance), beta * (1 + study.ntc_beta_study_tolerance));
for (const r of resistorCorners(openRefs)) {
  const refErrorBound = offset + inBias * parallel(r.R24, r.R25);
  for (const vref of [ref.min, ref.max]) {
    const coldMax = sensorVolts(coldMaxR, r.R10, vref, -leakage);
    const openMin = sensorVolts(Infinity, r.R10, vref, leakage);
    dc.coldMargin.push(openThreshold(r, vref, -refErrorBound) - coldMax);
    dc.openMargin.push(openMin - openThreshold(r, vref, refErrorBound));
  }
}

function currentAt(temp, r, { vref, resistance, b, senseLeak, bufError, amplifierError, lowerRail, diode }) {
  const sensor = sensorVolts(ntcResistance(temp, resistance, b), r.R10, vref, senseLeak);
  const nonInverting = (sensor + bufError) * r.R12 / (r.R11 + r.R12);
  const subtract = vref * r.R14 / (r.R13 + r.R14);
  const gain = r.R16 / (r.R15 + parallel(r.R13, r.R14));
  const output = Math.min(vref - 0.01, Math.max(lowerRail, (1 + gain) * (nonInverting + amplifierError) - gain * subtract));
  const nominalIadj = vref * r.R19 / (r.R18 + r.R19);
  const iadjSourceR = parallel(r.R18, r.R19);
  const clampedIadj = (nominalIadj * r.R17 + (output + diode) * iadjSourceR) / (iadjSourceR + r.R17);
  return Math.min(nominalIadj, clampedIadj) / (14 * power.prototype_rcs_ohm);
}

const currents = [65, 70, 75, 80, 85].map(temp => {
  const basis = { vref: ref.typ, resistance: r25, b: beta, senseLeak: 0, bufError: 0, amplifierError: 0, lowerRail: 0.01 };
  return { sensorC: temp, nominalA: currentAt(temp, nominal, { ...basis, diode: 0.2 }),
    diodeOnlyStudyA: range(study.clamp_diode_study_v.map(diode => currentAt(temp, nominal, { ...basis, diode }))) };
});

const nominalSensorTemp = bus => temperatureAtVoltage(thermalThreshold(nominal, ref.typ, bus, 0, 0), nominal, ref.typ, 0, r25, beta);
const maxIadj = ref.max * nominal.R19 * (1 + study.resistor_tolerance)
  / (nominal.R19 * (1 + study.resistor_tolerance) + nominal.R18 * (1 - study.resistor_tolerance));
const maxCurrent = maxIadj * (1 + power.current_driver_error_fraction)
  / (14 * power.prototype_rcs_ohm * (1 - power.rcs_tolerance_fraction));
const maxHeatPerLed = maxCurrent * Math.max(...power.vf_assumed_v);
const referenceSinkResistance = (power.thermal_base_target_c - study.ambient_reference_c) / power.thermal_design_power_w;
const report = {
  nominalTripC: nominalSensorTemp(ref.typ - 0.09),
  nominalResumeC: nominalSensorTemp(0.2),
  tripC: range(dc.trip), resumeC: range(dc.resume),
  sameCornerHysteresisMinK: range(dc.hysteresis).min,
  coldValidMarginV: range(dc.coldMargin).min, openFaultMarginV: range(dc.openMargin).min,
  hardOffFromShortedSensorMarginV: thermalThreshold(nominal, ref.min, 0, -offset, op),
  nominalNtcHeatUpperMw: 1000 * ref.max ** 2 / (4 * nominal.R10 * (1 - study.resistor_tolerance)),
  currentBeforeHardCut: currents,
  sensorCeilingC: study.junction_target_c - study.junction_to_sensor_allowance_k,
  thermalBudget: {
    ledHeatPerDeviceUpperW: maxHeatPerLed,
    junctionToSolderUsingTypicalRthK: maxHeatPerLed * 1.3,
    solderPointToSensorAndLagAllowanceK: study.junction_to_sensor_allowance_k - maxHeatPerLed * 1.3,
    sinkToAmbientReferenceKPerW: referenceSinkResistance
  }
};
console.log(JSON.stringify(report, null, 2));
