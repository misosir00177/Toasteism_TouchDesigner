"""Deterministic offline validation for the Plan B chewing detector."""

import json


COMP_PATH = '/project1/PLAN_B_ChewDetector'
RESULT_PATH = r'D:\Projects\_S32Proj_Modulation\TouchDesigner\Mediapipe_Original\planb_validation_result.json'


component = op(COMP_PATH)
if component is None:
    raise RuntimeError('Plan B component is missing')

detector = component.op('chew_detector')
output = component.op('out1')
component.par.Testmode = True
component.par.Testmouthopen = 0.0
component.store('chew_state', None)
detector.cook(force=True)

cycle_snapshots = []
for cycle in range(3):
    state = component.fetch('chew_state')
    state['last_time'] = float(absTime.seconds) - 0.30
    component.store('chew_state', state)
    component.par.Testmouthopen = 0.50
    detector.cook(force=True)

    state = component.fetch('chew_state')
    state['last_time'] = float(absTime.seconds) - 0.30
    state['open_time'] = float(absTime.seconds) - 0.30
    state['last_chew'] = float(absTime.seconds) - 1.00
    component.store('chew_state', state)
    component.par.Testmouthopen = 0.0
    detector.cook(force=True)

    cycle_snapshots.append({
        'cycle': cycle + 1,
        'chew_pulse': float(output['chew_pulse'][0]),
        'chew_count': float(output['chew_count'][0]),
        'mouth_state': float(output['mouth_state'][0]),
    })

validation = {
    'passed': (
        len(cycle_snapshots) == 3
        and cycle_snapshots[-1]['chew_count'] == 3.0
        and all(item['chew_pulse'] == 1.0 for item in cycle_snapshots)
    ),
    'cycles': cycle_snapshots,
    'output_channels': [channel.name for channel in output.chans()],
    'errors': [child.path for child in component.children if child.errors()],
}

component.par.Testmode = False
component.par.Testmouthopen = 0.0
component.store('chew_state', None)
detector.cook(force=True)

with open(RESULT_PATH, 'w', encoding='utf-8') as result_file:
    json.dump(validation, result_file, ensure_ascii=False, indent=2)

project.save()
print('PLAN_B_VALIDATION_COMPLETE', validation['passed'])
