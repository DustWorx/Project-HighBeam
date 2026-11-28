import fs from 'node:fs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8'));
const controls = read('../hardware/control-a1.json');
const powerInputs = read('./inputs.json');
const powerResults = read('./results.json');
const parts = Object.fromEntries(controls.parts.map(part => [part.ref, part]));

const pullupOhms = parts.R1.value;
const seriesOhms = parts.R2.value;
const lowVolts = 0.3;
// Effective levels are study inputs, including diode drop and DC loading.
const risingThreshold = controls.model.logic_rising_threshold_max_v;
const fallingThreshold = controls.model.logic_falling_threshold_min_v;
const highScenarios = [3.8, 4.3];
const harnessPf = [200, 500, 1000];
const filterPf = [100, 400];
const pulseMicroseconds = [2, 10, 20];
const round = value => Number(value.toFixed(4));

function evaluateReceiver(highVolts, wireCapPf, filterCapPf, inputOhms, fallThresholdVolts) {
  const wireCap = wireCapPf * 1e-12;
  const filterCap = filterCapPf * 1e-12;
  const sum = pullupOhms * wireCap + (pullupOhms + inputOhms) * filterCap;
  const product = pullupOhms * inputOhms * wireCap * filterCap;
  const slow = (sum + Math.sqrt(sum ** 2 - 4 * product)) / 2;
  const fast = product / slow;
  // Both capacitances begin charged to lowVolts. CMOS inputs draw no DC current here.
  const filterVoltage = time => {
    const fraction = 1 - (slow * Math.exp(-time / slow) - fast * Math.exp(-time / fast)) / (slow - fast);
    return lowVolts + (highVolts - lowVolts) * fraction;
  };
  let left = 0;
  let right = 64 * slow;
  for (let i = 0; i < 48; i++) {
    const half = (left + right) / 2;
    if (filterVoltage(half) < risingThreshold) left = half;
    else right = half;
  }
  const riseUs = (left + right) / 2 * 1e6;
  const fallUs = voltage => inputOhms * filterCap * Math.log((voltage - lowVolts) / (fallThresholdVolts - lowVolts)) * 1e6;
  const pulses = pulseMicroseconds.map(commandUs => {
    const voltageAtEnd = filterVoltage(commandUs * 1e-6);
    const switchesHigh = voltageAtEnd >= risingThreshold;
    return {
      command_high_us: commandUs,
      input_volts_at_end: round(voltageAtEnd),
      crosses_rising_threshold: switchesHigh,
      modeled_logic_high_us: switchesHigh ? round(commandUs - riseUs + fallUs(voltageAtEnd)) : 0
    };
  });
  return {
    effective_high_v: highVolts, wire_cap_pf: wireCapPf, filter_cap_pf: filterCapPf,
    rise_to_threshold_us: round(riseUs),
    fall_from_steady_high_to_threshold_us: round(fallUs(highVolts)),
    pulses
  };
}

const cases = [];
for (const highVolts of highScenarios) {
  for (const wireCapPf of harnessPf) {
    for (const filterCapPf of filterPf) {
      cases.push(evaluateReceiver(highVolts, wireCapPf, filterCapPf, seriesOhms, fallingThreshold));
    }
  }
}

const variantFallingThreshold = 2.3;
const variantChecks = [];
for (const highVolts of [3.8, 4.1]) {
  for (const inputOhms of [seriesOhms, 3300, 2200]) {
    const model = evaluateReceiver(highVolts, 1000, 400, inputOhms, variantFallingThreshold);
    // Fixed clamp voltages for a resistor load comparison at the lamp terminals.
    const positiveDrop = 18 - 5.1;
    const negativeDrop = 18 - 0.3;
    variantChecks.push({
      series_ohm: inputOhms,
      ...model,
      assumed_positive_fault_r2_current_ma: round(1000 * positiveDrop / inputOhms),
      assumed_positive_fault_r2_w: round(positiveDrop ** 2 / inputOhms),
      assumed_negative_fault_r2_w: round(negativeDrop ** 2 / inputOhms)
    });
  }
}

// TPS92692 data sheet 7.5 and 8.3.7. The 735 mV conversion is a comparison
// of thresholds, not an estimate of actual inductor current at a PWM edge.
const risMin = powerInputs.switch_sense_ohm * (1 - powerInputs.switch_sense_tolerance_fraction);
const limitHighState = powerInputs.switch_current_threshold_v.max / risMin;
const limitLowState = 0.735 / risMin;
const result = {
  status: 'A1 engineering study, not hardware or driver transient verification',
  receiver: {
    pullup_ohm: pullupOhms, series_ohm: seriesOhms, filter_installed_cap_pf: parts.C1.value * 1e12,
    assumed_low_v: lowVolts, rising_threshold_v: risingThreshold, falling_threshold_v: fallingThreshold,
    cases,
    missed_high_commands: pulseMicroseconds.map(commandUs => ({
      command_us: commandUs,
      count: cases.filter(entry => !entry.pulses.find(pulse => pulse.command_high_us === commandUs).crosses_rising_threshold).length,
      total_cases: cases.length
    }))
  },
  receiver_variants: {
    status: 'Proposed parameters. The actual BAS70-Q and clamp characteristic are not modeled.',
    falling_threshold_used_for_short_pulse_v: variantFallingThreshold,
    assumed_wire_fault_volts: [-18, 18],
    assumed_pwm_filter_clamp_volts: [-0.3, 5.1],
    negative_fault_r1_w_without_diode_drop: round((18 + powerInputs.vref_v.max) ** 2 / pullupOhms),
    cases: variantChecks
  },
  power_stage: {
    a0_steady_state_peak_a: powerResults.worst_inductor_peak.inductor_peak_a,
    max_250mv_family_threshold_equivalent_a: round(limitHighState),
    max_700mv_family_threshold_equivalent_a: round(limitLowState),
    candidate: {
      mpn: 'XAL1080-223MED', inductance_uh: 22, dcr_max_25c_milliohm: 24.5,
      current_at_20pct_l_drop_25c_a: 6.6, current_at_30pct_l_drop_25c_a: 9,
      rms_for_20c_rise_from_25c_a: 7.3
    }
  },
  limitations: [
    'RC rise uses a fixed effective source voltage and constant capacitance; clamps, cold diode drop and leakage are not explicitly modeled.',
    'RC fall assumes an ideal low level imposed instantly on the harness; trace timing after the Schmitt gate and LED pulse shape are outside the model.',
    'Schmitt threshold values are conservative study assumptions for the local logic. This is not a statistical or worst-case component tolerance analysis.',
    'The controller disables switching with DIM low. The high equivalent sense threshold is relevant to review of PWM transitions, not a steady off-state current.',
    'Inductor current and inductance versus temperature, slope and blanking/filter delay at the PWM edge still need verification.'
  ]
};

fs.writeFileSync(new URL('./a1-timing-results.json', import.meta.url), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({
  missed_high_commands: result.receiver.missed_high_commands,
  limiting_receiver_case: cases.reduce((a, b) => b.rise_to_threshold_us > a.rise_to_threshold_us ? b : a),
  power_stage: result.power_stage
}, null, 2));
