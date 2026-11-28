import fs from 'node:fs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8'));
const { parts, study } = read('../hardware/pwm-a1.json');
const { vref_v: ref } = read('./inputs.json');
const nominal = Object.fromEntries(Object.entries(parts).filter(([, part]) => part.ohm)
  .map(([name, part]) => [name, part.ohm]));
const range = values => ({ min: Math.min(...values), max: Math.max(...values) });

function inputThreshold(r, vref, output, error) {
  const threshold = vref * r.R37 / (r.R36 + r.R37) + error;
  const wirePath = r.R2 + r.R5;
  return threshold + wirePath * (threshold / r.R6 + (threshold - output) / r.R7 + (threshold - vref) / r.R8);
}

function senseAtFault(r, vref, source, resistance, output) {
  return (source / resistance + vref / r.R8 + output / r.R7) / (1 / resistance + 1 / r.R6 + 1 / r.R8 + 1 / r.R7);
}

const dcResistors = ['R2', 'R5', 'R6', 'R7', 'R8', 'R36', 'R37'];
const dc = { rise: [], fall: [], positiveFault: [], negativeFaultPowered: [], negativeFaultUnpowered: [] };
for (let corner = 0; corner < 2 ** dcResistors.length; corner++) {
  const r = { ...nominal };
  dcResistors.forEach((name, index) => {
    r[name] *= 1 + study.resistor_tolerance * ((corner & (1 << index)) ? 1 : -1);
  });
  for (const vref of [ref.min, ref.max]) {
    for (const error of [-study.comparator_input_error_v, study.comparator_input_error_v]) {
      for (const low of study.comparator_low_v) dc.rise.push(inputThreshold(r, vref, low, error));
      for (const high of [vref - study.high_output_drop_v, vref]) dc.fall.push(inputThreshold(r, vref, high, error));
    }
    dc.positiveFault.push(senseAtFault(r, vref, study.wire_fault_v, r.R2 + r.R5, vref));
    dc.negativeFaultPowered.push(senseAtFault(r, vref, study.negative_clamp_bound_v, r.R5, 0));
    // Grounding the two supply-derived branches gives the lowest passive input voltage.
    dc.negativeFaultUnpowered.push(senseAtFault(r, 0, study.negative_clamp_bound_v, r.R5, 0));
  }
}

function pulseAtComparator({ low, pullup, wirePf, commandUs, vref, error }) {
  const stepUs = 0.005;
  const r = nominal;
  const threshold = vref * r.R37 / (r.R36 + r.R37) + error;
  const outputLow = study.comparator_low_v[1];
  const outputHigh = vref - study.high_output_drop_v;
  // C/dt in siemens. The three RC nodes use an implicit Euler step.
  const wireStorage = wirePf / stepUs / 1e6;
  const clampStorage = study.clamp_node_cap_pf / stepUs / 1e6;
  const senseStorage = (parts.C15.f * 1e12 + study.sense_parasitic_cap_pf) / stepUs / 1e6;
  const gWire = 1 / r.R2;
  const gSense = 1 / r.R5;
  const gPullup = 1 / r.R1;
  const gFeedback = 1 / r.R7;
  const senseDiagonal = senseStorage + gSense + 1 / r.R6 + gFeedback + 1 / r.R8;
  const clampDiagonal = clampStorage + gWire + gSense - gSense ** 2 / senseDiagonal;

  let wire = low;
  let sense = senseAtFault(r, vref, low, r.R2 + r.R5, outputLow);
  let clamp = (low * r.R5 + sense * r.R2) / (r.R2 + r.R5);
  let rise;
  for (let index = 1; index <= Math.round((commandUs + 20) / stepUs); index++) {
    const time = index * stepUs;
    const output = rise === undefined ? outputLow : outputHigh;
    const senseRight = senseStorage * sense + output * gFeedback + vref / r.R8;
    const clampRight = clampStorage * clamp + gSense * senseRight / senseDiagonal;
    if (time <= commandUs) {
      const wireRight = wireStorage * wire + pullup * gPullup;
      wire = (wireRight + gWire * clampRight / clampDiagonal)
        / (wireStorage + gPullup + gWire - gWire ** 2 / clampDiagonal);
    } else {
      wire = low;
    }
    clamp = (clampRight + gWire * wire) / clampDiagonal;
    sense = (senseRight + gSense * clamp) / senseDiagonal;
    if (rise === undefined && sense >= threshold) rise = time;
    if (rise !== undefined && sense < threshold) return { riseUs: rise, highUs: time - rise };
  }
  return { riseUs: rise ?? null, highUs: 0 };
}

const timing = [2, 10, 20].map(commandUs => {
  const cases = [];
  for (const low of study.wire_low_v) {
    for (const pullup of study.effective_pullup_v) {
      for (const wirePf of study.wire_cap_pf) {
        for (const vref of [ref.min, ref.max]) {
          for (const error of [-study.comparator_input_error_v, study.comparator_input_error_v]) {
            cases.push(pulseAtComparator({ low, pullup, wirePf, commandUs, vref, error }));
          }
        }
      }
    }
  }
  const successes = cases.filter(entry => entry.riseUs !== null);
  return {
    commandUs,
    modeledHighUs: range(cases.map(entry => entry.highUs)),
    latestRiseUs: successes.length ? Math.max(...successes.map(entry => entry.riseUs)) : null,
    missed: cases.length - successes.length,
    cases: cases.length
  };
});

const pullupMin = nominal.R1 * (1 - study.resistor_tolerance);
const result = {
  dcThresholdsV: { rise: range(dc.rise), fall: range(dc.fall) },
  comparatorFaultInputV: {
    positive: range(dc.positiveFault),
    negativePowered: range(dc.negativeFaultPowered),
    negativeUnpowered: range(dc.negativeFaultUnpowered)
  },
  timing,
  normalPullupCurrentUpperMa: 1000 * ref.max / pullupMin,
  negativeFaultPullupPowerUpperW: (ref.max + study.wire_fault_v) ** 2 / pullupMin
};
console.log(JSON.stringify(result, null, 2));
