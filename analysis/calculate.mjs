import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const directory = path.dirname(fileURLToPath(import.meta.url));
const a = JSON.parse(fs.readFileSync(path.join(directory, 'inputs.json'), 'utf8'));
const round = (x, digits = 5) => Number(x.toFixed(digits));

function currentRange(rcs) {
  const t = a.divider_tolerance_fraction;
  const top = a.iadj_divider_top_ohm;
  const bottom = a.iadj_divider_bottom_ohm;
  const iadj = {
    min: a.vref_v.min * bottom * (1-t) / (top * (1+t) + bottom * (1-t)),
    typ: a.vref_v.typ * bottom / (top + bottom),
    max: a.vref_v.max * bottom * (1+t) / (top * (1-t) + bottom * (1+t))
  };
  return {
    rcs_ohm: rcs,
    iadj_v: iadj,
    min_a: iadj.min * (1-a.current_driver_error_fraction) / (14 * rcs * (1+a.rcs_tolerance_fraction)),
    typ_a: iadj.typ / (14 * rcs),
    max_a: iadj.max * (1+a.current_driver_error_fraction) / (14 * rcs * (1-a.rcs_tolerance_fraction))
  };
}

const currents = a.rcs_candidates_ohm.map(currentRange);
const prototype = currents.find(c => c.rcs_ohm === a.prototype_rcs_ohm);
if (!prototype) throw new Error('Prototype RCS is not one of the candidates.');

const candidates = currents.map(c => {
  const typicalLedPower = a.led_count * a.vf_typical_v * c.typ_a;
  const boundLedPower = a.led_count * Math.max(...a.vf_assumed_v) * c.max_a;
  const inputBound = boundLedPower / Math.min(...a.efficiency_assumed) + a.auxiliary_power_allowance_w;
  return {
    rcs_ohm: c.rcs_ohm,
    current_min_a: round(c.min_a),
    current_typ_a: round(c.typ_a),
    current_max_a: round(c.max_a),
    iadj_typ_v: round(c.iadj_v.typ),
    typical_led_power_w: round(typicalLedPower),
    typical_input_power_at_assumed_90pct_w: round(typicalLedPower / 0.9 + a.auxiliary_power_allowance_w),
    assumed_corner_input_power_w: round(inputBound),
    margin_to_35w_in_assumed_envelope_w: round(a.input_power_goal_w - inputBound),
    meets_35w_in_assumed_envelope: inputBound <= a.input_power_goal_w
  };
});

const lmin = a.inductance_h * (1-a.inductance_tolerance_fraction) * (1-a.inductance_additional_dc_bias_derating_fraction);
const fmin = a.switching_frequency_hz * (1-a.switching_frequency_assumed_tolerance_fraction);
const powerCases = [];
for (const vin of a.vin_v) {
  for (const vf of a.vf_assumed_v) {
    for (const current of [prototype.min_a, prototype.typ_a, prototype.max_a]) {
      for (const eta of a.efficiency_assumed) {
        const ledPower = a.led_count * vf * current;
        const stagePower = ledPower / eta;
        const vinPower = stagePower + a.auxiliary_power_allowance_w;
        const vout = a.led_count * vf + current * a.prototype_rcs_ohm + current * a.series_pmos_resistance_assumed_hot_ohm;
        const duty = 1 - vin / (vout + a.rectifier_forward_voltage_assumed_v);
        if (!(duty > 0 && duty < 0.9)) throw new Error('Study case outside boost duty range.');
        const ripple = vin * duty / (lmin * fmin);
        const ilAverage = stagePower / vin;
        const ilRms = Math.sqrt(ilAverage**2 + ripple**2 / 12);
        powerCases.push({
          vin_v: vin, vf_assumed_v: vf, led_current_a: round(current), eta_assumed: eta,
          input_power_w: round(vinPower), input_current_a: round(vinPower / vin),
          output_power_led_w: round(ledPower), output_voltage_with_assumed_series_losses_v: round(vout),
          duty_approx: round(duty), inductor_ripple_a_pp: round(ripple),
          inductor_average_a: round(ilAverage), inductor_rms_a: round(ilRms),
          inductor_peak_a: round(ilAverage + ripple / 2),
          switch_rms_a_approx: round(ilRms * Math.sqrt(duty)),
          output_capacitor_rms_a_approx: round(current * Math.sqrt(duty / (1-duty))),
          output_capacitor_ripple_v_approx: round(current * duty / (a.output_capacitance_effective_f * fmin))
        });
      }
    }
  }
}
const maximum = key => powerCases.reduce((x,y) => y[key] > x[key] ? y : x);
const minThreshold = a.switch_current_threshold_v.min / (a.switch_sense_ohm * (1+a.switch_sense_tolerance_fraction));
const maxThreshold = a.switch_current_threshold_v.max / (a.switch_sense_ohm * (1-a.switch_sense_tolerance_fraction));

const pwm = [];
for (const resistance of a.pwm_pullup_ohm_candidates) {
  for (const capacitance of a.pwm_capacitance_scenarios_f) {
    const tau = resistance * capacitance;
    const rise = -tau * Math.log(1-a.pwm_threshold_nominal_v/a.vref_v.min);
    for (const frequency of a.pwm_frequency_hz) {
      const commandedHigh = a.pwm_duty_example / frequency;
      pwm.push({
        pullup_ohm: resistance, assumed_total_capacitance_pf: capacitance * 1e12,
        frequency_hz: frequency, command_high_us: round(commandedHigh * 1e6),
        unloaded_rise_to_nominal_threshold_us: round(rise * 1e6),
        time_remaining_above_nominal_threshold_us: round(Math.max(0, commandedHigh-rise) * 1e6),
        note: 'Illustrative unloaded RC result, NOT LED pulse width or a guaranteed threshold tolerance analysis.'
      });
    }
  }
}

const result = {
  revision: a.revision,
  status: a.status,
  assumptions_and_limitations: a.limitations,
  candidate_led_current_settings: candidates,
  prototype_component_values: {
    rcs_ohm: a.prototype_rcs_ohm, iadj_top_ohm: a.iadj_divider_top_ohm,
    iadj_bottom_ohm: a.iadj_divider_bottom_ohm, rt_ohm: 20000,
    switching_frequency_target_hz: a.switching_frequency_hz,
    inductance_nominal_uh: a.inductance_h * 1e6,
    inductance_study_min_uh: round(lmin * 1e6), switching_frequency_study_min_hz: fmin,
    effective_output_capacitance_uf: a.output_capacitance_effective_f * 1e6
  },
  calculated_case_count: powerCases.length,
  worst_input_power: maximum('input_power_w'),
  worst_input_current: maximum('input_current_a'),
  worst_inductor_peak: maximum('inductor_peak_a'),
  worst_output_capacitor_rms: maximum('output_capacitor_rms_a_approx'),
  switch_current_limit_a: {
    low_study_bound: round(minThreshold), high_study_bound: round(maxThreshold),
    steady_state_margin_a: round(minThreshold - maximum('inductor_peak_a').inductor_peak_a),
    limitation: 'Does not include blanking/filter delay, transient overshoot or saturation at temperature.'
  },
  thermal_allocation: {
    conservative_heat_w: a.thermal_design_power_w,
    assumed_ambient_c: a.thermal_ambient_assumed_c,
    base_target_c: a.thermal_base_target_c,
    base_to_ambient_required_k_per_w: round((a.thermal_base_target_c-a.thermal_ambient_assumed_c)/a.thermal_design_power_w)
  },
  pwm_rc_study: pwm
};

if (!(minThreshold > result.worst_inductor_peak.inductor_peak_a)) throw new Error('Insufficient steady-state switch-current limit margin in study.');
if (!candidates.some(c => c.meets_35w_in_assumed_envelope)) throw new Error('No current candidate fits assumed power envelope.');
const output = path.join(directory, 'results.json');
fs.writeFileSync(output, JSON.stringify(result, null, 2) + '\n', 'utf8');
console.log(JSON.stringify({
  revision: result.revision, cases: result.calculated_case_count,
  current_candidates: candidates,
  worst_inductor_peak_a: result.worst_inductor_peak.inductor_peak_a,
  switch_limit_low_a: round(minThreshold), switch_limit_high_a: round(maxThreshold),
  thermal_base_to_ambient_k_per_w: result.thermal_allocation.base_to_ambient_required_k_per_w,
  output
}, null, 2));
