"""Focused radio PTT headroom/current sensitivity. Does not modify CAD.

Run with Windows KiCad Python for the installed ngspice DLL. Semiconductor
results are illustrative; imposed photocurrent is not a manufacturer model.
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from simulate_circuit import Circuit, HW, sha, set_params
from ngspice_shared import NgSpice

OUT = HW / 'checks' / 'simulation'


def main():
    c = Circuit()
    n = c.n
    # Critical topology assertions refer to the saved native export.
    assert n('U1', 5) == n('J112', 1) == n('C110', 1)
    assert n('U1', 4) == n('R115', 1)
    assert n('R115', 2) == n('Q2', 2) == n('R116', 1)
    assert n('Q2', 3) == n('R116', 2) == n('J112', 2) == n('J104', 3)
    assert n('Q2', 1) == n('J104', 2)
    rb, rbe = c.value('R115'), c.value('R116')
    arithmetic = []
    for battery in [3.2, 3.7, 4.2]:
        nominal_detector = (battery - .3 - .7) / rb
        # Conservative design assumptions; NOT guaranteed VBE at this load.
        minimum_rail_for_500uA = .3 + .0005 * rb * 1.05 + 1.2
        arithmetic.append({
            'battery_V': battery,
            'nominal_assumed_detector_mA': nominal_detector * 1000,
            'nominal_assumed_Q2_base_mA': (nominal_detector - .7 / rbe) * 1000,
            'nominal_assumptions': 'Opto VCE0.3V, Q2VBE0.7V; optocoupler must actually supply the calculated current',
            'assumed_500uA_detector_Q2_base_mA': (.0005 - 1.2 / (rbe * .95)) * 1000,
            'rail_required_for_assumed_500uA_V': minimum_rail_for_500uA,
            'rail_headroom_V': battery - minimum_rail_for_500uA,
            'basis': 'Opto0.3V/0.5mA test point at IF10mA and25C; Q2VBE1.2V and resistor corners are engineering assumptions, not full-temperature composite guarantees',
        })
    deck = c.deck('Radio PTT: imposed photocurrent and generic Q2 sensitivity only', [
        '.param battery=3.2 photo=0.0005 gain=35 rload=1k rbscale=1.05 rbescale=0.95',
        '.temp 25',
        '.model RADIO_EST NPN(IS=1e-14 BF={gain} BR=5 VAF=75)',
        '* 0.3V linear compliance is assumed. No manufacturer optical transfer curve.',
        f'VREF {n("J112",2)} 0 0',
        f'VBAT {n("J112",1)} {n("J112",2)} {{battery}}',
        f'Bphoto {n("U1",5)} {n("U1",4)} I={{photo*max(0,min(1,v({n("U1",5)},{n("U1",4)})/0.3))}}',
        f'Rdark {n("U1",5)} {n("U1",4)} 1e12',
        f'R115 {n("R115",1)} {n("R115",2)} {{{rb}*rbscale}}',
        f'R116 {n("R116",1)} {n("R116",2)} {{{rbe}*rbescale}}',
        c.passive('C110'),
        f'Q2 {n("Q2",1)} {n("Q2",2)} {n("Q2",3)} RADIO_EST',
        f'VLOAD load_hi {n("J104",3)} 5',
        f'Rload load_hi {n("J104",2)} {{rload}}',
    ])
    (OUT / 'radio_ptt.cir').write_text(deck)
    sim = NgSpice()
    cases = []
    configurations = list(itertools.product([3.2, 3.7, 4.2], [.0001, .0003, .0005, .001], [35, 100], [1000, 250], [0, 25, 50]))
    configurations += list(itertools.product([3.2, 4.2], [0, 50e-9, 5e-6], [35, 100], [1000], [25, 50]))
    vectors = ['i(vbat)', f'v({n("Q2",2)})', f'v({n("Q2",1)})', f'v({n("U1",4)})']
    for battery, photo, gain, rload, temperature in configurations:
        d = set_params(deck, battery=battery, photo=photo, gain=gain, rload=rload)
        d = d.replace('.temp 25', f'.temp {temperature}')
        result = sim.run(d, 'op', vectors)
        vb, vc, ve_opto = (result[v][0] for v in vectors[1:])
        detector = -result['i(vbat)'][0]
        cases.append({'status': 'info', 'battery_V': battery,
                      'assumed_available_photocurrent_mA': photo * 1000,
                      'generic_Q2_BF': gain, 'temperature_C': temperature,
                      'external_pullup_V': 5, 'external_pullup_ohm': rload,
                      'battery_current_mA': detector * 1000,
                      'Q2_base_mA': ((ve_opto - vb) / (rb * 1.05) - vb / (rbe * .95)) * 1000,
                      'Q2_base_V': vb, 'opto_VCE_V': battery - ve_opto,
                      'PTT_voltage_V': vc, 'PTT_sink_mA': (5 - vc) / rload * 1000,
                      'below_illustrative_0V5_target': vc < .5})
    result = {'date': '2026-11-30', 'scope': 'Radio-side section only; no circuit edits or footprint work',
              'schematic_sha256': c.schematic_hash, 'netlist_sha256': sha(HW/'checks/netlist.xml'),
              'radio_deck_sha256': sha(OUT/'radio_ptt.cir'),
              'simulator': sim.version_log, 'arithmetic': arithmetic,
              'USB_rail_for_10mA_optical_assumed_V': 1.5 + .3 + .010*c.value('R112')*1.05,
              'optical_mA_at_4V4_assumed_corner': (4.4-1.5-.3)/(c.value('R112')*1.05)*1000,
              'cases': cases, 'model_limits': [
                  'No manufacturer optocoupler or BJT model; imposed photocurrent and BF are sensitivity parameters',
                  'BF35 is not a guaranteed low-VCE saturation gain from the datasheet',
                  '5uA off current is an assumed sensitivity value, not a specified hot leakage limit',
                  'No transient, RF, USB behavior, real radio load, unpowered-battery or physical test qualification'],
              'run_diagnostics': sim.run_diagnostics, 'schematic_modified': False}
    assert c.schematic_hash == sha(HW/'digi_box.kicad_sch')
    (OUT/'radio_ptt_results.json').write_text(json.dumps(result, indent=2)+'\n')
    sample = next(x for x in cases if x['battery_V']==3.2 and x['assumed_available_photocurrent_mA']==.5 and x['generic_Q2_BF']==35 and x['external_pullup_ohm']==1000 and x['temperature_C']==25)
    print(json.dumps({'cases': len(cases), 'sample_500uA_generic_low_gain': sample,
                      'arithmetic': arithmetic, 'source_unchanged': True}, indent=2))


if __name__ == '__main__':
    main()
